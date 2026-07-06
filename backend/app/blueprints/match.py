from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import Match, MatchStat
from app.schemas.validators import json_payload, parse_date, require_fields, update_model
from app.utils.responses import fail, success
from app.utils.security import role_required, write_operation_log


bp = Blueprint("match", __name__)


@bp.get("/matches")
@jwt_required()
def list_matches():
    query = Match.query
    if request.args.get("team_id"):
        query = query.filter_by(team_id=int(request.args["team_id"]))
    rows = query.order_by(Match.match_date.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/matches")
@role_required("admin", "coach")
def create_match():
    data = json_payload()
    error = require_fields(data, ["team_id", "opponent", "match_date"])
    if error:
        return fail(error)
    row = Match(
        team_id=data["team_id"],
        opponent=data["opponent"],
        match_date=parse_date(data["match_date"]),
        match_type=data.get("match_type", "友谊赛"),
        location=data.get("location"),
        team_score=data.get("team_score", 0),
        opponent_score=data.get("opponent_score", 0),
        result=data.get("result"),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "match", row.id, row.opponent)
    db.session.commit()
    return success(row.to_dict(), "比赛已创建", 201)


@bp.put("/matches/<int:match_id>")
@role_required("admin", "coach")
def update_match(match_id):
    row = db.session.get(Match, match_id)
    if not row:
        return fail("比赛不存在", 404)
    data = json_payload()
    if "match_date" in data:
        data["match_date"] = parse_date(data["match_date"])
    update_model(
        row,
        data,
        ["team_id", "opponent", "match_date", "match_type", "location", "team_score", "opponent_score", "result", "remark"],
    )
    write_operation_log("update", "match", row.id, row.opponent)
    db.session.commit()
    return success(row.to_dict())


@bp.get("/match-stats")
@jwt_required()
def list_match_stats():
    query = MatchStat.query
    if request.args.get("match_id"):
        query = query.filter_by(match_id=int(request.args["match_id"]))
    if request.args.get("player_id"):
        query = query.filter_by(player_id=int(request.args["player_id"]))
    rows = query.order_by(MatchStat.id.desc()).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/match-stats")
@role_required("admin", "coach")
def create_match_stat():
    data = json_payload()
    error = require_fields(data, ["match_id", "player_id"])
    if error:
        return fail(error)
    row = MatchStat(
        match_id=data["match_id"],
        player_id=data["player_id"],
        points=data.get("points", 0),
        rebounds=data.get("rebounds", 0),
        assists=data.get("assists", 0),
        steals=data.get("steals", 0),
        blocks=data.get("blocks", 0),
        turnovers=data.get("turnovers", 0),
        minutes=data.get("minutes", 0),
        remark=data.get("remark"),
    )
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "match_stat", row.id)
    db.session.commit()
    return success(row.to_dict(), "比赛统计已创建", 201)


@bp.put("/match-stats/<int:stat_id>")
@role_required("admin", "coach")
def update_match_stat(stat_id):
    row = db.session.get(MatchStat, stat_id)
    if not row:
        return fail("比赛统计不存在", 404)
    update_model(row, json_payload(), ["points", "rebounds", "assists", "steals", "blocks", "turnovers", "minutes", "remark"])
    write_operation_log("update", "match_stat", row.id)
    db.session.commit()
    return success(row.to_dict())

