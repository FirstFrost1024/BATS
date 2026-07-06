from datetime import date, datetime

from flask import request


def json_payload():
    return request.get_json(silent=True) or {}


def require_fields(data, fields):
    missing = [field for field in fields if data.get(field) in (None, "")]
    if missing:
        return f"缺少必填字段: {', '.join(missing)}"
    return None


def parse_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    return datetime.strptime(str(value), "%Y-%m-%d").date()


def to_int(value, default=None):
    if value in (None, ""):
        return default
    return int(value)


def to_float(value, default=None):
    if value in (None, ""):
        return default
    return float(value)


def update_model(model, data, fields):
    for field in fields:
        if field in data:
            setattr(model, field, data[field])
    return model

