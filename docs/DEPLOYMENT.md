# 部署文档

## 1. 环境要求
- Docker Desktop 4.0+
- Docker Compose v2+
- 可用端口：3547、8547、13547

## 2. 一键部署
1. 进入项目目录：`cd label-3547`
2. 启动容器：`docker compose up --build -d`
3. 查看状态：`docker compose ps`
4. 查看日志：`docker compose logs -f backend`

## 3. 数据初始化机制
- MySQL 启动后自动创建数据库 `db_jiaowuxitong`（由 compose 环境变量指定）
- Backend 启动时执行：
  - `python manage.py migrate --noinput`
  - `python manage.py seed_data`
- 若需手动 SQL 初始化，可执行 `backend/sql/init_db.sql`

## 4. 常用运维命令
- 重建并启动：`docker compose up --build -d`
- 停止并移除容器：`docker compose down`
- 查看后端日志：`docker compose logs --tail=200 backend`
- 执行测试：`docker compose run --rm -v $(pwd)/backend:/app backend python manage.py test --keepdb`

## 5. 安全建议（生产）
- 修改 `DJANGO_SECRET_KEY`
- 限制 `DJANGO_ALLOWED_HOSTS`
- 更换 MySQL root 密码并最小化权限
- 使用 HTTPS 反向代理（Nginx/Traefik）
