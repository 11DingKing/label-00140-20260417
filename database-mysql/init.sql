-- -*- coding: utf-8 -*-
-- YOLOv13 目标检测系统 - 数据库初始化脚本

CREATE DATABASE IF NOT EXISTS yolov13_detect
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE yolov13_detect;

-- ============================================
-- 用户表
-- ============================================
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(64) NOT NULL UNIQUE COMMENT '用户名',
    password_hash VARCHAR(128) NOT NULL COMMENT '密码哈希(BCrypt)',
    email VARCHAR(128) UNIQUE COMMENT '邮箱',
    nickname VARCHAR(64) COMMENT '昵称',
    avatar VARCHAR(256) COMMENT '头像URL',
    role VARCHAR(20) NOT NULL DEFAULT 'user' COMMENT '角色: admin/user',
    status SMALLINT NOT NULL DEFAULT 1 COMMENT '状态: 1启用 0禁用',
    last_login DATETIME COMMENT '最后登录时间',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ============================================
-- 操作日志表
-- ============================================
CREATE TABLE IF NOT EXISTS operation_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT COMMENT '操作用户ID',
    action VARCHAR(64) NOT NULL COMMENT '操作类型',
    target VARCHAR(128) COMMENT '操作目标',
    detail TEXT COMMENT '详细信息',
    ip_address VARCHAR(50) COMMENT 'IP地址',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';

