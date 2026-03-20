from flask import Flask, request, jsonify, send_from_directory, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from models import db, User, Task
from datetime import datetime, date, timedelta
import os
import sys
import csv
from io import StringIO

if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
    backend_path = os.path.join(base_path, 'backend')
else:
    backend_path = os.path.join(os.path.dirname(__file__))

if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

frontend_folder = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
app = Flask(__name__, static_folder=frontend_folder, static_url_path='')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
CORS(app)

with app.app_context():
    db.create_all()

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(app.static_folder, path)

@app.route('/api/export', methods=['GET'])
def export_tasks():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    tasks = Task.query.filter_by(user_id=user_id).order_by(Task.deadline).all()

    si = StringIO()
    cw = csv.writer(si)

    cw.writerow(['ID', 'Название', 'Описание', 'Дедлайн', 'Приоритет', 'Категория', 'Статус', 'Дата создания'])
    for task in tasks:
        cw.writerow([
            task.id,
            task.title,
            task.description,
            task.deadline.isoformat() if task.deadline else '',
            task.priority,
            task.category,
            'Выполнено' if task.status else 'В работе',
            task.created_at.isoformat()
        ])

    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=tasks_export.csv"
    output.headers["Content-type"] = "text/csv; charset=utf-8"
    return output

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    if not name or not email:
        return jsonify({'error': 'Name and email required'}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        user = User(name=name, email=email)
        db.session.add(user)
        db.session.commit()
    else:
        user.name = name
        db.session.commit()
    return jsonify({'id': user.id, 'name': user.name, 'email': user.email})

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400
    tasks = Task.query.filter_by(user_id=user_id).order_by(Task.deadline).all()
    return jsonify([task.to_dict() for task in tasks])

@app.route('/api/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    try:
        deadline = datetime.strptime(data['deadline'], '%Y-%m-%d').date() if data.get('deadline') else None
    except:
        deadline = None
    
    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        deadline=deadline,
        priority=data.get('priority', 2),
        category=data.get('category', 'myself'),
        user_id=data['user_id']
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()
    if 'title' in data:
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'deadline' in data:
        try:
            task.deadline = datetime.strptime(data['deadline'], '%Y-%m-%d').date() if data['deadline'] else None
        except:
            pass
    if 'priority' in data:
        task.priority = data['priority']
    if 'category' in data:
        task.category = data['category']
    if 'status' in data:
        task.status = data['status']
        if data['status']:
            update_streak(task.user_id)
    db.session.commit()
    return jsonify(task.to_dict())

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({'result': 'ok'})

def update_streak(user_id):
    user = User.query.get(user_id)
    if not user:
        return
    today = date.today()
    task_today = Task.query.filter_by(user_id=user_id, status=True).filter(db.func.date(Task.created_at) == today.isoformat()).first()
    if task_today:
        yesterday = today - timedelta(days=1)
        task_yesterday = Task.query.filter_by(user_id=user_id, status=True).filter(db.func.date(Task.created_at) == yesterday.isoformat()).first()
        if task_yesterday:
            user.streak += 1
        else:
            user.streak = 1
        db.session.commit()

@app.route('/api/stats', methods=['GET'])
def get_stats():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    total_tasks = Task.query.filter_by(user_id=user_id).count()
    today = date.today()
    completed_today = Task.query.filter_by(user_id=user_id, status=True).filter(db.func.date(Task.created_at) == today.isoformat()).count()

    last_7_days = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = Task.query.filter_by(user_id=user_id, status=True).filter(db.func.date(Task.created_at) == day.isoformat()).count()
        last_7_days.append({'date': day.isoformat(), 'count': count})

    return jsonify({
        'total_tasks': total_tasks,
        'completed_today': completed_today,
        'streak': user.streak,
        'weekly': last_7_days
    })

# ==================== МЕТОДИКИ ПЛАНИРОВАНИЯ ====================

@app.route('/api/tasks/eisenhower', methods=['GET'])
def eisenhower_matrix():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    tasks = Task.query.filter_by(user_id=user_id).all()
    today = date.today()
    matrix = {
        'important_urgent': [],
        'important_not_urgent': [],
        'not_important_urgent': [],
        'not_important_not_urgent': []
    }

    for task in tasks:
        important = (task.priority <= 2)
        urgent = (task.deadline and (task.deadline - today).days <= 3)

        if important and urgent:
            matrix['important_urgent'].append(task.to_dict())
        elif important and not urgent:
            matrix['important_not_urgent'].append(task.to_dict())
        elif not important and urgent:
            matrix['not_important_urgent'].append(task.to_dict())
        else:
            matrix['not_important_not_urgent'].append(task.to_dict())

    return jsonify(matrix)

@app.route('/api/tasks/pareto', methods=['GET'])
def pareto_tasks():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    tasks = Task.query.filter_by(user_id=user_id).order_by(Task.priority, Task.deadline).all()
    count = len(tasks)
    top_20_percent = tasks[:max(1, int(count * 0.2))]

    return jsonify([t.to_dict() for t in top_20_percent])

def check_smart(task):
    criteria = {
        'specific': bool(task.title and len(task.title) > 5),
        'measurable': bool(task.description and any(k in task.description.lower() for k in ['количество', '%', 'шт', 'часов', 'раз'])),
        'achievable': True,
        'relevant': True,
        'time_bound': bool(task.deadline)
    }
    return criteria

@app.route('/api/tasks/smart', methods=['GET'])
def smart_tasks():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    tasks = Task.query.filter_by(user_id=user_id).all()
    result = []
    for task in tasks:
        item = task.to_dict()
        item['smart_criteria'] = check_smart(task)
        result.append(item)
    return jsonify(result)

@app.route('/api/tasks/rule135', methods=['GET'])
def rule_135():
    user_id = request.args.get('user_id')
    day_str = request.args.get('day')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    if day_str:
        try:
            target_date = datetime.strptime(day_str, '%Y-%m-%d').date()
        except:
            target_date = date.today()
    else:
        target_date = date.today()

    tasks = Task.query.filter_by(user_id=user_id, deadline=target_date).all()
    tasks_sorted = sorted(tasks, key=lambda t: (t.priority, t.deadline or date.max))

    big = tasks_sorted[:1] if len(tasks_sorted) >= 1 else []
    medium = tasks_sorted[1:4] if len(tasks_sorted) >= 4 else tasks_sorted[1:]
    small = tasks_sorted[4:] if len(tasks_sorted) > 4 else []

    return jsonify({
        'big': [t.to_dict() for t in big],
        'medium': [t.to_dict() for t in medium],
        'small': [t.to_dict() for t in small]
    })

# ------------------- Уведомления -------------------
@app.route('/api/notifications', methods=['GET'])
def get_notifications():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    today = date.today()
    tomorrow = today + timedelta(days=1)

    tasks = Task.query.filter(
        Task.user_id == user_id,
        Task.status == False,
        Task.deadline.in_([today, tomorrow])
    ).all()

    result = []
    for task in tasks:
        diff = (task.deadline - today).days
        urgency = 'сегодня' if diff == 0 else 'завтра'
        result.append({
            **task.to_dict(),
            'urgency': urgency
        })
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)