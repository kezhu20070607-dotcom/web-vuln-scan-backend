# Web 漏洞检测与风险评估平台 - 后端系统

本项目是一款面向个人站长和中小企业的轻量级 Web 漏洞扫描平台。后端采用分布式异步架构，实现了任务调度、数据持久化及跨系统协同处理。

## 🚀 技术架构 (2026 Edition)

- **核心框架**: Python Flask (RESTful API 设计)
- **分布式任务队列**: Celery + Redis (WSL2 Kali Linux 驱动)
- **数据存储**: SQLite / SQLAlchemy ORM
- **跨平台协同**: Windows 业务指挥中心 + Kali Linux 分布式扫描引擎

## 📂 项目结构

- `app.py`: Windows 端业务 API，负责接收请求与数据库管理。
- `celery_app.py`: 核心扫描任务定义，运行于 Kali Linux 分布式节点。
- `detector.py`: 漏洞检测算法逻辑模块（由检测组提供）。
- `instance/app.db`: 本地持久化数据库。

## 🛠️ 部署与启动流程 (必须按顺序)

### 1. 环境准备
- Windows 端：`pip install flask flask_sqlalchemy flask_cors celery redis`
- Kali (WSL2) 端：`sudo apt install redis-server`, `pip install celery redis --break-system-packages`

### 2. 启动步骤
1. **启动 Redis (Kali)**:  
   `sudo service redis-server start`
2. **启动分布式引擎 (Kali)**:  
   进入项目目录执行：`celery -A celery_app worker --loglevel=info`
3. **启动业务中心 (Windows)**:  
   VSCode 终端执行：`python app.py`

## 📡 API 接口说明

| 接口名 | 方法 | 路径 | 功能说明 |
| :--- | :--- | :--- | :--- |
| 提交扫描 | POST | `/scan` | 提交 URL 开启异步扫描任务 |
| 任务详情 | GET | `/task/{id}` | 获取特定任务的状态及扫描报告 |
| 历史记录 | GET | `/history` | 分页查询所有历史扫描任务 |

## 🌟 亮点功能
- **分布式计算**: 完美解决扫描任务占用主程序资源的问题，支持横向扩展扫描节点。
- **状态实时同步**: 采用 Redis Backend 机制，前端可实时感知后台扫描进度。
- **健壮性**: 内置错误捕获机制，自动处理引擎崩溃等极端情况。