from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import TrainingCycle, TrainingPlan, TrainingRecord
from app.schemas.validators import json_payload, parse_date, require_fields, update_model
from app.services.analytics_service import compute_training_quality
from app.utils.responses import fail, success
from app.utils.security import role_required, write_operation_log


bp = Blueprint("training", __name__)


@bp.get("/training-cycles")
@jwt_required()
def list_cycles():
    query = TrainingCycle.query
    if request.args.get("team_id"):
        query = query.filter_by(team_id=int(request.args["team_id"]))
    rows = query.order_by(TrainingCycle.start_date.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/training-cycles")
@role_required("admin", "coach")
def create_cycle():
    data = json_payload()
    error = require_fields(data, ["team_id", "name", "cycle_type", "start_date", "end_date"])
    if error:
        return fail(error)
    row = TrainingCycle(
        team_id=data["team_id"],
        name=data["name"],
        cycle_type=data["cycle_type"],
        start_date=parse_date(data["start_date"]),
        end_date=parse_date(data["end_date"]),
        target=data.get("target"),
        status=data.get("status", "进行中"),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "training_cycle", row.id, row.name)
    db.session.commit()
    return success(row.to_dict(), "训练周期已创建", 201)


@bp.put("/training-cycles/<int:cycle_id>")
@role_required("admin", "coach")
def update_cycle(cycle_id):
    row = db.session.get(TrainingCycle, cycle_id)
    if not row:
        return fail("训练周期不存在", 404)
    data = json_payload()
    for field in ["start_date", "end_date"]:
        if field in data:
            data[field] = parse_date(data[field])
    update_model(row, data, ["team_id", "name", "cycle_type", "start_date", "end_date", "target", "status", "remark"])
    write_operation_log("update", "training_cycle", row.id, row.name)
    db.session.commit()
    return success(row.to_dict())


@bp.delete("/training-cycles/<int:cycle_id>")
@role_required("admin", "coach")
def delete_cycle(cycle_id):
    row = db.session.get(TrainingCycle, cycle_id)
    if not row:
        return fail("训练周期不存在", 404)
    db.session.delete(row)
    write_operation_log("delete", "training_cycle", cycle_id)
    db.session.commit()
    return success(message="训练周期已删除")


@bp.get("/training-plans")
@jwt_required()
def list_plans():
    query = TrainingPlan.query
    if request.args.get("team_id"):
        query = query.filter_by(team_id=int(request.args["team_id"]))
    if request.args.get("cycle_id"):
        query = query.filter_by(cycle_id=int(request.args["cycle_id"]))
    if request.args.get("training_type"):
        query = query.filter_by(training_type=request.args["training_type"])
    rows = query.order_by(TrainingPlan.plan_date.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/training-plans")
@role_required("admin", "coach")
def create_plan():
    data = json_payload()
    error = require_fields(data, ["team_id", "title", "plan_date", "training_type"])
    if error:
        return fail(error)
    row = TrainingPlan(
        team_id=data["team_id"],
        cycle_id=data.get("cycle_id"),
        title=data["title"],
        plan_date=parse_date(data["plan_date"]),
        training_type=data["training_type"],
        duration_minutes=data.get("duration_minutes", 90),
        intensity=data.get("intensity", "中"),
        target=data.get("target"),
        content=data.get("content"),
        target_player_ids=data.get("target_player_ids"),
        completion_status=data.get("completion_status", "未开始"),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "training_plan", row.id, row.title)
    db.session.commit()
    return success(row.to_dict(), "训练计划已创建", 201)


@bp.put("/training-plans/<int:plan_id>")
@role_required("admin", "coach")
def update_plan(plan_id):
    row = db.session.get(TrainingPlan, plan_id)
    if not row:
        return fail("训练计划不存在", 404)
    data = json_payload()
    if "plan_date" in data:
        data["plan_date"] = parse_date(data["plan_date"])
    update_model(
        row,
        data,
        [
            "team_id",
            "cycle_id",
            "title",
            "plan_date",
            "training_type",
            "duration_minutes",
            "intensity",
            "target",
            "content",
            "target_player_ids",
            "completion_status",
            "remark",
        ],
    )
    write_operation_log("update", "training_plan", row.id, row.title)
    db.session.commit()
    return success(row.to_dict())


@bp.delete("/training-plans/<int:plan_id>")
@role_required("admin", "coach")
def delete_plan(plan_id):
    row = db.session.get(TrainingPlan, plan_id)
    if not row:
        return fail("训练计划不存在", 404)
    db.session.delete(row)
    write_operation_log("delete", "training_plan", plan_id)
    db.session.commit()
    return success(message="训练计划已删除")


@bp.get("/training-records")
@jwt_required()
def list_records():
    query = TrainingRecord.query
    if request.args.get("team_id"):
        query = query.filter_by(team_id=int(request.args["team_id"]))
    rows = query.order_by(TrainingRecord.record_date.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/training-records")
@role_required("admin", "coach")
def create_record():
    data = json_payload()
    error = require_fields(data, ["team_id", "record_date"])
    if error:
        return fail(error)
    row = TrainingRecord(
        plan_id=data.get("plan_id"),
        team_id=data["team_id"],
        record_date=parse_date(data["record_date"]),
        attendance_count=data.get("attendance_count", 0),
        expected_count=data.get("expected_count", 0),
        completion_rate=data.get("completion_rate", 0),
        tactical_success_rate=data.get("tactical_success_rate", 0),
        coach_score=data.get("coach_score", 0),
        summary=data.get("summary"),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    compute_training_quality(row)
    write_operation_log("create", "training_record", row.id)
    db.session.commit()
    return success(row.to_dict(), "训练记录已创建", 201)


@bp.put("/training-records/<int:record_id>")
@role_required("admin", "coach")
def update_record(record_id):
    row = db.session.get(TrainingRecord, record_id)
    if not row:
        return fail("训练记录不存在", 404)
    data = json_payload()
    if "record_date" in data:
        data["record_date"] = parse_date(data["record_date"])
    update_model(
        row,
        data,
        [
            "plan_id",
            "team_id",
            "record_date",
            "attendance_count",
            "expected_count",
            "completion_rate",
            "tactical_success_rate",
            "coach_score",
            "summary",
            "remark",
        ],
    )
    compute_training_quality(row)
    write_operation_log("update", "training_record", row.id)
    db.session.commit()
    return success(row.to_dict())


@bp.delete("/training-records/<int:record_id>")
@role_required("admin", "coach")
def delete_record(record_id):
    row = db.session.get(TrainingRecord, record_id)
    if not row:
        return fail("训练记录不存在", 404)
    db.session.delete(row)
    write_operation_log("delete", "training_record", record_id)
    db.session.commit()
    return success(message="训练记录已删除")

