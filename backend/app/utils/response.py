# -*- coding: utf-8 -*-
"""统一响应格式"""
from flask import jsonify


def success(data=None, message='操作成功', code=200):
    """成功响应"""
    resp = {
        'code': code,
        'message': message,
        'data': data,
    }
    return jsonify(resp), 200


def error(message='操作失败', code=400, data=None):
    """错误响应"""
    resp = {
        'code': code,
        'message': message,
        'data': data,
    }
    return jsonify(resp), 200


def paginate(items, total, page, per_page, message='查询成功'):
    """分页响应"""
    resp = {
        'code': 200,
        'message': message,
        'data': {
            'list': items,
            'total': total,
            'page': page,
            'perPage': per_page,
            'totalPages': (total + per_page - 1) // per_page,
        }
    }
    return jsonify(resp), 200
