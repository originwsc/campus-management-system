from flask import Blueprint, request, jsonify, Response
from db_util import DBUtil
from auth import login_required, role_required
from utils.response import success_response, error_response, paged_response
import csv
import io

stu_bp = Blueprint('student', __name__)

@stu_bp.route('/students', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def add_student():
    data = request.get_json()
    required = ['student_no', 'name', 'gender', 'class_id']
    for field in required:
        if not data.get(field):
            return jsonify(error_response(400, f"{field}不能为空"))
    db = DBUtil()
    try:
        db.connect()
        db.execute("INSERT INTO students (student_no, name, gender, class_id, phone) VALUES (%s,%s,%s,%s,%s)",
                   (data['student_no'], data['name'], data['gender'], data['class_id'], data.get('phone')))
        return jsonify(success_response(None, "新增成功", 201))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@stu_bp.route('/students', methods=['GET'])
@login_required
def list_students():
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 10, type=int)
    student_no = request.args.get('student_no')
    name = request.args.get('name')
    class_id = request.args.get('class_id', type=int)
    where = []
    params = []
    if student_no:
        where.append("s.student_no LIKE %s")
        params.append(f"%{student_no}%")
    if name:
        where.append("s.name LIKE %s")
        params.append(f"%{name}%")
    if class_id:
        where.append("s.class_id = %s")
        params.append(class_id)
    where_clause = (" WHERE " + " AND ".join(where)) if where else ""
    
    db = DBUtil()
    try:
        db.connect()
        total = db.query(f"SELECT COUNT(*) as cnt FROM students s{where_clause}", params)[0]['cnt']
        students = db.query(f"""
            SELECT s.*, c.class_name
            FROM students s LEFT JOIN classes c ON s.class_id = c.id
            {where_clause} LIMIT %s OFFSET %s
        """, params + [size, (page-1)*size])
        return jsonify(success_response(paged_response(page, size, total, students)))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@stu_bp.route('/students/<int:student_id>', methods=['GET'])
@login_required
def get_student(student_id):
    db = DBUtil()
    try:
        db.connect()
        students = db.query("SELECT * FROM students WHERE id=%s", (student_id,))
        if not students:
            return jsonify(error_response(20001, "学生不存在"))
        return jsonify(success_response(students[0]))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@stu_bp.route('/students/<int:student_id>', methods=['PUT'])
@login_required
@role_required('admin', 'teacher')
def update_student(student_id):
    data = request.get_json()
    allowed = ['name', 'gender', 'class_id', 'phone']
    updates = {k: data[k] for k in allowed if k in data}
    if not updates:
        return jsonify(error_response(400, "无有效更新字段"))
    set_clause = ", ".join([f"{k}=%s" for k in updates.keys()])
    values = list(updates.values()) + [student_id]
    db = DBUtil()
    try:
        db.connect()
        db.execute(f"UPDATE students SET {set_clause} WHERE id=%s", values)
        return jsonify(success_response(None, "修改成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@stu_bp.route('/students/<int:student_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_student(student_id):
    db = DBUtil()
    try:
        db.connect()
        scores = db.query("SELECT COUNT(*) as cnt FROM scores WHERE student_id=%s", (student_id,))
        if scores[0]['cnt'] > 0:
            db.execute("UPDATE students SET status=0 WHERE id=%s", (student_id,))
        else:
            db.execute("DELETE FROM students WHERE id=%s", (student_id,))
        return jsonify(success_response(None, "删除成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@stu_bp.route('/students/import', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def import_students():
    if 'file' not in request.files:
        return jsonify(error_response(400, "请上传文件"))
    file = request.files['file']
    if file.filename == '':
        return jsonify(error_response(400, "文件名为空"))
    try:
        stream = io.StringIO(file.stream.read().decode("utf-8"))
        reader = csv.DictReader(stream)
        db = DBUtil()
        db.connect()
        count = 0
        for row in reader:
            student_no = row.get('student_no')
            name = row.get('name')
            gender = row.get('gender')
            class_id = row.get('class_id')
            phone = row.get('phone')
            if not student_no or not name:
                continue
            db.execute("INSERT INTO students (student_no, name, gender, class_id, phone) VALUES (%s,%s,%s,%s,%s)",
                       (student_no, name, gender, class_id, phone))
            count += 1
        db.close()
        return jsonify(success_response({"imported": count}, f"成功导入{count}条记录"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))

@stu_bp.route('/students/export', methods=['GET'])
@login_required
def export_students():
    db = DBUtil()
    try:
        db.connect()
        students = db.query("SELECT student_no, name, gender, class_id, phone FROM students")
        si = io.StringIO()
        writer = csv.writer(si)
        writer.writerow(['student_no', 'name', 'gender', 'class_id', 'phone'])
        for s in students:
            writer.writerow([s['student_no'], s['name'], s['gender'], s['class_id'], s.get('phone','')])
        output = si.getvalue()
        return Response(output, mimetype="text/csv", headers={"Content-Disposition": "attachment;filename=students.csv"})
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()
