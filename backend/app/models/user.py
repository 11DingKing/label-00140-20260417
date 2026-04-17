# -*- coding: utf-8 -*-
"""用户模型"""
from datetime import datetime
import bcrypt
from app.extensions import db


class User(db.Model):
    """用户表"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True, comment='用户名')
    password_hash = db.Column(db.String(128), nullable=False, comment='密码哈希')
    email = db.Column(db.String(128), unique=True, nullable=True, comment='邮箱')
    nickname = db.Column(db.String(64), nullable=True, comment='昵称')
    avatar = db.Column(db.String(256), nullable=True, comment='头像URL')
    role = db.Column(db.String(20), nullable=False, default='user', comment='角色: admin/user')
    status = db.Column(db.SmallInteger, nullable=False, default=1, comment='状态: 1启用 0禁用')
    last_login = db.Column(db.DateTime, nullable=True, comment='最后登录时间')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow,
                           onupdate=datetime.utcnow, comment='更新时间')

    detection_results = db.relationship('DetectionResult', backref='user', lazy='dynamic')
    detection_tasks = db.relationship('DetectionTask', backref='user', lazy='dynamic')
    operation_logs = db.relationship('OperationLog', backref='user', lazy='dynamic')

    def set_password(self, password):
        """设置密码（BCrypt加密）"""
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'), bcrypt.gensalt()
        ).decode('utf-8')

    def check_password(self, password):
        """校验密码"""
        return bcrypt.checkpw(
            password.encode('utf-8'),
            self.password_hash.encode('utf-8')
        )

    @property
    def is_admin(self):
        return self.role == 'admin'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nickname': self.nickname,
            'avatar': self.avatar,
            'role': self.role,
            'status': self.status,
            'lastLogin': self.last_login.isoformat() if self.last_login else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
        }


class OperationLog(db.Model):
    """操作日志表"""
    __tablename__ = 'operation_logs'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True, comment='操作用户ID')
    action = db.Column(db.String(64), nullable=False, comment='操作类型')
    target = db.Column(db.String(128), nullable=True, comment='操作目标')
    detail = db.Column(db.Text, nullable=True, comment='详细信息')
    ip_address = db.Column(db.String(50), nullable=True, comment='IP地址')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='操作时间')

    def to_dict(self):
        return {
            'id': self.id,
            'userId': self.user_id,
            'action': self.action,
            'target': self.target,
            'detail': self.detail,
            'ipAddress': self.ip_address,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
        }
