from flask import Blueprint, request, jsonify
from db_util import DBUtil
from auth import login_required, role_required
from utils.response import success_response, error_response, paged_response

score_bp = Blueprint('score', __name__)

@score_bp.route('/scores', methods=['POST'])
@login_required
@role_required('admin', 'teacher')
def add_score():
    data = request.get_json()
    db = DBUtil()
    try:
        db.connect()
        db.execute("INSERT INTO scores (student_id, course_id, score, exam_type, exam_date) VALUES (%s,%s,%s,%s,%s)",
                   (data['student_id'], data['course_id'], data['score'], data['exam_type'], data['exam_date']))
        return jsonify(success_response(None, "新增成功", 201))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@score_bp.route('/scores', methods=['GET'])
@login_required
def list_scores():
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 10, type=int)
    student_id = request.args.get('student_id', type=int)
    course_id = request.args.get('course_id', type=int)
    where = []
    params = []
    if student_id:
        where.append("sc.student_id = %s")
        params.append(student_id)
    if course_id:
        where.append("sc.course_id = %s")
        params.append(course_id)
    where_clause = (" WHERE " + " AND ".join(where)) if where else ""
    
    db = DBUtil()
    try:
        db.connect()
        total = db.query(f"SELECT COUNT(*) as cnt FROM scores sc{where_clause}", params)[0]['cnt']
        scores = db.query(f"""
            SELECT sc.*, s.name as student_name, c.course_name 
            FROM scores sc 
            JOIN students s ON sc.student_id = s.id
            JOIN courses c ON sc.course_id = c.id
            {where_clause} LIMIT %s OFFSET %s
        """, params + [size, (page-1)*size])
        return jsonify(success_response(paged_response(page, size, total, scores)))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@score_bp.route('/scores/<int:score_id>', methods=['PUT'])
@login_required
@role_required('admin', 'teacher')
def update_score(score_id):
    data = request.get_json()
    allowed = ['score', 'exam_type', 'exam_date']
    updates = {k: data[k] for k in allowed if k in data}
    if not updates:
        return jsonify(error_response(400, "无有效更新字段"))
    set_clause = ", ".join([f"{k}=%s" for k in updates.keys()])
    values = list(updates.values()) + [score_id]
    db = DBUtil()
    try:
        db.connect()
        db.execute(f"UPDATE scores SET {set_clause} WHERE id=%s", values)
        return jsonify(success_response(None, "修改成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@score_bp.route('/scores/<int:score_id>', methods=['DELETE'])
@login_required
@role_required('admin')
def delete_score(score_id):
    db = DBUtil()
    try:
        db.connect()
        db.execute("DELETE FROM scores WHERE id=%s", (score_id,))
        return jsonify(success_response(None, "删除成功"))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@score_bp.route('/scores/analysis', methods=['GET'])
@login_required
def score_analysis():
    course_id = request.args.get('course_id', type=int)
    db = DBUtil()
    try:
        db.connect()
        stats = db.query(
            "SELECT AVG(score) as avg_score, MAX(score) as max_score, MIN(score) as min_score FROM scores WHERE course_id=%s",
            (course_id,)
        )[0]
        return jsonify(success_response(stats))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()

@score_bp.route('/scores/ranking', methods=['GET'])
@login_required
def score_ranking():
    course_id = request.args.get('course_id', type=int)
    db = DBUtil()
    try:
        db.connect()
        if course_id:
            ranking = db.query("""
                SELECT s.name, sc.score, c.course_name 
                FROM scores sc 
                JOIN students s ON sc.student_id = s.id 
                JOIN courses c ON sc.course_id = c.id 
                WHERE sc.course_id = %s 
                ORDER BY sc.score DESC
            """, (course_id,))
        else:
            ranking = db.query("""
                SELECT s.name, SUM(sc.score) as total_score 
                FROM scores sc 
                JOIN students s ON sc.student_id = s.id 
                GROUP BY sc.student_id 
                ORDER BY total_score DESC
            """)
        return jsonify(success_response(ranking))
    except Exception as e:
        return jsonify(error_response(500, str(e)))
    finally:
        db.close()
