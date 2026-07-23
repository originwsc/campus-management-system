from flask import Blueprint, jsonify
from db_util import DBUtil
from auth import login_required
from utils.response import success_response

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard/stats', methods=['GET'])
@login_required
def get_stats():
    db = DBUtil()
    try:
        db.connect()
        student_count = db.query("SELECT COUNT(*) as cnt FROM students WHERE status=1")[0]['cnt']
        class_count = db.query("SELECT COUNT(*) as cnt FROM classes")[0]['cnt']
        notice_count = db.query("SELECT COUNT(*) as cnt FROM notices")[0]['cnt']
        avg_score = db.query("SELECT AVG(score) as avg FROM scores")[0]['avg']
        return jsonify(success_response({
            "student_count": student_count,
            "class_count": class_count,
            "notice_count": notice_count,
            "avg_score": float(avg_score) if avg_score else 0
        }))
    except Exception as e:
        return jsonify(success_response({}))
    finally:
        db.close()
