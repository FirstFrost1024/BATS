from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import FatigueStatus, PhysicalRecord
from app.services.analytics_service import fatigue_assessment
from app.utils.responses import fail, success
from app.utils.security import role_required, write_operation_log


bp = Blueprint("fatigue", __name__)


@bp.get("/fatigue-statuses")
@jwt_required()
def list_statuses():
    query = FatigueStatus.query
    if request.args.get("player_id"):
        query = query.filter_by(player_id=int(request.args["player_id"]))
    if request.args.get("level"):
        query = query.filter_by(level=request.args["level"])
    rows = query.order_by(FatigueStatus.status_date.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/fatigue/auto-generate")
@role_required("admin", "coach")
def auto_generate():
    created = 0
    for record in PhysicalRecord.query.order_by(PhysicalRecord.record_date.desc()).all():
        fatigue = FatigueStatus.query.filter_by(physical_record_id=record.id).first()
        if fatigue:
            continue
        level, risk_score, advice = fatigue_assessment(record)
        db.session.add(
            FatigueStatus(
                player_id=record.player_id,
                physical_record_id=record.id,
                status_date=record.record_date,
                level=level,
                risk_score=risk_score,
                source="自动",
                advice=advice,
            )
        )
        created += 1
    write_operation_log("auto_generate", "fatigue_status", detail=f"生成 {created} 条疲劳标记")
    db.session.commit()
    return success({"created_count": created}, "疲劳状态已自动生成")


@bp.put("/fatigue-statuses/<int:status_id>")
@role_required("admin", "coach")
def update_status(status_id):
    row = db.session.get(FatigueStatus, status_id)
    if not row:
        return fail("疲劳状态不存在", 404)
    data = request.get_json(silent=True) or {}
    if data.get("level"):
        row.level = data["level"]
    if data.get("risk_score") is not None:
        row.risk_score = data["risk_score"]
    if data.get("advice"):
        row.advice = data["advice"]
    row.source = "手动"
    row.remark = data.get("remark", row.remark)
    write_operation_log("manual_update", "fatigue_status", row.id, row.level)
    db.session.commit()
    return success(row.to_dict(), "疲劳状态已调整")

