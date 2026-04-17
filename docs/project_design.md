# 项目设计文档 - YOLOv13 智能目标检测系统

## 1. 系统架构

```mermaid
flowchart TD
    subgraph Frontend["前端 (Vue 3 + Element Plus)"]
        Login[登录/注册]
        Dashboard[工作台]
        SingleDetect[单图检测]
        BatchDetect[批量检测]
        VideoDetect[视频检测]
        TaskMgmt[任务管理]
        ModelMgmt[模型管理]
        UserMgmt[用户管理]
    end

    subgraph Backend["后端 (Flask + Gunicorn)"]
        AuthAPI[认证模块]
        DetectAPI[检测模块]
        TaskAPI[任务模块]
        ModelAPI[模型管理模块]
        UserAPI[用户管理模块]
    end

    subgraph Services["服务层"]
        AuthSvc[AuthService]
        DetectSvc[DetectionService]
        ModelSvc[ModelService]
        TaskSvc[TaskService]
        UserSvc[UserService]
    end

    subgraph Infra["基础设施"]
        MySQL[(MySQL 8.0)]
        Redis[(Redis 7)]
        Celery[Celery Worker]
        YOLO[YOLOv13 模型]
    end

    Frontend --> Backend
    Backend --> Services
    Services --> MySQL
    Services --> Redis
    DetectSvc --> YOLO
    Celery --> DetectSvc
```

## 2. 数据模型

```mermaid
erDiagram
    users {
        int id PK
        varchar username UK
        varchar password_hash
        varchar email UK
        varchar nickname
        varchar role
        smallint status
        datetime last_login
        datetime created_at
    }

    detection_tasks {
        int id PK
        int user_id FK
        varchar task_type
        varchar status
        smallint priority
        int total_files
        int processed_files
        varchar model_version
        float confidence_threshold
        varchar result_zip_path
        datetime started_at
        datetime completed_at
    }

    detection_results {
        int id PK
        int user_id FK
        int task_id FK
        varchar original_image
        varchar result_image
        json detection_json
        int object_count
        varchar model_version
        float inference_time
        varchar detection_type
    }

    model_versions {
        int id PK
        varchar name
        varchar version
        varchar file_path
        float accuracy
        boolean is_active
        int detection_count
        float avg_inference_time
    }

    operation_logs {
        int id PK
        int user_id FK
        varchar action
        varchar target
        text detail
        varchar ip_address
    }

    users ||--o{ detection_tasks : "创建"
    users ||--o{ detection_results : "拥有"
    users ||--o{ operation_logs : "产生"
    detection_tasks ||--o{ detection_results : "包含"
```

## 3. 接口清单

### 认证模块 (/api/auth)
- `POST /api/auth/login` — 用户登录
- `POST /api/auth/register` — 用户注册
- `POST /api/auth/refresh` — 刷新Token
- `GET /api/auth/profile` — 获取个人信息
- `PUT /api/auth/profile` — 更新个人信息
- `PUT /api/auth/change-password` — 修改密码

### 检测模块 (/api/detection)
- `POST /api/detection/single` — 单张图片检测
- `POST /api/detection/batch` — 批量图片检测
- `POST /api/detection/video` — 视频文件检测
- `GET /api/detection/results` — 检测结果列表
- `GET /api/detection/results/:id` — 检测结果详情
- `DELETE /api/detection/results/:id` — 删除检测结果
- `GET /api/detection/statistics` — 检测统计数据
- `GET /api/detection/download/:filepath` — 下载结果文件

### 任务管理 (/api/tasks)
- `GET /api/tasks` — 任务列表
- `GET /api/tasks/:id` — 任务详情
- `GET /api/tasks/:id/status` — 查询任务状态
- `PUT /api/tasks/:id/priority` — 更新优先级
- `PUT /api/tasks/:id/cancel` — 取消任务
- `DELETE /api/tasks/:id` — 删除任务
- `GET /api/tasks/statistics` — 任务统计

### 模型管理 (/api/models) — 管理员
- `GET /api/models` — 模型列表
- `GET /api/models/active` — 当前激活模型
- `GET /api/models/:id` — 模型详情
- `PUT /api/models/:id/activate` — 激活模型
- `POST /api/models/download` — 下载模型
- `DELETE /api/models/:id` — 删除模型
- `GET /api/models/performance` — 性能监控

