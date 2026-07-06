import csv
from io import StringIO

from flask import Blueprint, Response, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import Alert, Match, MatchStat, TrainingQuality, TrainingRecord
from app.schemas.validators import json_payload
from app.services.analytics_service import build_dashboard, compute_training_quality, period_comparison, player_dashboard
from app.utils.responses import fail, success
from app.utils.security import role_required, write_operation_log


bp = Blueprint("analytics", __name__)


@bp.get("/analytics/dashboard")
@jwt_required()
def dashboard():
    return success(build_dashboard())


@bp.get("/analytics/players/<int:player_id>")
@jwt_required()
def player_detail(player_id):
    data = player_dashboard(player_id)
    if not data:
        return fail("球员不存在", 404)
    return success(data)


@bp.get("/analytics/quality")
@jwt_required()
def quality_list():
    rows = TrainingQuality.query.order_by(TrainingQuality.id.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/analytics/quality/recompute")
@role_required("admin", "coach")
def recompute_quality():
    count = 0
    for record in TrainingRecord.query.all():
        compute_training_quality(record)
        count += 1
    write_operation_log("recompute", "training_quality", detail=f"重算 {count} 条训练质量")
    db.session.commit()
    return success({"count": count}, "训练质量已重新计算")


@bp.get("/analytics/comparison")
@jwt_required()
def comparison():
    player_id = request.args.get("player_id", type=int)
    return success(period_comparison(player_id))


@bp.get("/alerts")
@jwt_required()
def list_alerts():
    query = Alert.query
    if request.args.get("status"):
        query = query.filter_by(status=request.args["status"])
    if request.args.get("level"):
        query = query.filter_by(level=request.args["level"])
    rows = query.order_by(Alert.created_at.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/alerts")
@role_required("admin", "coach")
def create_alert():
    data = json_payload()
    if not data.get("alert_type") or not data.get("message"):
        return fail("预警类型和内容不能为空")
    row = Alert(
        player_id=data.get("player_id"),
        alert_type=data["alert_type"],
        level=data.get("level", "中"),
        message=data["message"],
        status=data.get("status", "未处理"),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "alert", row.id, row.alert_type)
    db.session.commit()
    return success(row.to_dict(), "预警已创建", 201)


@bp.put("/alerts/<int:alert_id>")
@role_required("admin", "coach")
def update_alert(alert_id):
    row = db.session.get(Alert, alert_id)
    if not row:
        return fail("预警不存在", 404)
    data = json_payload()
    for field in ["level", "message", "status", "remark"]:
        if field in data:
            setattr(row, field, data[field])
    write_operation_log("update", "alert", row.id, row.status)
    db.session.commit()
    return success(row.to_dict())


@bp.get("/reports/training.csv")
@jwt_required()
def export_training_report():
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["record_id", "record_date", "attendance_rate", "completion_rate", "quality_score"])
    for quality in TrainingQuality.query.order_by(TrainingQuality.id).all():
        record = db.session.get(TrainingRecord, quality.training_record_id)
        writer.writerow([
            quality.training_record_id,
            record.record_date.isoformat() if record else "",
            quality.attendance_rate,
            quality.completion_rate,
            quality.quality_score,
        ])
    return _csv_response(output.getvalue(), "bats_training_report.csv")


@bp.get("/reports/matches.csv")
@jwt_required()
def export_match_report():
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["match_id", "date", "opponent", "score", "player_id", "points", "rebounds", "assists"])
    for stat in MatchStat.query.order_by(MatchStat.match_id).all():
        match = db.session.get(Match, stat.match_id)
        writer.writerow([
            stat.match_id,
            match.match_date.isoformat() if match else "",
            match.opponent if match else "",
            f"{match.team_score}-{match.opponent_score}" if match else "",
            stat.player_id,
            stat.points,
            stat.rebounds,
            stat.assists,
        ])
    return _csv_response(output.getvalue(), "bats_match_report.csv")


def _csv_response(content, filename):
    return Response(
        "\ufeff" + content,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )

