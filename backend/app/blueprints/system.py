from flask import Blueprint, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.models import OperationLog, User
from app.schemas.validators import json_payload, require_fields, update_model
from app.utils.responses import fail, success
from app.utils.security import role_required, write_operation_log


bp = Blueprint("system", __name__)


@bp.get("/users")
@role_required("admin")
def list_users():
    query = User.query
    if request.args.get("role"):
        query = query.filter_by(role=request.args["role"])
    rows = query.order_by(User.id).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})


@bp.post("/users")
@role_required("admin")
def create_user():
    data = json_payload()
    error = require_fields(data, ["username", "password", "name", "role"])
    if error:
        return fail(error)
    if User.query.filter_by(username=data["username"]).first():
        return fail("用户名已存在")
    row = User(
        username=data["username"],
        name=data["name"],
        role=data["role"],
        team_id=data.get("team_id"),
        player_id=data.get("player_id"),
        is_active=data.get("is_active", True),
        remark=data.get("remark"),
    )
    row.set_password(data["password"])
    db.session.add(row)
    db.session.flush()
    write_operation_log("create", "user", row.id, row.username)
    db.session.commit()
    return success(row.to_dict(), "用户已创建", 201)


@bp.put("/users/<int:user_id>")
@role_required("admin")
def update_user(user_id):
    row = db.session.get(User, user_id)
    if not row:
        return fail("用户不存在", 404)
    data = json_payload()
    update_model(row, data, ["name", "role", "team_id", "player_id", "is_active", "remark"])
    if data.get("password"):
        row.set_password(data["password"])
    write_operation_log("update", "user", row.id, row.username)
    db.session.commit()
    return success(row.to_dict())


@bp.delete("/users/<int:user_id>")
@role_required("admin")
def delete_user(user_id):
    row = db.session.get(User, user_id)
    if not row:
        return fail("用户不存在", 404)
    db.session.delete(row)
    write_operation_log("delete", "user", user_id)
    db.session.commit()
    return success(message="用户已删除")


@bp.get("/operation-logs")
@jwt_required()
def list_logs():
    rows = OperationLog.query.order_by(OperationLog.created_at.desc()).limit(200).all()
    return success({"items": [row.to_dict() for row in rows], "total": len(rows)})

