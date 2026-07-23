import jwt
import datetime
from functools import wraps
from flask import request, jsonify
from config import SECRET_KEY, JWT_EXPIRATION_HOURS
from utils.response import error_response

def create_token(user_id, username, role):
    payload = {
        "user_id": user_id,
        "username": username,
        "role": role,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def verify_token(token):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify(error_response(401, "未提供认证Token"))
        payload = verify_token(token)
        if not payload:
            return jsonify(error_response(401, "Token无效或已过期"))
        request.current_user = payload
        return f(*args, **kwargs)
    return decorated

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not hasattr(request, 'current_user'):
                return jsonify(error_response(401, "未认证"))
            if request.current_user.get("role") not in roles:
                return jsonify(error_response(403, "权限不足"))
            return f(*args, **kwargs)
        return wrapper
    return decorator