### 用户管理 (/api/users) — 管理员
- `GET /api/users` — 用户列表
- `GET /api/users/:id` — 用户详情
- `POST /api/users` — 创建用户
- `PUT /api/users/:id` — 更新用户
- `PUT /api/users/:id/reset-password` — 重置密码
- `DELETE /api/users/:id` — 删除用户
- `GET /api/users/logs` — 操作日志
- `GET /api/users/dashboard` — 后台统计

## 4. 页面清单

| 页面 | 路由 | 功能 |
|------|------|------|
| 登录/注册 | /login | 用户认证 |
| 工作台 | / | 统计概览、快速操作入口 |
| 单图检测 | /detect/single | 上传单张图片、实时检测、结果展示 |
| 批量检测 | /detect/batch | 多图上传、进度显示、ZIP下载 |
| 视频检测 | /detect/video | 视频上传、帧分析、统计展示 |
| 任务管理 | /tasks | 任务列表、筛选、状态追踪 |
| 模型管理 | /models | 模型版本、激活切换、性能监控 |
| 用户管理 | /users | 用户CRUD、角色权限、操作日志 |
| 个人中心 | /profile | 个人信息修改、密码修改 |

## 5. 示例数据规划

- 用户数据：2 个测试账号（管理员 + 普通用户）
- 模型版本：4 个 YOLOv13 模型变体（N/S/L/X）
- 检测任务：7 条示例任务（单图/批量/视频，各状态）
- 检测结果：7 条示例检测结果（含完整 detection_json）
- 操作日志：7 条操作日志记录
- 数据通过 init.sql 在数据库初始化时自动加载

## 6. 前端设计规范

### 6.1 设计方向
- 美学风格：赛博科技 × 毛玻璃层叠 — 暗色登录页 + 明亮工作区
- 设计关键词：智能、精准、高效、科技感、专业
- 情绪参考：AI 产品的冷静理性 + 检测结果的直观视觉冲击

### 6.2 色彩体系
- 主色 (Primary)：#6366f1 (Indigo) — 品牌标识、关键按钮
- 辅色 (Secondary)：#06b6d4 (Cyan) — 数据可视化、辅助信息
- 强调色 (Accent)：#f59e0b (Amber) — 视频功能、警告
- 中性色：50(#fafafa) ~ 950(#09090b) 的 Zinc 色阶
- 语义色：Success #10b981 / Warning #f59e0b / Error #ef4444 / Info #3b82f6
- 60-30-10 法则：60% 中性底色 / 30% 主色 / 10% 强调色

### 6.3 字体体系
- 标题字体：Space Grotesk — Google Fonts (几何无衬线，科技感)
- 正文字体：Noto Sans SC — Google Fonts (中文阅读)
- 代码字体：JetBrains Mono
- 字号阶梯：xs(12) / sm(14) / base(16) / lg(18) / xl(20) / 2xl(24) / 3xl(30)
- 行高：正文 1.6 / 标题 1.25
- 字重：Regular(400) / Medium(500) / SemiBold(600) / Bold(700)

### 6.4 间距与布局
- 4px 基准间距：4/8/12/16/20/24/32/40/48/64
- 布局：侧边栏(240px) + 内容区(flex:1, max:1400px)
- 响应式断点：sm(640) / md(768) / lg(1024) / xl(1280)

### 6.5 组件规范
- 圆角：sm(4) / md(8) / lg(12) / xl(16) / 2xl(24) / full
- 阴影：4 层级（sm/md/lg/xl + glow）
- 卡片：白底 + 1px 边框(neutral-200) + sm 阴影 + hover:md 阴影
- 按钮：md 圆角 + hover 上移 1px + 过渡 150ms

### 6.6 动效规范
- 过渡时长：快(150ms) / 中(250ms) / 慢(400ms)
- 缓动函数：ease-out(0.16,1,0.3,1) / ease-in-out / spring(0.34,1.56,0.64,1)
- 页面级：路由 fade + translateY 过渡
- 区块级：slide-up 入场 + stagger 交错(60ms间隔)
- 元素级：按钮 hover 上移、卡片 hover 阴影增强

### 6.7 平台适配说明
- 目标平台：Web 浏览器端
- 鼠标 hover + 键盘交互
- 自适应宽度布局

### 6.8 图片与媒体资源清单
- 登录页背景：CSS 生成的网格 + 发光效果（无需外部图片）
- 图标：Element Plus Icons Vue 图标库（SVG Icon 组件）
- 空状态：Element Plus Empty 组件
