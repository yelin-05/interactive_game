# 部署说明（DEPLOY）

本项目是 JavaEE 8 的 JSP/Servlet 课程项目，打包成 `score-management.war`，部署在外置 Tomcat 9 上。

## 1. 环境要求

| 组件 | 版本 | 说明 |
| --- | --- | --- |
| JDK | 8 / 11 / 17+ 均可 | 编译目标为 Java 11（`maven.compiler.release=11`） |
| Tomcat | 9.0.x | 必须 Tomcat 9：项目使用 `javax.servlet.*`，Tomcat 10+ 已改成 `jakarta.servlet.*` |
| MySQL | 8.0+ | 库名 `score_db`，字符集 utf8mb4 |
| Maven | 3.8+ | 也可以用 IDEA 自带的 Maven |

## 2. 初始化数据库

```powershell
# 方式一：用 MySQL 客户端（Navicat / IDEA 数据库面板 / mysql 命令行）
mysql -uroot -p < sql/schema.sql

# 方式二：本机 mysql 客户端不可用时，用仓库里的小工具
java -cp <mysql-connector-j-x.x.x.jar> tools/InitDb.java sql/schema.sql
```

脚本会 `CREATE DATABASE IF NOT EXISTS score_db`，建 3 张表（`student`、`user`、`score`）并写入测试数据（6 个学生、10 条成绩）。脚本可重复执行，执行后会重建表。

## 3. 配置数据库连接

连接信息不写在代码里，复制模板后填写：

```powershell
Copy-Item src\main\resources\db.properties.example src\main\resources\db.properties
# 编辑 db.properties：db.username / db.password 改成自己本机的账号密码
```

`db.properties` 已加入 `.gitignore`，不会提交到仓库。

## 4. 构建

```powershell
mvn clean package
# 产物：target/score-management.war
```

编译目标 Java 11；如果 Tomcat 用的 JDK 版本较高（如 17/21/24），WAR 仍可直接运行。

## 5. 部署到 Tomcat 9

```powershell
Copy-Item target\score-management.war D:\apache-tomcat-9.0.122\webapps\ -Force
D:\apache-tomcat-9.0.122\bin\startup.bat
```

WAR 文件名决定上下文路径，因此必须保持 `score-management.war`，访问地址为 `http://localhost:8080/score-management/`。

仓库里也提供了一键脚本：

- `deploy.bat`：打包 → 清理旧部署 → 复制 WAR → 启动 Tomcat
- `start-server.bat` / `stop-server.bat`：只启停 Tomcat

## 6. 部署后验证

| 检查项 | 地址 / 命令 | 期望结果 |
| --- | --- | --- |
| 应用存活 | `GET /score-management/health` | `status=UP,db=UP,version=1.0` |
| 数据库与 DAO | `GET /score-management/test` | 打印 2024001 的成绩及平均分、及格率 |
| 首页 | `GET /score-management/` | 200，中文正常 |
| 登录 | `teacher / 123456` | 跳转 `/teacher/index.jsp` |
| 业务规则 | 录入分数 120 | 提示"分数必须在 0 到 100 之间" |

`/health` 只有在数据库连接正常时才返回 `db=UP`，避免"页面打开但数据库没连上"被误判成部署成功。

## 7. 常见故障

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 404 | 上下文路径不对 / WAR 没复制进 `webapps` | 确认文件名是 `score-management.war`，访问 `/score-management/` |
| 500，日志 `ClassNotFoundException: javax.servlet.*` | 用了 Tomcat 10+ | 换 Tomcat 9 |
| 500，`数据库配置加载失败` | 缺 `db.properties` | 按第 3 步复制模板并填写 |
| `Access denied for user 'root'` | `db.properties` 密码不对 | 改成实际密码后重新打包 |
| 中文乱码 | 编码链未统一 | JSP 的 `pageEncoding`、`EncodingFilter`、JDBC URL 的 `characterEncoding=utf8` 三处一致 |
| 端口 8080 被占用 | 已有 Tomcat 实例 | 先 `stop-server.bat`，或改 `conf/server.xml` 端口 |
