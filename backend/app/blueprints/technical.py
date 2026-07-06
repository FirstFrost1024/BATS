from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import PlayerTechnicalLevel, TechnicalItem, TechnicalLevel, TechnicalStat
from app.schemas.validators import json_payload, parse_date, require_fields, update_model
from app.utils.responses import fail, success
from app.utils.security import current_user, role_required, write_operation_log


bp = Blueprint("technical", __name__)


@bp.get("/technical-items")
@jwt_required()
def list_items():
    query = TechnicalItem.query
    if request.args.get("category"):
        query = query.filter_by(category=request.args["category"])
    rows = query.order_by(TechnicalItem.id).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/technical-items")
@role_required("admin", "coach")
def create_item():
    data = json_payload()
    error = require_fields(data, ["name", "category"])
    if error:
        return fail(error)
    row = TechnicalItem(
        name=data["name"],
        category=data["category"],
        description=data.get("description"),
        status=data.get("status", "启用"),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "technical_item", row.id, row.name)
    db.session.commit()
    return success(row.to_dict(), "技术项目已创建", 201)


@bp.put("/technical-items/<int:item_id>")
@role_required("admin", "coach")
def update_item(item_id):
    row = db.session.get(TechnicalItem, item_id)
    if not row:
        return fail("技术项目不存在", 404)
    update_model(row, json_payload(), ["name", "category", "description", "status", "remark"])
    write_operation_log("update", "technical_item", row.id, row.name)
    db.session.commit()
    return success(row.to_dict())


@bp.delete("/technical-items/<int:item_id>")
@role_required("admin", "coach")
def delete_item(item_id):
    row = db.session.get(TechnicalItem, item_id)
    if not row:
        return fail("技术项目不存在", 404)
    db.session.delete(row)
    write_operation_log("delete", "technical_item", item_id)
    db.session.commit()
    return success(message="技术项目已删除")


@bp.get("/technical-levels")
@jwt_required()
def list_levels():
    query = TechnicalLevel.query
    if request.args.get("item_id"):
        query = query.filter_by(item_id=int(request.args["item_id"]))
    rows = query.order_by(TechnicalLevel.item_id, TechnicalLevel.level).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/technical-levels")
@role_required("admin", "coach")
def create_level():
    data = json_payload()
    error = require_fields(data, ["item_id", "level", "name"])
    if error:
        return fail(error)
    row = TechnicalLevel(
        item_id=data["item_id"],
        level=data["level"],
        name=data["name"],
        target=data.get("target"),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "technical_level", row.id, row.name)
    db.session.commit()
    return success(row.to_dict(), "技术等级已创建", 201)


@bp.put("/technical-levels/<int:level_id>")
@role_required("admin", "coach")
def update_level(level_id):
    row = db.session.get(TechnicalLevel, level_id)
    if not row:
        return fail("技术等级不存在", 404)
    update_model(row, json_payload(), ["item_id", "level", "name", "target", "remark"])
    write_operation_log("update", "technical_level", row.id, row.name)
    db.session.commit()
    return success(row.to_dict())


@bp.get("/player-technical-levels")
@jwt_required()
def list_player_levels():
    query = PlayerTechnicalLevel.query
    if request.args.get("player_id"):
        query = query.filter_by(player_id=int(request.args["player_id"]))
    if request.args.get("item_id"):
        query = query.filter_by(item_id=int(request.args["item_id"]))
    rows = query.order_by(PlayerTechnicalLevel.assigned_date.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/player-technical-levels")
@role_required("admin", "coach")
def assign_player_level():
    data = json_payload()
    error = require_fields(data, ["player_id", "item_id", "level_id"])
    if error:
        return fail(error)
    user = current_user()
    row = PlayerTechnicalLevel(
        player_id=data["player_id"],
        item_id=data["item_id"],
        level_id=data["level_id"],
        assigned_by=user.id if user else None,
        assigned_date=parse_date(data.get("assigned_date")) if data.get("assigned_date") else None,
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("assign", "player_technical_level", row.id)
    db.session.commit()
    return success(row.to_dict(), "球员技术等级已分配", 201)


@bp.get("/technical-stats")
@jwt_required()
def list_stats():
    query = TechnicalStat.query
    if request.args.get("player_id"):
        query = query.filter_by(player_id=int(request.args["player_id"]))
    if request.args.get("training_record_id"):
        query = query.filter_by(training_record_id=int(request.args["training_record_id"]))
    if request.args.get("match_id"):
        query = query.filter_by(match_id=int(request.args["match_id"]))
    rows = query.order_by(TechnicalStat.stat_date.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/technical-stats")
@role_required("admin", "coach")
def create_stat():
    data = json_payload()
    error = require_fields(data, ["player_id", "stat_date"])
    if error:
        return fail(error)
    row = TechnicalStat(
        player_id=data["player_id"],
        training_record_id=data.get("training_record_id"),
        match_id=data.get("match_id"),
        stat_date=parse_date(data["stat_date"]),
        shots_made=data.get("shots_made", 0),
        shots_attempted=data.get("shots_attempted", 0),
        threes_made=data.get("threes_made", 0),
        threes_attempted=data.get("threes_attempted", 0),
        free_throws_made=data.get("free_throws_made", 0),
        free_throws_attempted=data.get("free_throws_attempted", 0),
        passes_success=data.get("passes_success", 0),
        passes_total=data.get("passes_total", 0),
        rebounds=data.get("rebounds", 0),
        steals=data.get("steals", 0),
        blocks=data.get("blocks", 0),
        turnovers=data.get("turnovers", 0),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "technical_stat", row.id)
    db.session.commit()
    return success(row.to_dict(), "技术统计已创建", 201)


@bp.put("/technical-stats/<int:stat_id>")
@role_required("admin", "coach")
def update_stat(stat_id):
    row = db.session.get(TechnicalStat, stat_id)
    if not row:
        return fail("技术统计不存在", 404)
    data = json_payload()
    if "stat_date" in data:
        data["stat_date"] = parse_date(data["stat_date"])
    update_model(
        row,
        data,
        [
            "player_id",
            "training_record_id",
            "match_id",
            "stat_date",
            "shots_made",
            "shots_attempted",
            "threes_made",
            "threes_attempted",
            "free_throws_made",
            "free_throws_attempted",
            "passes_success",
            "passes_total",
            "rebounds",
            "steals",
            "blocks",
            "turnovers",
            "remark",
        ],
    )
    write_operation_log("update", "technical_stat", row.id)
    db.session.commit()
    return success(row.to_dict())


@bp.delete("/technical-stats/<int:stat_id>")
@role_required("admin", "coach")
def delete_stat(stat_id):
    row = db.session.get(TechnicalStat, stat_id)
    if not row:
        return fail("技术统计不存在", 404)
    db.session.delete(row)
    write_operation_log("delete", "technical_stat", stat_id)
    db.session.commit()
    return success(message="技术统计已删除")

