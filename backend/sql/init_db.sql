-- 高校教务管理系统 MySQL 初始化脚本
-- 数据库: db_jiaowuxitong

CREATE DATABASE IF NOT EXISTS db_jiaowuxitong
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE db_jiaowuxitong;

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS scores_grade;
DROP TABLE IF EXISTS courses_teachingschedule;
DROP TABLE IF EXISTS scores_enrollment;
DROP TABLE IF EXISTS departments_classgroup;
DROP TABLE IF EXISTS courses_course;
DROP TABLE IF EXISTS departments_major;
DROP TABLE IF EXISTS departments_department;
DROP TABLE IF EXISTS users_loginlog;
DROP TABLE IF EXISTS users_user;

CREATE TABLE users_user (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  password VARCHAR(128) NOT NULL,
  last_login DATETIME NULL,
  is_superuser TINYINT(1) NOT NULL DEFAULT 0,
  username VARCHAR(150) NOT NULL UNIQUE,
  first_name VARCHAR(150) NOT NULL DEFAULT '',
  last_name VARCHAR(150) NOT NULL DEFAULT '',
  email VARCHAR(254) NOT NULL DEFAULT '',
  is_staff TINYINT(1) NOT NULL DEFAULT 0,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  date_joined DATETIME NOT NULL,
  role VARCHAR(32) NOT NULL,
  employee_or_student_id VARCHAR(32) NULL UNIQUE,
  department_id BIGINT NULL,
  major_id BIGINT NULL,
  class_group_id BIGINT NULL,
  phone VARCHAR(20) NOT NULL DEFAULT '',
  gender VARCHAR(16) NOT NULL DEFAULT 'unknown',
  birth_date DATE NULL,
  KEY idx_users_role (role),
  KEY idx_users_emp_no (employee_or_student_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE departments_department (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL UNIQUE,
  introduction LONGTEXT NOT NULL,
  created_at DATETIME NOT NULL,
  leader_id BIGINT NULL,
  KEY idx_department_leader (leader_id),
  CONSTRAINT fk_department_leader FOREIGN KEY (leader_id) REFERENCES users_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE departments_major (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL,
  code VARCHAR(32) NOT NULL UNIQUE,
  schooling_years SMALLINT UNSIGNED NOT NULL DEFAULT 4,
  department_id BIGINT NOT NULL,
  KEY idx_major_department_name (department_id, name),
  CONSTRAINT fk_major_department FOREIGN KEY (department_id) REFERENCES departments_department(id) ON DELETE CASCADE,
  CONSTRAINT uq_major_department_name UNIQUE (department_id, name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE departments_classgroup (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL,
  enrollment_year INT UNSIGNED NOT NULL,
  major_id BIGINT NOT NULL,
  counselor_id BIGINT NULL,
  KEY idx_class_major_year (major_id, enrollment_year),
  CONSTRAINT fk_class_major FOREIGN KEY (major_id) REFERENCES departments_major(id) ON DELETE CASCADE,
  CONSTRAINT fk_class_counselor FOREIGN KEY (counselor_id) REFERENCES users_user(id) ON DELETE SET NULL,
  CONSTRAINT uq_class UNIQUE (major_id, name, enrollment_year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE courses_course (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL,
  code VARCHAR(32) NOT NULL UNIQUE,
  credits DECIMAL(4,1) NOT NULL,
  periods INT UNSIGNED NOT NULL DEFAULT 32,
  course_type VARCHAR(16) NOT NULL,
  semester VARCHAR(32) NOT NULL,
  status VARCHAR(16) NOT NULL,
  created_at DATETIME NOT NULL,
  department_id BIGINT NOT NULL,
  KEY idx_course_department_semester (department_id, semester),
  KEY idx_course_status (status),
  KEY idx_course_type (course_type),
  CONSTRAINT fk_course_department FOREIGN KEY (department_id) REFERENCES departments_department(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE courses_teachingschedule (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  semester VARCHAR(32) NOT NULL,
  weekday SMALLINT UNSIGNED NOT NULL,
  section VARCHAR(32) NOT NULL,
  classroom VARCHAR(80) NOT NULL,
  week_range VARCHAR(80) NOT NULL,
  created_at DATETIME NOT NULL,
  class_group_id BIGINT NOT NULL,
  course_id BIGINT NOT NULL,
  teacher_id BIGINT NOT NULL,
  KEY idx_schedule_semester_weekday (semester, weekday),
  KEY idx_schedule_teacher_semester (teacher_id, semester),
  KEY idx_schedule_class_semester (class_group_id, semester),
  CONSTRAINT uq_schedule_teacher UNIQUE (teacher_id, semester, weekday, section, week_range),
  CONSTRAINT uq_schedule_room UNIQUE (classroom, semester, weekday, section, week_range),
  CONSTRAINT fk_schedule_class FOREIGN KEY (class_group_id) REFERENCES departments_classgroup(id) ON DELETE CASCADE,
  CONSTRAINT fk_schedule_course FOREIGN KEY (course_id) REFERENCES courses_course(id) ON DELETE CASCADE,
  CONSTRAINT fk_schedule_teacher FOREIGN KEY (teacher_id) REFERENCES users_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE scores_enrollment (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  semester VARCHAR(32) NOT NULL,
  status VARCHAR(16) NOT NULL,
  selected_at DATETIME NOT NULL,
  updated_at DATETIME NOT NULL,
  student_id BIGINT NOT NULL,
  course_id BIGINT NOT NULL,
  KEY idx_enrollment_student_semester (student_id, semester),
  KEY idx_enrollment_status (status),
  CONSTRAINT uq_enrollment UNIQUE (student_id, course_id, semester),
  CONSTRAINT fk_enrollment_student FOREIGN KEY (student_id) REFERENCES users_user(id) ON DELETE CASCADE,
  CONSTRAINT fk_enrollment_course FOREIGN KEY (course_id) REFERENCES courses_course(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE scores_grade (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  semester VARCHAR(32) NOT NULL,
  regular_score DECIMAL(5,2) NOT NULL,
  final_score DECIMAL(5,2) NOT NULL,
  total_score DECIMAL(5,2) NOT NULL,
  audit_status VARCHAR(16) NOT NULL,
  audit_note VARCHAR(255) NOT NULL DEFAULT '',
  recorded_at DATETIME NOT NULL,
  updated_at DATETIME NOT NULL,
  enrollment_id BIGINT NOT NULL UNIQUE,
  student_id BIGINT NOT NULL,
  course_id BIGINT NOT NULL,
  grading_teacher_id BIGINT NULL,
  KEY idx_grade_student_semester (student_id, semester),
  KEY idx_grade_audit_status (audit_status),
  CONSTRAINT uq_grade UNIQUE (student_id, course_id, semester),
  CONSTRAINT fk_grade_enrollment FOREIGN KEY (enrollment_id) REFERENCES scores_enrollment(id) ON DELETE CASCADE,
  CONSTRAINT fk_grade_student FOREIGN KEY (student_id) REFERENCES users_user(id) ON DELETE CASCADE,
  CONSTRAINT fk_grade_course FOREIGN KEY (course_id) REFERENCES courses_course(id) ON DELETE CASCADE,
  CONSTRAINT fk_grade_teacher FOREIGN KEY (grading_teacher_id) REFERENCES users_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE users_loginlog (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(150) NOT NULL,
  ip_address VARCHAR(64) NOT NULL DEFAULT '',
  user_agent VARCHAR(255) NOT NULL DEFAULT '',
  is_success TINYINT(1) NOT NULL DEFAULT 0,
  created_at DATETIME NOT NULL,
  user_id BIGINT NULL,
  KEY idx_loginlog_username (username),
  KEY idx_loginlog_success (is_success),
  KEY idx_loginlog_created_at (created_at),
  CONSTRAINT fk_loginlog_user FOREIGN KEY (user_id) REFERENCES users_user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 初始数据
INSERT INTO users_user (
  id,
  password,
  last_login,
  is_superuser,
  username,
  first_name,
  last_name,
  email,
  is_staff,
  is_active,
  date_joined,
  role,
  employee_or_student_id,
  gender
) VALUES (
  1,
  'pbkdf2_sha256$600000$rXAgZIGWFuYGAdQGwlVDCg$upbJ0UF91WG1eEk+XhBjTQtn+L0GYc3uxUXbwY11Brg=',
  NULL,
  1,
  'admin',
  '系统管理员',
  '',
  '',
  1,
  1,
  NOW(),
  'super_admin',
  'A0001',
  'unknown'
);

INSERT INTO departments_department (id, name, introduction, created_at, leader_id) VALUES
(1, '计算机学院', '聚焦软件工程、人工智能与数据科学方向。', NOW(), 1),
(2, '电子信息学院', '覆盖通信工程、电子科学与技术方向。', NOW(), 1);

INSERT INTO departments_major (id, name, code, schooling_years, department_id) VALUES
(1, '软件工程', 'SE001', 4, 1),
(2, '人工智能', 'AI001', 4, 1);

INSERT INTO departments_classgroup (id, name, enrollment_year, major_id, counselor_id) VALUES
(1, '软工2301', 2023, 1, NULL),
(2, '智科2301', 2023, 2, NULL);

SET FOREIGN_KEY_CHECKS = 1;
