# 高校教务管理系统（label-3547）

# 因为邮件功能可选，所以未实现

## 🛠 技术栈
- Frontend: Vue 3 + Vite + Element Plus + Pinia + Axios + Yup
- Backend: Django 4.2 + Django REST Framework + Simple JWT
- Database: MySQL 8.0

## 🚀 启动指南 (How to Run)
1. 确保 Docker Desktop 已启动。
2. 在根目录执行：`docker compose up --build`
3. 等待容器启动完成（首次约 2-5 分钟）。

## 🔗 服务地址 (Services)
- Frontend: http://localhost:3547
- Backend API: http://localhost:8547/api/
- Django Admin: http://localhost:8547/admin/
- Database: localhost:13547 (user: root / pass: 123456 / db: db_jiaowuxitong)

## 🧪 测试账号
- Super Admin: admin / Admin@123456
- Academic Admin: jiaowu / Jiaowu@123456
- Teacher: teacher01 / Teacher@123456
- Student: student01 / Student@123456
- Counselor: counselor01 / Counselor@123456

## 📦 交付内容
- 完整源码：`frontend/`、`backend/`、`docker-compose.yml`
- SQL 初始化脚本：`backend/sql/init_db.sql`
- 部署文档：`docs/DEPLOYMENT.md`
- 测试用例文档：`docs/TEST_CASES.md`
- 数据库设计文档：`docs/DATABASE_DESIGN.md`
- API 清单：`docs/API.md`

## 🐳 Docker 镜像源配置 (Docker Registry Configuration)
- MySQL 使用官方镜像 `mysql:8.0`
- Backend 使用 `python:3.11-slim`
- Frontend 构建镜像使用 `node:20-alpine`
- Frontend 运行镜像使用 `nginx:alpine`
- 前端容器已设置 npm 镜像源：`https://registry.npmmirror.com`
