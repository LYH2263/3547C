# 数据库设计文档

## 1. ER 图
```mermaid
erDiagram
    USERS_USER ||--o{ DEPARTMENTS_DEPARTMENT : "leader"
    DEPARTMENTS_DEPARTMENT ||--o{ DEPARTMENTS_MAJOR : "contains"
    DEPARTMENTS_MAJOR ||--o{ DEPARTMENTS_CLASSGROUP : "contains"
    USERS_USER ||--o{ DEPARTMENTS_CLASSGROUP : "counselor"
    DEPARTMENTS_DEPARTMENT ||--o{ COURSES_COURSE : "offers"
    USERS_USER ||--o{ COURSES_TEACHINGSCHEDULE : "teaches"
    DEPARTMENTS_CLASSGROUP ||--o{ COURSES_TEACHINGSCHEDULE : "has"
    COURSES_COURSE ||--o{ COURSES_TEACHINGSCHEDULE : "scheduled"
    USERS_USER ||--o{ SCORES_ENROLLMENT : "selects"
    COURSES_COURSE ||--o{ SCORES_ENROLLMENT : "selected"
    SCORES_ENROLLMENT ||--|| SCORES_GRADE : "has"
    USERS_USER ||--o{ SCORES_GRADE : "graded/owned"
    COURSES_COURSE ||--o{ SCORES_GRADE : "scored"
```

## 2. 核心表说明

### 2.1 users_user（用户扩展表）
- 角色：`super_admin`、`academic_admin`、`teacher`、`student`、`counselor`
- 扩展字段：`employee_or_student_id`、`department_id`、`major_id`、`class_group_id`、`phone`、`gender`、`birth_date`
- 索引：角色索引、学工号索引、院系/专业/班级外键索引

### 2.2 departments_department（院系表）
- 字段：`id`、`name`、`introduction`、`created_at`、`leader_id`
- 约束：`name` 唯一

### 2.3 departments_major（专业表）
- 字段：`id`、`name`、`department_id`、`code`、`schooling_years`
- 约束：`code` 唯一，`(department_id, name)` 唯一

### 2.4 courses_course（课程表）
- 字段：`id`、`name`、`code`、`department_id`、`credits`、`periods`、`course_type`、`semester`、`status`
- 约束：`code` 唯一

### 2.5 departments_classgroup（班级表）
- 字段：`id`、`name`、`major_id`、`counselor_id`、`enrollment_year`
- 约束：`(major_id, name, enrollment_year)` 唯一

### 2.6 scores_enrollment（选课表）
- 字段：`id`、`student_id`、`course_id`、`semester`、`status`、`selected_at`
- 状态：`selected`、`dropped`、`pending`
- 约束：`(student_id, course_id, semester)` 唯一

### 2.7 courses_teachingschedule（排课表）
- 字段：`id`、`course_id`、`teacher_id`、`class_group_id`、`semester`、`weekday`、`section`、`classroom`、`week_range`
- 冲突约束：
  - 教师同时间唯一：`(teacher, semester, weekday, section, week_range)`
  - 教室同时间唯一：`(classroom, semester, weekday, section, week_range)`

### 2.8 scores_grade（成绩表）
- 字段：`id`、`enrollment_id`、`student_id`、`course_id`、`semester`、`regular_score`、`final_score`、`total_score`、`grading_teacher_id`、`audit_status`
- 总评计算：`total_score = regular_score * 0.4 + final_score * 0.6`
- 约束：`(student_id, course_id, semester)` 唯一

## 3. 外键关系摘要
- 用户与院系/专业/班级通过外键建立人员组织归属
- 课程与院系关联
- 排课关联课程 + 教师 + 班级
- 选课关联学生 + 课程
- 成绩关联选课 + 学生 + 课程 + 评分教师
