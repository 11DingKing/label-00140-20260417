# -*- coding: utf-8 -*-
"""输入校验工具"""
import re
from flask import current_app


def validate_username(username):
    """校验用户名"""
    if not username or len(username) < 3 or len(username) > 32:
        return False, '用户名长度须在3-32个字符之间'
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, '用户名仅允许字母、数字和下划线'
    return True, ''


def validate_password(password):
    """校验密码强度"""
    if not password or len(password) < 6 or len(password) > 64:
        return False, '密码长度须在6-64个字符之间'
    return True, ''


def validate_email(email):
    """校验邮箱格式"""
    if not email:
        return True, ''
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        return False, '邮箱格式不正确'
    return True, ''


def allowed_image_file(filename):
    """检查是否为允许的图片格式"""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config.get('ALLOWED_IMAGE_EXTENSIONS', set())


def allowed_video_file(filename):
    """检查是否为允许的视频格式"""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config.get('ALLOWED_VIDEO_EXTENSIONS', set())


def validate_confidence(confidence):
    """校验置信度阈值"""
    try:
        conf = float(confidence)
        if 0 < conf <= 1:
            return True, conf
        return False, '置信度须在0-1之间'
    except (ValueError, TypeError):
        return False, '置信度格式不正确'


def validate_priority(priority):
    """校验优先级"""
    try:
        p = int(priority)
        if 1 <= p <= 10:
            return True, p
        return False, '优先级须在1-10之间'
    except (ValueError, TypeError):
        return False, '优先级格式不正确'
