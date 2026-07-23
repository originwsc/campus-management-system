from flask import Blueprint, request, jsonify
from db_util import DBUtil
from auth import create_token, login_required
from utils.response import success_response, error_response
import hashlib

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify(error_response(400, "用户名和密码不能为空"))

    db = DBUtil()
    try:
        db.connect()
        users = db.query(
            "SELECT id, username, password_hash, role FROM users WHERE username=%s",
            (username,)
        )
        if not users:
            return jsonify(error_response(10001, "用户名不存在"))
        user = users[0]
        input_hash = hashlib.sha256(password.encode()).hexdigest()
        if input_hash != user['password_hash']:
            return jsonify(error_response(10002, "密码错误"))

        token = create_token(user['id'], user['username'], user['role'])
        return jsonify(success_response({
            "token": token,
            "user_id": user['id'],
            "username": user['username'],
            "role": user['role'],
            "expire": 7200
        }, "登录成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@auth_bp.route('/refresh', methods=['POST'])
@login_required
def refresh():
    user = request.current_user
    new_token = create_token(user['user_id'], user['username'], user['role'])
    return jsonify(success_response({"token": new_token}, "Token刷新成功"))
