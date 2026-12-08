-- 成绩管理系统 建库建表脚本
-- MySQL 8.x，执行方式：mysql -uroot -p123456 < schema.sql

CREATE DATABASE IF NOT EXISTS score_db
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_general_ci;

USE score_db;

DROP TABLE IF EXISTS score;
DROP TABLE IF EXISTS `user`;
DROP TABLE IF EXISTS student;

-- 学生表：学号为主键，成绩表通过学号关联
CREATE TABLE student (
    student_no VARCHAR(20) NOT NULL COMMENT '学号',
    name       VARCHAR(50) NOT NULL COMMENT '姓名',
    class_name VARCHAR(50)          COMMENT '班级',
    PRIMARY KEY (student_no)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '学生信息';

-- 用户表：教师/学生共用一个登录入口，用 role 区分
CREATE TABLE `user` (
    id         INT          NOT NULL AUTO_INCREMENT,
    username   VARCHAR(50)  NOT NULL COMMENT '登录名',
    password   VARCHAR(100) NOT NULL COMMENT '密码',
    role       VARCHAR(20)  NOT NULL COMMENT 'teacher / student',
    student_no VARCHAR(20)           COMMENT '仅学生账号有值',
    PRIMARY KEY (id),
    UNIQUE KEY uk_username (username),
    CONSTRAINT fk_user_student FOREIGN KEY (student_no) REFERENCES student (student_no)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '登录账号';

-- 成绩表：一个学生一门课一条记录
CREATE TABLE score (
    id          INT         NOT NULL AUTO_INCREMENT,
    student_no  VARCHAR(20) NOT NULL COMMENT '学号',
    course_name VARCHAR(50) NOT NULL COMMENT '课程名',
    score       DOUBLE      NOT NULL COMMENT '分数 0-100',
    PRIMARY KEY (id),
    UNIQUE KEY uk_student_course (student_no, course_name),
    CONSTRAINT fk_score_student FOREIGN KEY (student_no) REFERENCES student (student_no)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT '成绩';

-- ---------- 测试数据 ----------
INSERT INTO student (student_no, name, class_name) VALUES
('2024001', '张三', '计科2401'),
('2024002', '李四', '计科2401'),
('2024003', '王五', '计科2402'),
('2024004', '赵六', '计科2402'),
('2024005', '孙七', '计科2403'),
('2024006', '周八', '计科2403');

INSERT INTO `user` (username, password, role, student_no) VALUES
('teacher', '123456', 'teacher', NULL),
('2024001', '123456', 'student', '2024001');

-- Java程序设计：85,58,72,90,45 -> 平均分 70.0，及格 3/5 = 60%
-- 数据库原理：78,88,55,92,66 -> 平均分 75.8，及格 4/5 = 80%
INSERT INTO score (student_no, course_name, score) VALUES
('2024001', 'Java程序设计', 85),
('2024002', 'Java程序设计', 58),
('2024003', 'Java程序设计', 72),
('2024004', 'Java程序设计', 90),
('2024005', 'Java程序设计', 45),
('2024001', '数据库原理', 78),
('2024002', '数据库原理', 88),
('2024003', '数据库原理', 55),
('2024004', '数据库原理', 92),
('2024005', '数据库原理', 66);
