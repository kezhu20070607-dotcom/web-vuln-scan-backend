# app.py
import json, re
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from celery.result import AsyncResult
from celery_app import run_scan_task, app as celery_instance

app = Flask(__name__)
CORS(app) # 开启跨域，支持前端联调

# --- 数据库配置 ---
app.config['JSON_AS_ASCII'] = False
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db' # ✅ 直接放在根目录，万无一失
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class ScanTask(db.Model):
    __tablename__ = 'scan_tasks'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    celery_id = db.Column(db.String(50), unique=True, nullable=False)
    url = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default='PENDING')
    result_json = db.Column(db.Text, nullable=True)

with app.app_context():
    db.create_all()

@app.route('/scan', methods=['POST'])
def submit_scan():
    data = request.get_json()
    if not data or 'url' not in data:
        return jsonify({"code": 400, "msg": "参数缺失"}), 400
    
    url = data['url']
    if not re.match(r'^https?://', url):
        return jsonify({"code": 400, "msg": "URL 格式非法"}), 400

    # 异步下发任务至 Kali
    task = run_scan_task.delay(url)
    
    new_t = ScanTask(celery_id=task.id, url=url)
    db.session.add(new_t)
    db.session.commit()
    
    return jsonify({"code": 200, "task_id": task.id, "msg": "任务已分发至离线节点"})

@app.route('/task/<task_id>', methods=['GET'])
def check_task(task_id):
    # 显式传入 app 避免 DisabledBackend 错误
    res = AsyncResult(task_id, app=celery_instance)
    db_task = ScanTask.query.filter_by(celery_id=task_id).first()
    
    if not db_task:
        return jsonify({"code": 404, "msg": "记录不存在"}), 404
    
    # 实时同步状态
    current_state = res.state
    result_data = None
    
    if current_state == 'SUCCESS':
        result_data = res.result
        if db_task.status != 'COMPLETED':
            db_task.status = 'COMPLETED'
            db_task.result_json = json.dumps(result_data, ensure_ascii=False)
            db.session.commit()
            
    return jsonify({
        "code": 200,
        "data": {
            "task_id": task_id,
            "status": current_state,
            "result": result_data or (json.loads(db_task.result_json) if db_task.result_json else None)
        }
    })

@app.route('/history', methods=['GET'])
def get_history():
    page = request.args.get('page', 1, type=int)
    pagination = ScanTask.query.order_by(ScanTask.id.desc()).paginate(page=page, per_page=10)
    
    history = []
    for t in pagination.items:
        history.append({
            "task_id": t.celery_id,
            "url": t.url,
            "status": t.status
        })
    return jsonify({"code": 200, "data": history, "total": pagination.total})


if __name__ == '__main__':
    # host='0.0.0.0' 表示允许外部访问
    app.run(debug=True, host='0.0.0.0', port=5000)