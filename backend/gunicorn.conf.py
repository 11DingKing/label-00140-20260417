# -*- coding: utf-8 -*-
"""Gunicorn 配置"""
import os
import multiprocessing

bind = f"0.0.0.0:{os.getenv('FLASK_PORT', '8080')}"
workers = min(multiprocessing.cpu_count() * 2 + 1, 4)
worker_class = 'gthread'
threads = 4
timeout = 300
keepalive = 5
max_requests = 1000
max_requests_jitter = 50
accesslog = '-'
errorlog = '-'
loglevel = os.getenv('LOG_LEVEL', 'info').lower()
preload_app = True
