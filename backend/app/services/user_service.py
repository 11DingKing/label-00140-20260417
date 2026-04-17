# -*- coding: utf-8 -*-
"""用户管理服务（管理员）"""
import logging
from app.extensions import db
from app.models.user import User, OperationLog
from app.models.detection import DetectionResult
from app.models.task import DetectionTask
from app.errors.handlers import BusinessError

logger = logging.getLogger(__name__)


class UserService:
    """用户管理业务逻辑"""

    @staticmethod
    def list_users(page=1, per_page=20, keyword=None, role=None, status=None):
        """获取用户列表"""
        query = User.query
        if keyword:
            query = query.filter(
                (User.username.like(f'%{keyword}%')) |
                (User.nickname.like(f'%{keyword}%')) |
                (User.email.like(f'%{keyword}%'))
            )
        if role:
            query = query.filter_by(role=role)
        if status is not None:
            query = query.filter_by(status=status)
        query = query.order_by(User.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        logger.info(f'查询用户列表: page={page}, keyword={keyword}, role={role}, total={pagination.total}')
        return {
            'list': [u.to_dict() for u in pagination.items],
            'total': pagination.total,
            'page': page,
            'perPage': per_page,
        }

    @staticmethod
    def get_user(user_id):
        """获取用户详情"""
        user = User.query.get(user_id)
        if not user:
            raise BusinessError('用户不存在', 404)
        logger.info(f'查看用户详情: user_id={user_id}, username={user.username}')
        return user.to_dict()

    @staticmethod
    def create_user(username, password, email=None, nickname=None, role='user'):
        """创建用户"""
        if User.query.filter_by(username=username).first():
            raise BusinessError('用户名已存在')
        if email and User.query.filter_by(email=email).first():
            raise BusinessError('邮箱已被注册')

        user = User(
            username=username,
            email=email,
            nickname=nickname or username,
            role=role,
            status=1,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        logger.info(f'管理员创建用户: {username}, 角色: {role}')
        return user.to_dict()

    @staticmethod
    def update_user(user_id, nickname=None, email=None, role=None, status=None):
        """更新用户信息"""
        user = User.query.get(user_id)
        if not user:
            raise BusinessError('用户不存在', 404)

        if nickname is not None:
            user.nickname = nickname
        if email is not None:
            existing = User.query.filter(User.email == email, User.id != user_id).first()
            if existing:
                raise BusinessError('邮箱已被其他用户使用')
            user.email = email
        if role is not None:
            user.role = role
        if status is not None:
            user.status = status

        db.session.commit()
        logger.info(f'管理员更新用户 {user.username}: role={role}, status={status}')
        return user.to_dict()

    @staticmethod
    def reset_password(user_id, new_password):
        """重置用户密码"""
        user = User.query.get(user_id)
        if not user:
            raise BusinessError('用户不存在', 404)
        user.set_password(new_password)
        db.session.commit()
        logger.info(f'管理员重置用户 {user.username} 的密码')
        return True

    @staticmethod
    def delete_user(user_id):
        """删除用户"""
        user = User.query.get(user_id)
        if not user:
            raise BusinessError('用户不存在', 404)
        if user.role == 'admin':
            raise BusinessError('不允许删除管理员账号')

        processing_tasks = DetectionTask.query.filter_by(
            user_id=user_id, status='processing'
        ).count()
        if processing_tasks > 0:
            raise BusinessError(f'该用户有{processing_tasks}个正在处理的任务，请先等待完成或取消')

        DetectionResult.query.filter_by(user_id=user_id).delete()
        DetectionTask.query.filter_by(user_id=user_id).delete()
        OperationLog.query.filter_by(user_id=user_id).delete()
        db.session.delete(user)
        db.session.commit()
        logger.info(f'管理员删除用户 {user.username} 及关联数据')
        return True

    @staticmethod
    def get_operation_logs(page=1, per_page=20, user_id=None, action=None):
        """获取操作日志"""
        query = OperationLog.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        if action:
            query = query.filter_by(action=action)
        query = query.order_by(OperationLog.created_at.desc())
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        logger.info(f'查询操作日志: page={page}, user_id={user_id}, action={action}, total={pagination.total}')
        return {
            'list': [log.to_dict() for log in pagination.items],
            'total': pagination.total,
            'page': page,
            'perPage': per_page,
        }

    @staticmethod
    def get_dashboard_stats():
        """获取管理后台统计"""
        from sqlalchemy import func
        total_users = User.query.count()
        active_users = User.query.filter_by(status=1).count()
        total_detections = DetectionResult.query.count()
        total_tasks = DetectionTask.query.count()
        processing_tasks = DetectionTask.query.filter_by(status='processing').count()

        total_objects = db.session.query(
            func.sum(DetectionResult.object_count)
        ).scalar() or 0

        logger.info(f'仪表盘统计: users={total_users}, detections={total_detections}, tasks={total_tasks}')
        return {
            'totalUsers': total_users,
            'activeUsers': active_users,
            'totalDetections': total_detections,
            'totalObjects': int(total_objects),
            'totalTasks': total_tasks,
            'processingTasks': processing_tasks,
        }
