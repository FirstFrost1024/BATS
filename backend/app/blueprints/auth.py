from flask import Blueprint
from flask_jwt_extended import create_access_token, jwt_required

from app.extensions import db
from app.models import User
from app.schemas.validators import json_payload, require_fields
from app.utils.responses import fail, success
from app.utils.security import current_user, write_operation_log


bp = Blueprint("auth", __name__)


def menus_for_role(role):
    all_menus = [
        {"path": "/", "name": "数据看板", "icon": "DataAnalysis", "roles": ["admin", "coach", "player"]},
        {"path": "/players", "name": "球队球员", "icon": "User", "roles": ["admin", "coach"]},
        {"path": "/training", "name": "训练管理", "icon": "Calendar", "roles": ["admin", "coach"]},
        {"path": "/technical", "name": "技术分级", "icon": "TrendCharts", "roles": ["admin", "coach"]},
        {"path": "/physical", "name": "体能导入", "icon": "Upload", "roles": ["admin", "coach"]},
        {"path": "/fatigue", "name": "疲劳标记", "icon": "Warning", "roles": ["admin", "coach"]},
        {"path": "/matches", "name": "比赛统计", "icon": "Trophy", "roles": ["admin", "coach"]},
        {"path": "/analytics", "name": "分析报表", "icon": "Histogram", "roles": ["admin", "coach", "player"]},
        {"path": "/system", "name": "系统管理", "icon": "Setting", "roles": ["admin"]},
    ]
    return [menu for menu in all_menus if role in menu["roles"]]


@bp.post("/login")
def login():
    data = json_payload()
    error = require_fields(data, ["username", "password"])
    if error:
        return fail(error)
    user = User.query.filter_by(username=data["username"], is_active=True).first()
    if not user or not user.check_password(data["password"]):
        return fail("用户名或密码错误", 401)

    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    write_operation_log("login", "auth", user.id, "用户登录")
    db.session.commit()
    return success({"token": token, "user": user.to_dict(), "menus": menus_for_role(user.role)}, "登录成功")


@bp.get("/me")
@jwt_required()
def me():
    user = current_user()
    if not user:
        return fail("登录状态无效", 401)
    return success({"user": user.to_dict(), "menus": menus_for_role(user.role)})


@bp.post("/change-password")
@jwt_required()
def change_password():
    data = json_payload()
    error = require_fields(data, ["old_password", "new_password"])
    if error:
        return fail(error)
    user = current_user()
    if not user or not user.check_password(data["old_password"]):
        return fail("原密码错误", 400)
    user.set_password(data["new_password"])
    write_operation_log("change_password", "auth", user.id, "修改密码")
    db.session.commit()
    return success(message="密码已更新")


@bp.get("/menus")
@jwt_required()
def menus():
    user = current_user()
    return success(menus_for_role(user.role if user else "player"))
