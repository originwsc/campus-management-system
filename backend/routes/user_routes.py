from flask import Blueprint, request, jsonify
from db_util import DBUtil
from auth import login_required, role_required
from utils.response import success_response, error_response, paged_response
import hashlib

user_bp = Blueprint('user', __name__)

@user_bp.route('/users', methods=['GET'])
@login_required
@role_required('admin')
def list_users():
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 10, type=int)
    keyword = request.args.get('keyword')
    where = []
    params = []
    if keyword:
        where.append("(username LIKE %s OR real_name LIKE %s)")
        params.extend([f"%{keyword}%", f"%{keyword}%"])
    where_clause = (" WHERE " + " AND ".join(where)) if where else ""
    
    db = DBUtil()
    try:
        db.connect()
        total = db.query(f"SELECT COUNT(*) as cnt FROM users{where_clause}", params)[0]['cnt']
        users = db.query(f"SELECT id,username,real_name,role,phone,status,create_time FROM users{where_clause} LIMIT %s OFFSET %s", params + [size, (page-1)*size])
        return jsonify(success_response(paged_response(page, size, total, users)))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@user_bp.route('/users', methods=['POST'])
@login_required
@role_required('admin')
def add_user():
    data = request.get_json()
    required = ['username', 'password', 'role']
    for field in required:
        if not data.get(field):
            return jsonify(error_response(400, f"{field}不能为空"))
    if data['role'] not in ('admin', 'teacher', 'student'):
        return jsonify(error_response(400, "角色无效"))
    
    db = DBUtil()
    try:
        db.connect()
        exists = db.query("SELECT id FROM users WHERE username=%s", (data['username'],))
        if exists:
            return jsonify(error_response(400, "用户名已存在"))
        pwd_hash = hashlib.sha256(data['password'].encode()).hexdigest()
        db.execute("INSERT INTO users (username, password_hash, real_name, role, phone) VALUES (%s,%s,%s,%s,%s)",
                   (data['username'], pwd_hash, data.get('real_name'), data['role'], data.get('phone')))
        return jsonify(success_response(None, "新增成功", 201))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@user_bp.route('/users/<int:user_id>', methods=['PUT'])
@login_required
@role_required('admin')
def update_user(user_id):
    data = request.get_json()
    allowed = ['real_name', 'phone', 'role', 'status']
    updates = {k: data[k] for k in allowed if k in data}
    if 'role' in updates and updates['role'] not in ('admin', 'teacher', 'student'):
        return jsonify(error_response(400, "角色无效"))
    if not updates:
        return jsonify(error_response(400, "无有效更新字段"))
    set_clause = ", ".join([f"{k}=%s" for k in updates.keys()])
    values = list(updates.values()) + [user_id]
    
    db = DBUtil()
    try:
        db.connect()
        db.execute(f"UPDATE users SET {set_clause} WHERE id=%s", values)
        return jsonify(success_response(None, "修改成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@user_bp.route('/users/<int:user_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_user(user_id):
    db = DBUtil()
    try:
        db.connect()
        db.execute("DELETE FROM users WHERE id=%s AND id != %s", (user_id, request.current_user['user_id']))
        return jsonify(success_response(None, "删除成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()
