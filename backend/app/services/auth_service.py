# -*- coding: utf-8 -*-
"""认证服务"""
import logging
from datetime import datetime
from flask_jwt_extended import create_access_token, create_refresh_token
from app.extensions import db
from app.models.user import User, OperationLog
from app.errors.handlers import BusinessError

logger = logging.getLogger(__name__)


class AuthService:
    """认证业务逻辑"""

    @staticmethod
    def login(username, password, ip_address=None):
        """用户登录"""
        if not username or not password:
            raise BusinessError('用户名和密码不能为空')

        user = User.query.filter_by(username=username).first()
        if not user:
            logger.warning(f'登录失败: 用户 {username} 不存在, IP: {ip_address}')
            raise BusinessError('用户名或密码错误')

        if user.status == 0:
            raise BusinessError('账号已被禁用，请联系管理员')

        if not user.check_password(password):
            logger.warning(f'登录失败: 用户 {username} 密码错误, IP: {ip_address}')
            raise BusinessError('用户名或密码错误')

        user.last_login = datetime.utcnow()
        db.session.commit()

        access_token = create_access_token(identity=str(user.id))
        refresh_token = create_refresh_token(identity=str(user.id))

        log = OperationLog(
            user_id=user.id,
            action='LOGIN',
            target='auth',
            detail=f'用户 {username} 登录成功',
            ip_address=ip_address,
        )
        db.session.add(log)
        db.session.commit()

        logger.info(f'用户 {username} 登录成功, IP: {ip_address}')
        return {
            'accessToken': access_token,
            'refreshToken': refresh_token,
            'user': user.to_dict(),
        }

    @staticmethod
    def register(username, password, email=None, nickname=None):
        """用户注册"""
        if User.query.filter_by(username=username).first():
            raise BusinessError('用户名已存在')
        if email and User.query.filter_by(email=email).first():
            raise BusinessError('邮箱已被注册')

        user = User(
            username=username,
            email=email,
            nickname=nickname or username,
            role='user',
            status=1,
        )
        user.set_password(password)

        db.session.add(user)
        db.session.commit()
        logger.info(f'新用户注册: {username}')
        return user.to_dict()

    @staticmethod
    def refresh_token(user_id):
        """刷新Token"""
        user = User.query.get(int(user_id))
        if not user or user.status == 0:
            raise BusinessError('用户不存在或已被禁用', 401)
        access_token = create_access_token(identity=str(user.id))
        return {'accessToken': access_token}

    @staticmethod
    def get_profile(user_id):
        """获取用户信息"""
        user = User.query.get(int(user_id))
        if not user:
            raise BusinessError('用户不存在', 404)
        return user.to_dict()

    @staticmethod
    def update_profile(user_id, nickname=None, email=None, avatar=None):
        """更新用户信息"""
        user = User.query.get(int(user_id))
        if not user:
            raise BusinessError('用户不存在', 404)
        if nickname:
            user.nickname = nickname
        if email:
            existing = User.query.filter(User.email == email, User.id != int(user_id)).first()
            if existing:
                raise BusinessError('邮箱已被其他用户使用')
            user.email = email
        if avatar:
            user.avatar = avatar
        db.session.commit()
        logger.info(f'用户 {user.username} 更新个人信息')
        return user.to_dict()

    @staticmethod
    def change_password(user_id, old_password, new_password):
        """修改密码"""
        user = User.query.get(int(user_id))
        if not user:
            raise BusinessError('用户不存在', 404)
        if not user.check_password(old_password):
            raise BusinessError('原密码错误')
        user.set_password(new_password)
        db.session.commit()
        logger.info(f'用户 {user.username} 修改密码成功')
        return True
