from flask import Flask
from flask_cors import CORS
import logging
from routes.auth_routes import auth_bp
from routes.profile_routes import profile_bp
from routes.user_routes import user_bp
from routes.class_routes import class_bp
from routes.student_routes import stu_bp
from routes.score_routes import score_bp
from routes.notice_routes import notice_bp
from routes.dashboard_routes import dashboard_bp

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(name)s: %(message)s',
    handlers=[
        logging.FileHandler("app.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)

app = Flask(__name__)
CORS(app, supports_credentials=True)

app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
app.register_blueprint(profile_bp, url_prefix='/api/v1')
app.register_blueprint(user_bp, url_prefix='/api/v1')
app.register_blueprint(class_bp, url_prefix='/api/v1')
app.register_blueprint(stu_bp, url_prefix='/api/v1')
app.register_blueprint(score_bp, url_prefix='/api/v1')
app.register_blueprint(notice_bp, url_prefix='/api/v1')
app.register_blueprint(dashboard_bp, url_prefix='/api/v1')

@app.route('/')
def health():
    return {"code": 200, "msg": "server running", "data": {"service": "campus-student-system"}}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
