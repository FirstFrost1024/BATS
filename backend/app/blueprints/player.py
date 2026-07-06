from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import Player, Team
from app.schemas.validators import json_payload, require_fields, update_model
from app.utils.responses import fail, success
from app.utils.security import role_required, write_operation_log


bp = Blueprint("player", __name__)


@bp.get("/teams")
@jwt_required()
def list_teams():
    rows = Team.query.order_by(Team.id).all()
    return success([row.to_dict() for row in rows])


@bp.post("/teams")
@role_required("admin", "coach")
def create_team():
    data = json_payload()
    error = require_fields(data, ["name"])
    if error:
        return fail(error)
    team = Team(
        name=data["name"],
        city=data.get("city"),
        level=data.get("level", "校园"),
        coach_name=data.get("coach_name"),
        status=data.get("status", "正常"),
        remark=data.get("remark"),
    )
    db.session.add(team)
    db.session.flush()
    write_operation_log("create", "team", team.id, team.name)
    db.session.commit()
    return success(team.to_dict(), "球队已创建", 201)


@bp.put("/teams/<int:team_id>")
@role_required("admin", "coach")
def update_team(team_id):
    team = db.session.get(Team, team_id)
    if not team:
        return fail("球队不存在", 404)
    update_model(team, json_payload(), ["name", "city", "level", "coach_name", "status", "remark"])
    write_operation_log("update", "team", team.id, team.name)
    db.session.commit()
    return success(team.to_dict())


@bp.get("/players")
@jwt_required()
def list_players():
    query = Player.query
    team_id = request.args.get("team_id")
    keyword = request.args.get("keyword")
    position = request.args.get("position")
    status = request.args.get("status")
    if team_id:
        query = query.filter_by(team_id=int(team_id))
    if keyword:
        query = query.filter(Player.name.contains(keyword) | Player.number.contains(keyword))
    if position:
        query = query.filter_by(position=position)
    if status:
        query = query.filter_by(status=status)
    rows = query.order_by(Player.number).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/players")
@role_required("admin", "coach")
def create_player():
    data = json_payload()
    error = require_fields(data, ["team_id", "name", "number", "position"])
    if error:
        return fail(error)
    player = Player(
        team_id=data["team_id"],
        name=data["name"],
        number=str(data["number"]),
        position=data["position"],
        height_cm=data.get("height_cm"),
        weight_kg=data.get("weight_kg"),
        status=data.get("status", "正常"),
        avatar=data.get("avatar"),
        remark=data.get("remark"),
    )
    db.session.add(player)
    db.session.flush()
    write_operation_log("create", "player", player.id, player.name)
    db.session.commit()
    return success(player.to_dict(), "球员已创建", 201)


@bp.get("/players/<int:player_id>")
@jwt_required()
def get_player(player_id):
    player = db.session.get(Player, player_id)
    if not player:
        return fail("球员不存在", 404)
    return success(player.to_dict())


@bp.put("/players/<int:player_id>")
@role_required("admin", "coach")
def update_player(player_id):
    player = db.session.get(Player, player_id)
    if not player:
        return fail("球员不存在", 404)
    update_model(
        player,
        json_payload(),
        ["team_id", "name", "number", "position", "height_cm", "weight_kg", "status", "avatar", "remark"],
    )
    write_operation_log("update", "player", player.id, player.name)
    db.session.commit()
    return success(player.to_dict())


@bp.delete("/players/<int:player_id>")
@role_required("admin", "coach")
def delete_player(player_id):
    player = db.session.get(Player, player_id)
    if not player:
        return fail("球员不存在", 404)
    write_operation_log("delete", "player", player.id, player.name)
    db.session.delete(player)
    db.session.commit()
    return success(message="球员已删除")

