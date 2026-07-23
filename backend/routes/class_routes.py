from flask import Blueprint, request, jsonify
from db_util import DBUtil
from auth import login_required, role_required
from utils.response import success_response, error_response, paged_response

class_bp = Blueprint('class', __name__)

@class_bp.route('/classes', methods=['GET'])
@login_required
def list_classes():
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 10, type=int)
    keyword = request.args.get('keyword')
    where = []
    params = []
    if keyword:
        where.append("(c.class_name LIKE %s OR c.department LIKE %s)")
        params.extend([f"%{keyword}%", f"%{keyword}%"])
    where_clause = (" WHERE " + " AND ".join(where)) if where else ""
    
    db = DBUtil()
    try:
        db.connect()
        total = db.query(f"SELECT COUNT(*) as cnt FROM classes c{where_clause}", params)[0]['cnt']
        classes = db.query(f"""
            SELECT c.*, u.real_name as head_teacher_name 
            FROM classes c LEFT JOIN users u ON c.head_teacher_id = u.id
            {where_clause} LIMIT %s OFFSET %s
        """, params + [size, (page-1)*size])
        return jsonify(success_response(paged_response(page, size, total, classes)))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@class_bp.route('/classes', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def add_class():
    data = request.get_json()
    if not data.get('class_name'):
        return jsonify(error_response(400, "班级名称不能为空"))
    db = DBUtil()
    try:
        db.connect()
        db.execute("INSERT INTO classes (class_name, grade, department, head_teacher_id) VALUES (%s,%s,%s,%s)",
                   (data['class_name'], data.get('grade'), data.get('department'), data.get('head_teacher_id')))
        return jsonify(success_response(None, "新增成功", 201))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@class_bp.route('/classes/<int:class_id>', methods=['PUT'])
@login_required
@role_required('admin', 'teacher')
def update_class(class_id):
    data = request.get_json()
    allowed = ['class_name', 'grade', 'department', 'head_teacher_id']
    updates = {k: data[k] for k in allowed if k in data}
    if not updates:
        return jsonify(error_response(400, "无有效更新字段"))
    set_clause = ", ".join([f"{k}=%s" for k in updates.keys()])
    values = list(updates.values()) + [class_id]
    db = DBUtil()
    try:
        db.connect()
        db.execute(f"UPDATE classes SET {set_clause} WHERE id=%s", values)
        return jsonify(success_response(None, "修改成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@class_bp.route('/classes/<int:class_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_class(class_id):
    db = DBUtil()
    try:
        db.connect()
        db.execute("DELETE FROM classes WHERE id=%s", (class_id,))
        return jsonify(success_response(None, "删除成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@class_bp.route('/classes/all', methods=['GET'])
@login_required
def get_all_classes():
    db = DBUtil()
    try:
        db.connect()
        classes = db.query("SELECT id, class_name FROM classes")
        return jsonify(success_response(classes))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()