-- ============================================
-- 检测任务表
-- ============================================
CREATE TABLE IF NOT EXISTS detection_tasks (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '创建用户ID',
    task_type VARCHAR(20) NOT NULL COMMENT '任务类型: single/batch/video',
    status VARCHAR(20) NOT NULL DEFAULT 'pending' COMMENT '状态: pending/processing/completed/failed',
    priority SMALLINT DEFAULT 5 COMMENT '优先级 1-10',
    celery_task_id VARCHAR(128) COMMENT 'Celery任务ID',
    total_files INT DEFAULT 1 COMMENT '总文件数',
    processed_files INT DEFAULT 0 COMMENT '已处理文件数',
    model_version VARCHAR(64) COMMENT '使用的模型版本',
    confidence_threshold FLOAT DEFAULT 0.25 COMMENT '置信度阈值',
    error_message TEXT COMMENT '错误信息',
    result_zip_path VARCHAR(512) COMMENT '批量结果ZIP路径',
    started_at DATETIME COMMENT '开始处理时间',
    completed_at DATETIME COMMENT '完成时间',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_user_status (user_id, status),
    INDEX idx_status_priority (status, priority),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='检测任务表';

-- ============================================
-- 检测结果表
-- ============================================
CREATE TABLE IF NOT EXISTS detection_results (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '用户ID',
    task_id INT COMMENT '关联任务ID',
    original_image VARCHAR(512) NOT NULL COMMENT '原始图像路径',
    result_image VARCHAR(512) COMMENT '结果图像路径',
    detection_json JSON COMMENT '检测结果JSON',
    object_count INT DEFAULT 0 COMMENT '检测到的目标数量',
    model_version VARCHAR(64) COMMENT '使用的模型版本',
    confidence_threshold FLOAT DEFAULT 0.25 COMMENT '置信度阈值',
    inference_time FLOAT COMMENT '推理耗时(ms)',
    image_width INT COMMENT '图像宽度',
    image_height INT COMMENT '图像高度',
    detection_type VARCHAR(20) DEFAULT 'single' COMMENT '检测类型: single/batch/video',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '检测时间',
    INDEX idx_user_created (user_id, created_at),
    INDEX idx_type_created (detection_type, created_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES detection_tasks(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='检测结果表';

-- ============================================
-- 模型版本表
-- ============================================
CREATE TABLE IF NOT EXISTS model_versions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(64) NOT NULL COMMENT '模型名称',
    version VARCHAR(32) NOT NULL COMMENT '版本号',
    file_path VARCHAR(512) NOT NULL COMMENT '模型文件路径',
    file_size BIGINT COMMENT '文件大小(bytes)',
    description TEXT COMMENT '模型描述',
    accuracy FLOAT COMMENT 'mAP精度',
    is_active BOOLEAN DEFAULT FALSE COMMENT '是否为当前使用的模型',
    download_url VARCHAR(512) COMMENT '下载链接',
    detection_count INT DEFAULT 0 COMMENT '累计检测次数',
    avg_inference_time FLOAT COMMENT '平均推理耗时(ms)',
    status VARCHAR(20) DEFAULT 'ready' COMMENT '状态: downloading/ready/error',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY uq_name_version (name, version)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='模型版本表';

-- ============================================
-- 初始数据 - 测试账号
-- ============================================
-- admin 密码: admin123 (BCrypt 加密)
INSERT INTO users (username, password_hash, email, nickname, role, status, created_at) VALUES
('admin', '$2b$12$2S8pc8yFjTtIcFIYY2b/5.2J.iAdPGAwp7HoZr7taBGDbwydjoTz.', 'admin@yolov13.com', '系统管理员', 'admin', 1, NOW()),
('user', '$2b$12$pAuYozfEPE4kzruuPGHPCePsnrrc11F0v/sFskPAHt42ZlxjWXFUu', 'user@yolov13.com', '测试用户', 'user', 1, NOW());

-- ============================================
-- 初始数据 - 模型版本
-- ============================================
-- yolov13s 在镜像构建阶段已内置（Dockerfile curl 下载），初始状态为 ready
-- 其余模型需在运行时通过「模型管理」页面手动下载，初始状态为 pending
INSERT INTO model_versions (name, version, file_path, description, accuracy, is_active, download_url, status, detection_count, avg_inference_time) VALUES
('yolov13n', '1.0', '/app/models/yolov13n.pt', 'YOLOv13 Nano - 超轻量级，适合边缘设备', 41.6, FALSE, 'https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13n.pt', 'pending', 0, NULL),
('yolov13s', '1.0', '/app/models/yolov13s.pt', 'YOLOv13 Small - 速度与精度平衡的默认选择', 48.0, TRUE, 'https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13s.pt', 'ready', 0, NULL),
('yolov13l', '1.0', '/app/models/yolov13l.pt', 'YOLOv13 Large - 高精度，适合服务器部署', 53.4, FALSE, 'https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13l.pt', 'pending', 0, NULL),
('yolov13x', '1.0', '/app/models/yolov13x.pt', 'YOLOv13 X-Large - 最高精度，需GPU支持', 54.8, FALSE, 'https://github.com/iMoonLab/yolov13/releases/download/yolov13/yolov13x.pt', 'pending', 0, NULL);

-- ============================================
-- 初始数据 - 示例检测任务
-- ============================================
INSERT INTO detection_tasks (user_id, task_type, status, priority, total_files, processed_files, model_version, confidence_threshold, started_at, completed_at) VALUES
(1, 'single', 'completed', 5, 1, 1, 'yolov13s', 0.25, NOW() - INTERVAL 2 HOUR, NOW() - INTERVAL 2 HOUR),
(1, 'batch', 'completed', 7, 5, 5, 'yolov13s', 0.30, NOW() - INTERVAL 1 HOUR, NOW() - INTERVAL 1 HOUR),
(2, 'single', 'completed', 5, 1, 1, 'yolov13s', 0.25, NOW() - INTERVAL 3 HOUR, NOW() - INTERVAL 3 HOUR),
(2, 'video', 'completed', 8, 150, 150, 'yolov13s', 0.25, NOW() - INTERVAL 30 MINUTE, NOW() - INTERVAL 25 MINUTE),
(1, 'single', 'completed', 5, 1, 1, 'yolov13l', 0.20, NOW() - INTERVAL 45 MINUTE, NOW() - INTERVAL 45 MINUTE),
(2, 'batch', 'completed', 6, 3, 3, 'yolov13n', 0.35, NOW() - INTERVAL 15 MINUTE, NOW() - INTERVAL 10 MINUTE),
(1, 'single', 'pending', 5, 1, 0, 'yolov13s', 0.25, NULL, NULL);

-- ============================================
-- 初始数据 - 示例检测结果
-- ============================================
INSERT INTO detection_results (user_id, task_id, original_image, result_image, detection_json, object_count, model_version, confidence_threshold, inference_time, image_width, image_height, detection_type) VALUES
(1, 1, '/uploads/1/sample_001.jpg', '/results/1/sample_001_result.jpg', '[{"className":"person","confidence":0.92,"classId":0,"bbox":[120,80,350,520]},{"className":"car","confidence":0.87,"classId":2,"bbox":[400,200,680,420]}]', 2, 'yolov13s', 0.25, 38.5, 1920, 1080, 'single'),
(1, 2, '/uploads/1/batch_001.jpg', '/results/1/batch_001_result.jpg', '[{"className":"dog","confidence":0.95,"classId":16,"bbox":[50,100,300,400]},{"className":"person","confidence":0.88,"classId":0,"bbox":[350,50,600,500]},{"className":"bicycle","confidence":0.76,"classId":1,"bbox":[620,180,900,450]}]', 3, 'yolov13s', 0.30, 42.1, 1280, 720, 'batch'),
(1, 2, '/uploads/1/batch_002.jpg', '/results/1/batch_002_result.jpg', '[{"className":"cat","confidence":0.94,"classId":15,"bbox":[200,150,500,480]}]', 1, 'yolov13s', 0.30, 35.8, 1280, 720, 'batch'),
(1, 2, '/uploads/1/batch_003.jpg', '/results/1/batch_003_result.jpg', '[{"className":"truck","confidence":0.89,"classId":7,"bbox":[100,200,600,500]},{"className":"traffic light","confidence":0.82,"classId":9,"bbox":[650,50,720,150]}]', 2, 'yolov13s', 0.30, 40.3, 1920, 1080, 'batch'),
(2, 3, '/uploads/2/test_001.jpg', '/results/2/test_001_result.jpg', '[{"className":"person","confidence":0.96,"classId":0,"bbox":[80,60,400,580]},{"className":"backpack","confidence":0.73,"classId":24,"bbox":[200,100,350,300]},{"className":"umbrella","confidence":0.68,"classId":25,"bbox":[50,20,450,200]}]', 3, 'yolov13s', 0.25, 41.7, 1920, 1080, 'single'),
(1, 5, '/uploads/1/highres_001.jpg', '/results/1/highres_001_result.jpg', '[{"className":"bus","confidence":0.93,"classId":5,"bbox":[200,100,800,600]},{"className":"person","confidence":0.91,"classId":0,"bbox":[850,150,1000,550]},{"className":"person","confidence":0.85,"classId":0,"bbox":[100,200,250,520]},{"className":"stop sign","confidence":0.79,"classId":11,"bbox":[950,80,1050,200]}]', 4, 'yolov13l', 0.20, 115.2, 3840, 2160, 'single'),
(2, 6, '/uploads/2/batch_a1.jpg', '/results/2/batch_a1_result.jpg', '[{"className":"bird","confidence":0.88,"classId":14,"bbox":[300,50,500,200]}]', 1, 'yolov13n', 0.35, 22.4, 1280, 720, 'batch');

-- ============================================
-- 初始数据 - 操作日志
-- ============================================
INSERT INTO operation_logs (user_id, action, target, detail, ip_address) VALUES
(1, 'LOGIN', 'auth', '用户 admin 登录成功', '127.0.0.1'),
(2, 'LOGIN', 'auth', '用户 user 登录成功', '127.0.0.1'),
(1, 'DETECT_SINGLE', 'detection', 'POST /api/detection/single', '127.0.0.1'),
(1, 'DETECT_BATCH', 'detection', 'POST /api/detection/batch', '127.0.0.1'),
(2, 'DETECT_SINGLE', 'detection', 'POST /api/detection/single', '127.0.0.1'),
(2, 'DETECT_VIDEO', 'detection', 'POST /api/detection/video', '127.0.0.1'),
(1, 'ACTIVATE_MODEL', 'model', 'PUT /api/models/2/activate', '127.0.0.1');
