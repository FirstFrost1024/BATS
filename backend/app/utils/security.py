from functools import wraps

from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request

from app.extensions import db
from app.models import OperationLog, User
from app.utils.responses import fail


def current_user():
    try:
        user_id = get_jwt_identity()
    except Exception:
        return None
    if not user_id:
        return None
    return db.session.get(User, int(user_id))


def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            role = claims.get("role")
            if roles and role not in roles:
                return fail("权限不足", 403)
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def write_operation_log(action, resource, resource_id=None, detail=None):
    user = current_user()
    db.session.add(
        OperationLog(
            user_id=user.id if user else None,
            action=action,
            resource=resource,
            resource_id=str(resource_id) if resource_id is not None else None,
            detail=detail,
        )
    )
