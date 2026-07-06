# BATS 数据库初始化说明

## 初始化步骤

1. 创建 MySQL 服务并确认账号有建库权限。
2. 执行 `database/01_create_tables.sql` 创建 `bats_db` 与业务表。
3. 执行 `database/02_insert_test_data.sql` 写入演示数据。
4. 在 `backend/config.py` 或 `.env` 中配置：

```bash
DATABASE_URL=mysql+pymysql://root:password@127.0.0.1:3306/bats_db?charset=utf8mb4
```

## 测试账号

| 账号 | 密码 | 角色 |
|---|---|---|
| admin | 123456 | 管理员 |
| coach | 123456 | 教练 |
| player7 | 123456 | 球员 |

默认后端也支持 SQLite 演示库，未配置 `DATABASE_URL` 时启动会自动创建 `backend/bats.db` 并写入同等演示数据。

