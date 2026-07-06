# BATS 篮球运动队训练监控管理系统

BATS（Basketball Athletic Training Supervision System）是一个基于 Vue3 + Flask + MySQL 的篮球队训练监控管理系统，覆盖用户权限、球队球员、训练计划、技术分级、体能导入、疲劳标记、训练质量、跨周期对比、比赛统计、预警和报表导出。

详细需求文档见 `docs/01_需求分析/01_系统开发需求文档.md`。

## 1. 技术栈

| 模块 | 技术 |
|---|---|
| 前端 | Vue3、Vite、Element Plus、Pinia、Vue Router、Axios、ECharts |
| 后端 | Flask、Flask-SQLAlchemy、Flask-JWT-Extended、Flask-CORS、openpyxl |
| 数据库 | 默认 SQLite 演示库，可切换 MySQL |
| Python 环境 | conda 环境 `BATS`，Python 3.12 |
| Node 环境 | Node.js v22.22.0，npm 10.9.4 |

## 2. 项目结构

```text
BATS/
├── backend/       # Flask 后端
├── frontend/      # Vue3 前端
├── database/      # MySQL 建表与测试数据 SQL
├── docs/          # 项目文档
├── .env.example   # 系统配置模板（复制为 .env 后修改）
├── environment.yml
└── README.md
```

## 3. 一键导入后端环境

项目根目录已提供 `environment.yml`，可以一键创建 `BATS` conda 环境：

```powershell
conda env create -f environment.yml
```

如果本机已经存在 `BATS` 环境，使用下面命令一键更新：

```powershell
conda env update -n BATS -f environment.yml
```

激活环境：

```powershell
conda activate BATS
```

## 4. 安装依赖

后端依赖已写入 `backend/requirements.txt` 和 `environment.yml`。如需手动安装：

```powershell
conda run -n BATS python -m pip install --no-user -r backend\requirements.txt
```

前端依赖使用 `package-lock.json` 锁定版本。PowerShell 可能会拦截 `npm.ps1`，建议使用 `npm.cmd`：

```powershell
cd frontend
npm.cmd ci --cache .npm-cache
```

如果没有 `package-lock.json`，可改用：

```powershell
npm.cmd install --cache .npm-cache
```

## 5. 验证环境配置

在项目根目录执行：

```powershell
conda run -n BATS python --version
node --version
npm.cmd --version
```

预期结果：

```text
Python 3.12.x
v22.22.0
10.x
```

验证后端依赖是否安装成功：

```powershell
conda run -n BATS python -c "import flask, flask_cors, flask_jwt_extended, flask_sqlalchemy, pymysql, openpyxl; print('backend deps ok')"
```

验证后端应用和登录接口：

```powershell
cd backend
conda run -n BATS python -c "from app import create_app; app=create_app(); c=app.test_client(); r=c.post('/api/v1/auth/login', json={'username':'admin','password':'123456'}); print(r.status_code, r.get_json()['message'])"
```

预期输出包含：

```text
200 登录成功
```

验证前端构建：

```powershell
cd frontend
npm.cmd run build
```

构建成功会生成 `frontend/dist/`。

## 6. 启动项目

首次启动前，在项目根目录复制配置模板：

```powershell
copy .env.example .env
```

按需编辑 `.env` 即可修改数据库、端口、密钥等全部配置项（详见第 7 节）。

启动后端：

```powershell
conda activate BATS
cd backend
python run.py
```

默认后端地址：

```text
http://127.0.0.1:5050
```

启动前端：

```powershell
cd frontend
npm.cmd run dev
```

默认前端地址：

```text
http://127.0.0.1:5173
```

当前 `dev` 脚本会先执行生产构建，再用 Node.js 启动本地静态服务，并自动代理 `/api` 到 `.env` 中配置的 `API_HOST:API_PORT`（默认 `127.0.0.1:5050`）。

## 7. 环境配置

项目根目录的 `.env` 文件统一管理前后端全部配置。首次使用请执行：

```powershell
copy .env.example .env
```

`.env.example` 中包含所有可用配置项及说明，常用项如下：

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `DATABASE_URL` | （空，使用 SQLite） | 数据库连接；不设置时自动创建 `backend/bats.db` 并写入演示数据 |
| `SECRET_KEY` | 开发默认值 | Flask 密钥，生产环境务必修改 |
| `JWT_SECRET_KEY` | 开发默认值 | JWT 签名密钥，生产环境务必修改 |
| `AUTO_CREATE_DB` | `true` | 启动时自动建表并写入演示数据 |
| `HOST` / `PORT` | `127.0.0.1` / `5050` | 后端监听地址与端口 |
| `FLASK_DEBUG` | `false` | 后端调试模式 |
| `FRONTEND_HOST` / `FRONTEND_PORT` | `127.0.0.1` / `5173` | 前端静态服务地址与端口 |
| `API_HOST` / `API_PORT` | `127.0.0.1` / `5050` | 前端代理的后端 API 地址 |
| `VITE_API_BASE_URL` | `/api/v1` | 前端 API 基础路径（构建时注入） |

### 使用 MySQL

1. 初始化数据库：

```powershell
cmd /c "mysql -u root -p < database\01_create_tables.sql"
cmd /c "mysql -u root -p < database\02_insert_test_data.sql"
```

2. 在 `.env` 中取消注释并修改 `DATABASE_URL`：

```env
DATABASE_URL=mysql+pymysql://root:password@127.0.0.1:3306/bats_db?charset=utf8mb4
```

3. 启动后端：

```powershell
cd backend
conda run -n BATS python run.py
```

请将 `root:password` 替换为本机 MySQL 账号和密码。

## 8. 测试账号

| 账号 | 密码 | 角色 |
|---|---|---|
| admin | 123456 | 管理员 |
| coach | 123456 | 教练 |
| player7 | 123456 | 球员 |

## 9. 核心功能

| 功能 | 状态 |
|---|---|
| 登录认证与角色菜单 | 已完成 |
| 球队与球员管理 | 已完成 |
| 训练周期、训练计划、训练记录 | 已完成 |
| 技术项目、技术等级、球员分级、技术统计 | 已完成 |
| 体能单条录入、Excel/CSV 预览导入、批次回滚 | 已完成 |
| 疲劳状态自动标记与手动调整 | 已完成 |
| 训练质量评分与跨周期对比 | 已完成 |
| 比赛信息与临场统计 | 已完成 |
| 预警中心与 CSV 报表导出 | 已完成 |
| 系统用户与操作日志 | 已完成 |

## 10. 常见问题

如果 PowerShell 提示无法加载 `npm.ps1`，使用 `npm.cmd`。

如果 pip 提示写入用户目录失败，请确认使用的是 `conda run -n BATS python -m pip ...`，并带上 `--no-user`。

如果 5050 或 5173 端口被占用，可在 `.env` 中修改 `PORT`、`FRONTEND_PORT`，并同步调整 `API_PORT`。
