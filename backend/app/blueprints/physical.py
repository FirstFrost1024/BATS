from datetime import datetime

from flask import Blueprint, request, send_file
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import FatigueStatus, PhysicalImportBatch, PhysicalRecord
from app.schemas.validators import json_payload, parse_date, require_fields, update_model
from app.services.analytics_service import fatigue_assessment
from app.services.import_service import build_template_workbook, parse_upload, validate_rows
from app.utils.responses import fail, success
from app.utils.security import current_user, role_required, write_operation_log


bp = Blueprint("physical", __name__)


@bp.get("/physical/template")
@jwt_required()
def download_template():
    output = build_template_workbook()
    return send_file(
        output,
        as_attachment=True,
        download_name="bats_physical_import_template.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@bp.get("/physical-records")
@jwt_required()
def list_records():
    query = PhysicalRecord.query
    if request.args.get("player_id"):
        query = query.filter_by(player_id=int(request.args["player_id"]))
    if request.args.get("batch_id"):
        query = query.filter_by(batch_id=int(request.args["batch_id"]))
    rows = query.order_by(PhysicalRecord.record_date.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/physical-records")
@role_required("admin", "coach")
def create_record():
    data = json_payload()
    error = require_fields(data, ["player_id", "record_date", "duration_minutes", "rpe"])
    if error:
        return fail(error)
    training_load = float(data.get("training_load") or int(data["duration_minutes"]) * float(data["rpe"]))
    row = PhysicalRecord(
        player_id=data["player_id"],
        record_date=parse_date(data["record_date"]),
        duration_minutes=data["duration_minutes"],
        rpe=data["rpe"],
        training_load=training_load,
        heart_rate=data.get("heart_rate"),
        sleep_hours=data.get("sleep_hours"),
        pain_score=data.get("pain_score", 0),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    _upsert_fatigue(row)
    write_operation_log("create", "physical_record", row.id)
    db.session.commit()
    return success(row.to_dict(), "体能记录已创建", 201)


@bp.put("/physical-records/<int:record_id>")
@role_required("admin", "coach")
def update_record(record_id):
    row = db.session.get(PhysicalRecord, record_id)
    if not row:
        return fail("体能记录不存在", 404)
    data = json_payload()
    if "record_date" in data:
        data["record_date"] = parse_date(data["record_date"])
    update_model(
        row,
        data,
        ["player_id", "record_date", "duration_minutes", "rpe", "heart_rate", "sleep_hours", "pain_score", "remark"],
    )
    row.training_load = float(data.get("training_load") or row.duration_minutes * row.rpe)
    _upsert_fatigue(row)
    write_operation_log("update", "physical_record", row.id)
    db.session.commit()
    return success(row.to_dict())


@bp.post("/physical/import/preview")
@role_required("admin", "coach")
def preview_import():
    upload = request.files.get("file")
    if not upload:
        return fail("请上传体能数据文件")
    try:
        rows = parse_upload(upload)
    except ValueError as exc:
        return fail(str(exc))
    preview = validate_rows(rows)
    return success(
        {
            "items": preview,
            "total": len(preview),
            "valid_count": len([row for row in preview if row["valid"]]),
            "failed_count": len([row for row in preview if not row["valid"]]),
        }
    )


@bp.post("/physical/import/commit")
@role_required("admin", "coach")
def commit_import():
    data = json_payload()
    rows = data.get("rows") or []
    if not rows:
        return fail("没有可导入的数据")
    preview = validate_rows(rows)
    valid_rows = [row for row in preview if row["valid"]]
    if not valid_rows:
        return fail("导入数据全部校验失败", data={"items": preview})

    user = current_user()
    batch = PhysicalImportBatch(
        batch_no=f"PHY{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
        file_name=data.get("file_name", "manual-preview.xlsx"),
        imported_by=user.id if user else None,
        total_count=len(preview),
        success_count=len(valid_rows),
        failed_count=len(preview) - len(valid_rows),
    )
    db.session.add(batch)
    db.session.flush()

    records = []
    for row in valid_rows:
        training_load = int(row["duration_minutes"]) * float(row["rpe"])
        record = PhysicalRecord(
            batch_id=batch.id,
            player_id=row["player_id"],
            record_date=parse_date(row["date"]),
            duration_minutes=row["duration_minutes"],
            rpe=row["rpe"],
            training_load=training_load,
            heart_rate=row.get("heart_rate"),
            sleep_hours=row.get("sleep_hours"),
            pain_score=row.get("pain_score", 0),
        )
        db.session.add(record)
        db.session.flush()
        _upsert_fatigue(record)
        records.append(record.to_dict())
    write_operation_log("import", "physical_record", batch.id, f"导入 {len(records)} 条体能记录")
    db.session.commit()
    return success({"batch": batch.to_dict(), "records": records, "preview": preview}, "体能数据已导入", 201)


@bp.get("/physical/import-batches")
@jwt_required()
def list_batches():
    rows = PhysicalImportBatch.query.order_by(PhysicalImportBatch.created_at.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/physical/import-batches/<int:batch_id>/rollback")
@role_required("admin", "coach")
def rollback_batch(batch_id):
    batch = db.session.get(PhysicalImportBatch, batch_id)
    if not batch:
        return fail("导入批次不存在", 404)
    records = PhysicalRecord.query.filter_by(batch_id=batch_id).all()
    ids = [row.id for row in records]
    if ids:
        FatigueStatus.query.filter(FatigueStatus.physical_record_id.in_(ids)).delete(synchronize_session=False)
        PhysicalRecord.query.filter(PhysicalRecord.id.in_(ids)).delete(synchronize_session=False)
    batch.status = "已回滚"
    write_operation_log("rollback", "physical_import_batch", batch.id, batch.batch_no)
    db.session.commit()
    return success({"removed_count": len(ids)}, "导入批次已回滚")


def _upsert_fatigue(record):
    level, risk_score, advice = fatigue_assessment(record)
    fatigue = FatigueStatus.query.filter_by(physical_record_id=record.id).first()
    if not fatigue:
        fatigue = FatigueStatus(player_id=record.player_id, physical_record_id=record.id)
        db.session.add(fatigue)
    fatigue.status_date = record.record_date
    fatigue.level = level
    fatigue.risk_score = risk_score
    fatigue.source = "自动"
    fatigue.advice = advice
    return fatigue

