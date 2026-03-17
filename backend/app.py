from flask import Flask, request, jsonify, send_from_directory, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from models import db, User, Task, Group, GroupMember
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

@app.route('/api/groups', methods=['GET'])
def get_groups():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    user_id_int = int(user_id)
    owned = Group.query.filter_by(owner_id=user_id_int).all()
    member_of = Group.query.join(GroupMember).filter(GroupMember.user_id == user_id_int).all()
    
    groups_dict = {}
    for g in owned:
        groups_dict[g.id] = g
    for g in member_of:
        groups_dict[g.id] = g

    result = []
    for g in groups_dict.values():
        role = 'owner' if g.owner_id == user_id_int else 'member'
        result.append({
            'id': g.id,
            'name': g.name,
            'owner_id': g.owner_id,
            'owner_name': g.owner.name,
            'created_at': g.created_at.isoformat(),
            'role': role,
            'members_count': g.members.count()
        })
    return jsonify(result)

@app.route('/api/groups', methods=['POST'])
def create_group():
    data = request.get_json()
    name = data.get('name')
    owner_id = data.get('owner_id')
    member_emails = data.get('members', [])

    if not name or not owner_id:
        return jsonify({'error': 'name and owner_id required'}), 400

    owner = User.query.get(owner_id)
    if not owner:
        return jsonify({'error': 'Owner not found'}), 404

    group = Group(name=name, owner_id=owner_id)
    db.session.add(group)
    db.session.flush()

    member = GroupMember(group_id=group.id, user_id=owner_id)
    db.session.add(member)

    for email in member_emails:
        user = User.query.filter_by(email=email).first()
        if user and user.id != owner_id:
            member = GroupMember(group_id=group.id, user_id=user.id)
            db.session.add(member)

    db.session.commit()
    return jsonify({'id': group.id, 'name': group.name, 'owner_id': group.owner_id}), 201

@app.route('/api/groups/<int:group_id>/members', methods=['GET'])
def get_group_members(group_id):
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    group = Group.query.get_or_404(group_id)
    
    is_member = GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first()
    if not is_member and group.owner_id != int(user_id):
        return jsonify({'error': 'Access denied'}), 403

    members = GroupMember.query.filter_by(group_id=group_id).all()
    result = []
    for member in members:
        user = User.query.get(member.user_id)
        result.append({
            'id': user.id,
            'name': user.name,
            'email': user.email,
            'joined_at': member.joined_at.isoformat() if member.joined_at else None
        })
    return jsonify(result)

@app.route('/api/groups/<int:group_id>/members', methods=['POST'])
def add_group_member(group_id):
    data = request.get_json()
    email = data.get('email')
    user_id = data.get('user_id')

    if not email or not user_id:
        return jsonify({'error': 'email and user_id required'}), 400

    group = Group.query.get_or_404(group_id)
    if group.owner_id != user_id:
        return jsonify({'error': 'Only owner can add members'}), 403

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'error': 'User with this email not found'}), 404

    existing = GroupMember.query.filter_by(group_id=group_id, user_id=user.id).first()
    if existing:
        return jsonify({'error': 'User already in group'}), 400

    member = GroupMember(group_id=group_id, user_id=user.id)
    db.session.add(member)
    db.session.commit()
    return jsonify({'message': 'Member added'}), 200

@app.route('/api/groups/<int:group_id>/tasks', methods=['GET'])
def get_group_tasks(group_id):
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id required'}), 400

    group = Group.query.get_or_404(group_id)

    is_member = GroupMember.query.filter_by(group_id=group_id, user_id=user_id).first()
    if not is_member and group.owner_id != int(user_id):
        return jsonify({'error': 'Access denied'}), 403

    tasks = Task.query.filter_by(group_id=group_id).order_by(Task.deadline).all()
    result = []
    for task in tasks:
        t = task.to_dict()
        t['assigned_to'] = task.assigned_to
        t['assignee_name'] = task.assignee.name if task.assignee else None
        t['can_edit'] = (group.owner_id == int(user_id))
        result.append(t)
    return jsonify(result)

@app.route('/api/groups/<int:group_id>/tasks', methods=['POST'])
def create_group_task(group_id):
    data = request.get_json()
    user_id = data.get('user_id')

    group = Group.query.get_or_404(group_id)
    if group.owner_id != user_id:
        return jsonify({'error': 'Only owner can create tasks in this group'}), 403

    try:
        deadline = datetime.strptime(data['deadline'], '%Y-%m-%d').date() if data.get('deadline') else None
    except:
        deadline = None

    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        deadline=deadline,
        priority=data.get('priority', 2),
        category=data.get('category', 'Общая'),
        user_id=user_id,
        group_id=group_id,
        assigned_to=data.get('assigned_to')
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201

@app.route('/api/groups/<int:group_id>/tasks/<int:task_id>', methods=['PUT'])
def update_group_task(group_id, task_id):
    data = request.get_json()
    user_id = data.get('user_id')

    group = Group.query.get_or_404(group_id)
    task = Task.query.get_or_404(task_id)

    if task.group_id != group_id:
        return jsonify({'error': 'Task does not belong to this group'}), 400

    if group.owner_id == user_id:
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
        if 'assigned_to' in data:
            task.assigned_to = data['assigned_to']
    
    if 'status' in data:
        task.status = data['status']

    db.session.commit()
    return jsonify(task.to_dict())

@app.route('/api/groups/<int:group_id>/tasks/<int:task_id>', methods=['DELETE'])
def delete_group_task(group_id, task_id):
    user_id = request.args.get('user_id')
    group = Group.query.get_or_404(group_id)
    task = Task.query.get_or_404(task_id)

    if task.group_id != group_id:
        return jsonify({'error': 'Task does not belong to this group'}), 400
    if group.owner_id != int(user_id):
        return jsonify({'error': 'Only owner can delete tasks'}), 403

    db.session.delete(task)
    db.session.commit()
    return jsonify({'result': 'ok'})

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

@app.route('/api/users/search', methods=['GET'])
def search_users():
    query = request.args.get('q', '')
    if len(query) < 3:
        return jsonify([])
    users = User.query.filter(User.email.contains(query)).limit(10).all()
    return jsonify([{'id': u.id, 'name': u.name, 'email': u.email} for u in users])

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({'id': user.id, 'name': user.name, 'email': user.email})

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

if __name__ == '__main__':
    app.run(debug=True, port=5000)