from flask import Blueprint, request, jsonify
from db_util import DBUtil
from auth import login_required, role_required
from utils.response import success_response, error_response, paged_response

notice_bp = Blueprint('notice', __name__)

@notice_bp.route('/notices', methods=['GET'])
@login_required
def list_notices():
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 10, type=int)
    keyword = request.args.get('keyword')
    where = []
    params = []
    if keyword:
        where.append("(title LIKE %s OR content LIKE %s)")
        params.extend([f"%{keyword}%", f"%{keyword}%"])
    where_clause = (" WHERE " + " AND ".join(where)) if where else ""
    
    db = DBUtil()
    try:
        db.connect()
        total = db.query(f"SELECT COUNT(*) as cnt FROM notices{where_clause}", params)[0]['cnt']
        notices = db.query(f"""
            SELECT n.*, u.real_name as publisher_name 
            FROM notices n LEFT JOIN users u ON n.publisher_id = u.id
            {where_clause} ORDER BY n.create_time DESC LIMIT %s OFFSET %s
        """, params + [size, (page-1)*size])
        return jsonify(success_response(paged_response(page, size, total, notices)))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@notice_bp.route('/notices', methods=['POST'])
@login_required
@role_required('admin')
def add_notice():
    data = request.get_json()
    if not data.get('title') or not data.get('content'):
        return jsonify(error_response(400, "标题和内容不能为空"))
    db = DBUtil()
    try:
        db.connect()
        db.execute("INSERT INTO notices (title, content, publisher_id) VALUES (%s,%s,%s)",
                   (data['title'], data['content'], request.current_user['user_id']))
        return jsonify(success_response(None, "发布成功", 201))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@notice_bp.route('/notices/<int:notice_id>', methods=['PUT'])
@login_required
@role_required('admin')
def update_notice(notice_id):
    data = request.get_json()
    allowed = ['title', 'content']
    updates = {k: data[k] for k in allowed if k in data}
    if not updates:
        return jsonify(error_response(400, "无有效更新字段"))
    set_clause = ", ".join([f"{k}=%s" for k in updates.keys()])
    values = list(updates.values()) + [notice_id]
    db = DBUtil()
    try:
        db.connect()
        db.execute(f"UPDATE notices SET {set_clause} WHERE id=%s", values)
        return jsonify(success_response(None, "修改成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@notice_bp.route('/notices/<int:notice_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_notice(notice_id):
    db = DBUtil()
    try:
        db.connect()
        db.execute("DELETE FROM notices WHERE id=%s", (notice_id,))
        return jsonify(success_response(None, "删除成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@notice_bp.route('/notices/<int:notice_id>', methods=['GET'])
@login_required
def get_notice(notice_id):
    db = DBUtil()
    try:
        db.connect()
        notices = db.query("SELECT * FROM notices WHERE id=%s", (notice_id,))
        if not notices:
            return jsonify(error_response(404, "公告不存在"))
        return jsonify(success_response(notices[0]))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()
