# YOLOv13 目标检测系统 — API 接口文档

## 基本信息
- Base URL: `http://localhost:8081/api`
- 认证方式: JWT Bearer Token
- 响应格式: `{ "code": 200, "message": "操作成功", "data": {} }`
- Content-Type: `application/json; charset=utf-8`

## 统一响应格式

```json
{
  "code": 200,
  "message": "操作成功",
  "data": {}
}
```

错误码说明:
| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未登录或Token过期 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 429 | 请求过于频繁 |
| 500 | 服务器内部错误 |

---

## 1. 认证模块

### POST /api/auth/login
用户登录

**请求体:**
```json
{ "username": "admin", "password": "admin123" }
```

**响应:**
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "accessToken": "eyJ...",
    "refreshToken": "eyJ...",
    "user": { "id": 1, "username": "admin", "role": "admin", ... }
  }
}
```

### POST /api/auth/register
用户注册

**请求体:**
```json
{ "username": "newuser", "password": "pass123", "email": "new@test.com", "nickname": "新用户" }
```

### GET /api/auth/profile
获取当前用户信息 (需认证)

### PUT /api/auth/profile
更新个人信息 (需认证)

**请求体:**
```json
{ "nickname": "新昵称", "email": "new@email.com" }
```

### PUT /api/auth/change-password
修改密码 (需认证)

**请求体:**
```json
{ "oldPassword": "旧密码", "newPassword": "新密码" }
```

---

## 2. 检测模块

### POST /api/detection/single
单张图片检测 (需认证)

**请求:** `multipart/form-data`
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| image | File | 是 | 图片文件(JPG/PNG/BMP/WebP/TIFF) |
| confidence | float | 否 | 置信度阈值(0-1, 默认0.25) |
| modelName | string | 否 | 模型名称 |

**响应:**
```json
{
  "code": 200,
  "data": {
    "resultId": 1,
    "taskId": 1,
    "originalImage": "/uploads/1/abc123.jpg",
    "resultImage": "/results/1/abc123_result.jpg",
    "detections": [
      { "className": "person", "confidence": 0.95, "classId": 0, "bbox": [120, 80, 350, 520] }
    ],
    "objectCount": 1,
    "inferenceTime": 38.5,
    "imageWidth": 1920,
    "imageHeight": 1080,
    "modelVersion": "yolov13s"
  }
}
```

### POST /api/detection/batch
批量图片检测 (需认证, 最多10张)

**请求:** `multipart/form-data`
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| images | File[] | 是 | 多个图片文件 |
| confidence | float | 否 | 置信度阈值 |

### POST /api/detection/video
视频文件检测 (需认证)

**请求:** `multipart/form-data`
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| video | File | 是 | 视频文件(MP4/AVI/MOV/MKV) |
| confidence | float | 否 | 置信度阈值 |

### GET /api/detection/results
检测结果列表 (需认证)

**查询参数:** page, perPage, type(single/batch/video)

### GET /api/detection/statistics
检测统计数据 (需认证)

---

## 3. 任务管理模块

### GET /api/tasks
任务列表 (需认证)

**查询参数:** page, perPage, status(pending/processing/completed/failed), type

### GET /api/tasks/:id/status
查询任务状态 (需认证)

### PUT /api/tasks/:id/priority
更新任务优先级 (需认证)

**请求体:** `{ "priority": 8 }`

### PUT /api/tasks/:id/cancel
取消任务 (需认证)

---

## 4. 模型管理模块 (管理员)

### GET /api/models
模型列表

### PUT /api/models/:id/activate
激活模型

### POST /api/models/download
下载模型

**请求体:** `{ "modelName": "yolov13l" }`

### GET /api/models/performance
性能监控

---

## 5. 用户管理模块 (管理员)

### GET /api/users
用户列表

**查询参数:** page, perPage, keyword, role, status

### POST /api/users
创建用户

**请求体:**
```json
{ "username": "newuser", "password": "pass123", "email": "e@e.com", "nickname": "昵称", "role": "user" }
```

### PUT /api/users/:id
更新用户

### PUT /api/users/:id/reset-password
重置密码

### DELETE /api/users/:id
删除用户

### GET /api/users/logs
操作日志

### GET /api/users/dashboard
后台统计数据
