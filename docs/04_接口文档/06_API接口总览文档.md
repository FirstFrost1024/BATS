# API 接口总览文档

## 1. 接口规范

系统统一接口前缀为 `/api/v1`，认证接口前缀为 `/api/v1/auth`。除登录外，业务接口需要在请求头中携带 JWT：

```http
Authorization: Bearer <token>
```

## 2. 返回格式

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

## 3. 模块接口

| 模块 | 主要接口 |
|---|---|
| 认证 | `/auth/login`、`/auth/me`、`/auth/change-password`、`/auth/menus` |
| 球队球员 | `/teams`、`/players` |
| 训练管理 | `/training-cycles`、`/training-plans`、`/training-records` |
| 技术分级 | `/technical-items`、`/technical-levels`、`/player-technical-levels`、`/technical-stats` |
| 体能负荷 | `/physical-records`、`/physical/template`、`/physical/import/preview`、`/physical/import/commit` |
| 疲劳状态 | `/fatigue-statuses`、`/fatigue/auto-generate` |
| 比赛统计 | `/matches`、`/match-stats` |
| 分析报表 | `/analytics/dashboard`、`/analytics/quality`、`/analytics/comparison`、`/alerts`、`/reports/*.csv` |
| 系统管理 | `/users`、`/operation-logs` |

## 4. 状态码

| 状态码 | 说明 |
|---|---|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 参数错误 |
| 401 | 未登录或 Token 无效 |
| 403 | 权限不足 |
| 404 | 数据不存在 |
| 500 | 服务器内部错误 |

