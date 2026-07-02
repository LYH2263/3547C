# API 概览

## 认证
- `POST /api/users/auth/login/` 登录（支持 remember_me）
- `POST /api/users/auth/logout/` 退出
- `GET /api/users/auth/me/` 当前用户
- `PATCH /api/users/auth/me/` 更新个人资料
- `POST /api/users/auth/change-password/` 修改密码

## 基础数据
- `GET/POST /api/departments/`
- `GET/POST /api/majors/`
- `GET/POST /api/classes/`
- `GET/POST /api/courses/`
- `GET/POST /api/schedules/`
- `GET/POST /api/teacher-courses/`

## 教学业务
- `GET/POST /api/enrollments/`
- `POST /api/enrollments/{id}/withdraw/`
- `GET /api/enrollments/mine_timetable/`
- `GET/POST /api/grades/`
- `POST /api/grades/{id}/audit/`
- `GET /api/grades/{id}/change_logs/`
- `GET /api/grades/analysis/`
- `GET/POST /api/attendance/`
- `GET/POST /api/materials/`

## 系统
- `GET /api/system/dashboard/overview/`
- `GET/POST /api/system/permissions/`
- `GET /api/system/operation-logs/`
- `GET /api/system/backup/`
- `POST /api/system/restore/`

## 导出接口
- `GET /api/departments/export_csv/`
- `GET /api/majors/export_csv/`
- `GET /api/classes/export_csv/`
- `GET /api/courses/export_csv/`
- `GET /api/schedules/export_csv/`
- `GET /api/enrollments/export_csv/`
- `GET /api/grades/export_csv/`
- `GET /api/attendance/export_csv/`
- `GET /api/users/accounts/export_csv/`
