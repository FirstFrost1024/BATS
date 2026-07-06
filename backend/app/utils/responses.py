from flask import jsonify


def success(data=None, message="success", code=200):
    payload = {"code": code, "message": message, "data": data if data is not None else {}}
    return jsonify(payload), code


def fail(message="error", code=400, data=None):
    payload = {"code": code, "message": message, "data": data if data is not None else {}}
    return jsonify(payload), code

