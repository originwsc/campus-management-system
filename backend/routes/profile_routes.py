from flask import Blueprint, request, jsonify
from db_util import DBUtil
from auth import login_required
from utils.response import success_response, error_response
import hashlib

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile/password', methods=['PUT'])
@login_required
def change_password():
    data = request.get_json()
    old_pwd = data.get('old_password')
    new_pwd = data.get('new_password')
    if not old_pwd or not new_pwd:
        return jsonify(error_response(400, "旧密码和新密码不能为空"))
    
    db = DBUtil()
    try:
        db.connect()
        user = db.query("SELECT password_hash FROM users WHERE id=%s", (request.current_user['user_id'],))
        if not user:
            return jsonify(error_response(404, "用户不存在"))
        if hashlib.sha256(old_pwd.encode()).hexdigest() != user[0]['password_hash']:
            return jsonify(error_response(400, "原密码错误"))
        
        new_hash = hashlib.sha256(new_pwd.encode()).hexdigest()
        db.execute("UPDATE users SET password_hash=%s WHERE id=%s", (new_hash, request.current_user['user_id']))
        return jsonify(success_response(None, "密码修改成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@profile_bp.route('/profile/info', methods=['PUT'])
@login_required
def update_profile():
    data = request.get_json()
    allowed = ['real_name', 'phone']
    updates = {k: data[k] for k in allowed if k in data}
    if not updates:
        return jsonify(error_response(400, "无有效更新字段"))
    set_clause = ", ".join([f"{k}=%s" for k in updates.keys()])
    values = list(updates.values()) + [request.current_user['user_id']]
    
    db = DBUtil()
    try:
        db.connect()
        db.execute(f"UPDATE users SET {set_clause} WHERE id=%s", values)
        return jsonify(success_response(None, "修改成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@profile_bp.route('/profile/info', methods=['GET'])
@login_required
def get_profile():
    db = DBUtil()
    try:
        db.connect()
        users = db.query("SELECT id, username, real_name, role, phone, create_time FROM users WHERE id=%s", (request.current_user['user_id'],))
        if not users:
            return jsonify(error_response(404, "用户不存在"))
        return jsonify(success_response(users[0]))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()
