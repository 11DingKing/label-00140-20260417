# YOLOv13 智能目标检测系统

基于 Flask 框架和 YOLOv13 算法的通用目标检测系统，支持单图检测、批量检测和视频流分析。

## 1. How to Run

### 使用 Docker（推荐）

```bash
docker-compose up --build -d
```

启动完成后访问：
| 服务 | 地址 |
|------|------|
| 前端界面 | http://localhost:8081 |
| 后端 API | http://localhost:8080 |
| MySQL | localhost:3306 |

### 本地开发

**后端**
```bash
cd backend
pip install -r requirements.txt
python run.py
```

**前端**
```bash
cd frontend-user
npm install
npm run dev
```

## 2. Services

| 服务 | 技术 | 说明 |
|------|------|------|
| 前端 | Vue 3 + Vite + Element Plus | 用户界面 |
| 后端 | Flask + SQLAlchemy + Gunicorn | RESTful API |
| 检测引擎 | YOLOv13 (ultralytics) + PyTorch | 目标检测 |
| 数据库 | MySQL 8.0 | 数据存储 |
| 消息队列 | Redis + Celery | 异步任务 |
| 容器化 | Docker Compose | 部署 |
| 数据库备份 | db-backup 容器 | 每 24 小时自动执行备份，保留 30 天（定期备份机制） |

## 3. 测试账号

| 角色 | 用户名 | 密码 | 说明 |
|------|--------|------|------|
| 管理员 | admin | admin123 | 拥有所有权限，包括用户管理和模型管理 |
| 普通用户 | user | user123 | 基本检测功能权限 |

## 4. 题目内容

基于Flask框架和YOLOv13算法，使用YOLOv13的官方预训练模型，设计并实现一个功能完整的通用目标检测系统。该系统需包含用户友好的前端界面、高性能后端服务及可靠的数据库存储，具体要求如下：

1. 前端界面开发：

- 实现单个图像检测功能：支持JPG/PNG等格式图片上传，显示原始图像与检测结果对比，标注检测框、类别名称及置信度

- 实现批量图像检测功能：支持多文件同时上传（最多10张），提供进度显示；结果可批量下载为 ZIP 文件

- 实现视频流检测功能：支持摄像头实时检测与MP4视频文件上传分析，显示实时检测画面与统计信息

2. 后端服务开发：

- 模型管理模块：实现YOLOv13模型的加载、版本控制、性能监控及自动更新机制

- 检测任务管理：设计异步任务队列处理检测请求，支持任务优先级设置与状态查询（等待中/处理中/已完成/失败）

- 用户管理模块：实现注册、登录、权限控制（普通用户/管理员）及个人信息维护功能

- API接口设计：采用RESTful风格，提供完整的接口文档，支持请求限流与身份验证

3. 数据库设计与实现：

- 存储检测结果：包括原始图像路径、检测结果JSON、检测时间、使用模型版本等元数据

- 用户信息管理：安全存储用户账号、密码（加密存储）、权限等级及操作日志

- 采用MySQL数据库，设计合理的表结构与索引，确保查询性能

- 实现定期备份机制，防止数据丢失

系统技术要求：

- 后端使用Python Flask框架，采用蓝图(Blueprint)结构划分模块，使用Gunicorn作为生产服务器

- 模型推理使用PyTorch框架，支持GPU加速，CPU fallback机制

- 实现完整的错误处理与日志记录，关键操作记录审计日志

- 部署Docker容器化，提供Docker Compose配置文件，支持一键部署

性能指标：

- 单张图像检测响应时间（1080P分辨率）：GPU环境<500ms，CPU环境<3s

- 系统并发处理能力：支持至少10个同时在线用户的检测请求

- 视频流检测帧率：摄像头实时检测>15fps，视频文件分析>25fps

交付物包括：完整源代码、数据库脚本、部署文档、用户手册及系统测试报告。

## 5. 项目结构

```
label-00140/
├── backend/                    # Flask 后端
│   ├── app/
│   │   ├── __init__.py         # Flask 应用工厂
│   │   ├── config.py           # 配置管理
│   │   ├── extensions.py       # 扩展实例化
│   │   ├── api/                # API 蓝图
│   │   │   ├── auth.py         # 认证接口
│   │   │   ├── detection.py    # 检测接口
│   │   │   ├── user.py         # 用户管理接口
│   │   │   ├── model_mgmt.py   # 模型管理接口
│   │   │   └── task.py         # 任务管理接口
│   │   ├── models/             # 数据模型
│   │   ├── services/           # 业务逻辑层
│   │   ├── utils/              # 工具函数
│   │   └── errors/             # 异常处理
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── gunicorn.conf.py
│   └── run.py
├── frontend-user/              # Vue 3 前端
│   ├── src/
│   │   ├── api/                # API 请求封装
│   │   ├── views/              # 页面组件
│   │   ├── stores/             # 状态管理 (Pinia)
│   │   ├── router/             # 路由配置
│   │   ├── layouts/            # 布局组件
│   │   └── styles/             # 全局样式 + Design Tokens
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── database-mysql/             # MySQL 数据库
│   ├── init.sql                # 建表 + 种子数据
│   └── Dockerfile
├── docs/
│   ├── project_design.md       # 设计文档
│   ├── api_documentation.md    # API 文档
│   ├── user_manual.md          # 用户手册
│   └── test_report.md          # 系统测试报告
├── docker-compose.yml          # 容器编排
├── .gitignore
└── README.md
```

## 6. 功能清单

### 前端功能
- [x] 用户登录/注册（JWT认证）
- [x] 工作台仪表盘（统计概览）
- [x] 单张图片检测（拖拽上传、实时展示结果）
- [x] 批量图片检测（最多10张、进度显示、ZIP下载）
- [x] 视频文件检测（MP4上传分析、帧检测统计）
- [x] 检测任务管理（状态追踪、优先级调整）
- [x] 模型版本管理（激活切换、性能监控）
- [x] 用户管理（CRUD、角色权限、操作日志）
- [x] 个人中心（信息修改、密码修改）

### 后端功能
- [x] Flask Blueprint 模块化架构
- [x] JWT 身份认证与权限控制
- [x] YOLOv13 模型加载与推理
- [x] 模型版本管理与自动下载
- [x] 异步任务队列（Celery + Redis）
- [x] RESTful API 设计
- [x] 请求限流（Flask-Limiter）
- [x] 全局异常处理
- [x] 操作审计日志
- [x] BCrypt 密码加密

### 数据库
- [x] MySQL 8.0 + utf8mb4
- [x] 完整建表脚本与索引
- [x] 种子数据（测试账号 + 示例数据）

### 部署
- [x] Docker Compose 一键部署
- [x] Gunicorn 生产服务器
- [x] Nginx 反向代理

## 编码说明

本项目所有文件使用 UTF-8 编码，确保中文正常显示：
- 源代码：UTF-8 without BOM
- 数据库：utf8mb4
- 配置文件：UTF-8
- Docker 容器：LANG=C.UTF-8
