from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_active = db.Column(db.DateTime, default=datetime.utcnow)
    streak = db.Column(db.Integer, default=0)

    owned_groups = db.relationship('Group', back_populates='owner', foreign_keys='Group.owner_id')
    group_memberships = db.relationship('GroupMember', back_populates='user', foreign_keys='GroupMember.user_id')

class Group(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    owner = db.relationship('User', back_populates='owned_groups', foreign_keys=[owner_id])
    members = db.relationship('GroupMember', back_populates='group', lazy='dynamic')
    tasks = db.relationship('Task', back_populates='group', foreign_keys='Task.group_id')


class GroupMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('group.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

    group = db.relationship('Group', back_populates='members')
    user = db.relationship('User', back_populates='group_memberships')


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    deadline = db.Column(db.Date, nullable=True)
    priority = db.Column(db.Integer, default=2)
    category = db.Column(db.String(50), default='myself')
    status = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)   # создатель задачи (владелец)
    group_id = db.Column(db.Integer, db.ForeignKey('group.id'), nullable=True)  # группа, если задача общая
    assigned_to = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True) # кому назначена (если в группе)

    creator = db.relationship('User', foreign_keys=[user_id], backref='created_tasks')
    group = db.relationship('Group', back_populates='tasks')
    assignee = db.relationship('User', foreign_keys=[assigned_to], backref='assigned_tasks')

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'deadline': self.deadline.isoformat() if self.deadline else None,
            'priority': self.priority,
            'category': self.category,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'user_id': self.user_id,
            'group_id': self.group_id,
            'assigned_to': self.assigned_to
        }