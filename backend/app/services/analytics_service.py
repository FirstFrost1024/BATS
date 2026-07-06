from collections import defaultdict
from datetime import date

from sqlalchemy import func

from app.extensions import db
from app.models import (
    Alert,
    FatigueStatus,
    Match,
    MatchStat,
    PhysicalRecord,
    Player,
    TechnicalStat,
    TrainingQuality,
    TrainingRecord,
)


def fatigue_assessment(physical_record):
    load = physical_record.training_load or 0
    rpe = physical_record.rpe or 0
    sleep = physical_record.sleep_hours if physical_record.sleep_hours is not None else 8
    pain = physical_record.pain_score or 0
    risk_score = round(min(100, load / 10 + rpe * 4 + max(0, 8 - sleep) * 6 + pain * 5), 1)

    if risk_score >= 80 or pain >= 7 or rpe >= 9:
        return "高危", risk_score, "建议暂停高强度训练，安排恢复和队医评估。"
    if risk_score >= 60 or load >= 600 or sleep < 6:
        return "疲劳", risk_score, "建议降低训练强度，关注睡眠和肌肉酸痛。"
    if risk_score >= 40:
        return "关注", risk_score, "建议正常训练并持续观察恢复情况。"
    return "正常", risk_score, "状态稳定，可按计划训练。"


def compute_training_quality(training_record):
    attendance_rate = (
        training_record.attendance_count / training_record.expected_count * 100 if training_record.expected_count else 0
    )
    technical_scores = [
        stat.to_dict()["technical_score"]
        for stat in TechnicalStat.query.filter_by(training_record_id=training_record.id).all()
    ]
    technical_rate = sum(technical_scores) / len(technical_scores) if technical_scores else 75

    physical_records = PhysicalRecord.query.filter_by(record_date=training_record.record_date).all()
    reasonable_count = len([item for item in physical_records if 250 <= (item.training_load or 0) <= 650])
    physical_reasonable_rate = reasonable_count / len(physical_records) * 100 if physical_records else 80

    quality_score = round(
        attendance_rate * 0.2
        + (training_record.completion_rate or 0) * 0.25
        + technical_rate * 0.2
        + physical_reasonable_rate * 0.15
        + (training_record.tactical_success_rate or 0) * 0.1
        + (training_record.coach_score or 0) * 10 * 0.1,
        1,
    )

    existing = TrainingQuality.query.filter_by(training_record_id=training_record.id).first()
    quality = existing or TrainingQuality(training_record_id=training_record.id)
    quality.attendance_rate = round(attendance_rate, 1)
    quality.completion_rate = training_record.completion_rate or 0
    quality.technical_rate = round(technical_rate, 1)
    quality.physical_reasonable_rate = round(physical_reasonable_rate, 1)
    quality.tactical_success_rate = training_record.tactical_success_rate or 0
    quality.coach_score = training_record.coach_score or 0
    quality.quality_score = quality_score
    if not existing:
        db.session.add(quality)
    return quality


def build_dashboard():
    quality_rows = TrainingQuality.query.order_by(TrainingQuality.id).all()
    physical_rows = PhysicalRecord.query.order_by(PhysicalRecord.record_date).all()
    fatigue_rows = FatigueStatus.query.order_by(FatigueStatus.status_date.desc()).limit(10).all()

    avg_quality = db.session.query(func.avg(TrainingQuality.quality_score)).scalar() or 0
    avg_load = db.session.query(func.avg(PhysicalRecord.training_load)).scalar() or 0
    avg_tech = sum([row.to_dict()["technical_score"] for row in TechnicalStat.query.all()] or [0]) / max(
        TechnicalStat.query.count(), 1
    )

    load_by_date = defaultdict(list)
    for row in physical_rows:
        load_by_date[row.record_date.isoformat()].append(row.training_load)

    quality_trend = [
        {"date": db.session.get(TrainingRecord, item.training_record_id).record_date.isoformat(), "score": item.quality_score}
        for item in quality_rows
    ]
    load_trend = [
        {"date": item_date, "load": round(sum(values) / len(values), 1)} for item_date, values in sorted(load_by_date.items())
    ]

    return {
        "summary": {
            "player_count": Player.query.count(),
            "training_count": TrainingRecord.query.count(),
            "match_count": Match.query.count(),
            "avg_quality": round(avg_quality, 1),
            "avg_load": round(avg_load, 1),
            "avg_technical_score": round(avg_tech, 1),
            "open_alerts": Alert.query.filter(Alert.status != "已处理").count(),
        },
        "quality_trend": quality_trend,
        "load_trend": load_trend,
        "fatigue": [row.to_dict() for row in fatigue_rows],
        "technical_rank": technical_rank(),
        "load_rank": load_rank(),
    }


def technical_rank():
    scores = defaultdict(list)
    for stat in TechnicalStat.query.all():
        scores[stat.player_id].append(stat.to_dict()["technical_score"])
    rows = []
    for player_id, values in scores.items():
        player = db.session.get(Player, player_id)
        rows.append({"player_id": player_id, "player_name": player.name if player else "", "score": round(sum(values) / len(values), 1)})
    return sorted(rows, key=lambda row: row["score"], reverse=True)[:8]


def load_rank():
    rows = (
        db.session.query(PhysicalRecord.player_id, func.avg(PhysicalRecord.training_load).label("avg_load"))
        .group_by(PhysicalRecord.player_id)
        .order_by(func.avg(PhysicalRecord.training_load).desc())
        .limit(8)
        .all()
    )
    result = []
    for player_id, avg_load in rows:
        player = db.session.get(Player, player_id)
        result.append({"player_id": player_id, "player_name": player.name if player else "", "avg_load": round(avg_load or 0, 1)})
    return result


def player_dashboard(player_id):
    player = db.session.get(Player, player_id)
    if not player:
        return None
    technical = [item.to_dict() for item in TechnicalStat.query.filter_by(player_id=player_id).order_by(TechnicalStat.stat_date).all()]
    physical = [item.to_dict() for item in PhysicalRecord.query.filter_by(player_id=player_id).order_by(PhysicalRecord.record_date).all()]
    fatigue = [item.to_dict() for item in FatigueStatus.query.filter_by(player_id=player_id).order_by(FatigueStatus.status_date).all()]
    matches = [item.to_dict() for item in MatchStat.query.filter_by(player_id=player_id).all()]
    return {"player": player.to_dict(), "technical": technical, "physical": physical, "fatigue": fatigue, "matches": matches}


def period_comparison(player_id=None):
    query = PhysicalRecord.query
    if player_id:
        query = query.filter_by(player_id=player_id)
    grouped = defaultdict(list)
    for row in query.order_by(PhysicalRecord.record_date).all():
        iso_year, iso_week, _ = row.record_date.isocalendar()
        grouped[f"{iso_year}-W{iso_week:02d}"].append(row.training_load)
    series = [{"period": key, "avg_load": round(sum(values) / len(values), 1)} for key, values in sorted(grouped.items())]
    for index, item in enumerate(series):
        previous = series[index - 1]["avg_load"] if index else None
        item["change_rate"] = round((item["avg_load"] - previous) / previous * 100, 1) if previous else 0
    return series

