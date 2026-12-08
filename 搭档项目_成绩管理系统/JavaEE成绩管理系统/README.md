# 成绩管理系统（JSP / Servlet / JDBC / MySQL）

软件工程课程设计：教师录入成绩、学生查询个人成绩、按课程统计平均分与及格率，登录后用 Session 区分教师/学生角色。

## 一、功能

| 角色 | 功能 |
| --- | --- |
| 教师 | 登录、录入成绩（学号 + 课程 + 分数，0-100 校验、学号存在性校验、重复录入拦截）、按课程查看平均分/及格率/参考人数 |
| 学生 | 登录、查看本人各科成绩与是否及格、个人平均分 |
| 公共 | 未登录拦截、角色越权拦截、退出登录、UTF-8 编码统一 |

## 二、运行环境（本机已验证）

| 组件 | 版本 | 位置 |
| --- | --- | --- |
| JDK | 24.0.2 | `D:\java\jdk-24.0.2`（`JAVA_HOME` 已配置） |
| Tomcat | **9.0.122** | `D:\apache-tomcat-9.0.122` |
| MySQL | 8.4.10 | Windows 服务 `MySQL84`，端口 3306 |
| Maven | 3.9.16 | `D:\apache-maven-3.9.16` |
| IDEA | 2025.3.3 | `D:\IntelliJ IDEA 2025.3.3` |

> **必须是 Tomcat 9**：Tomcat 10 起包名从 `javax.servlet` 改成 `jakarta.servlet`，本项目用的是 `javax.servlet`，放进 Tomcat 10 会报 `ClassNotFoundException`。

数据库连接信息不写在代码里，放在 `src/main/resources/db.properties`（已加入 `.gitignore`，不会提交）。
首次使用先复制模板再改成自己的账号密码：

```powershell
Copy-Item src\main\resources\db.properties.example src\main\resources\db.properties
# 然后编辑 db.properties，把 db.password 改成你本机 MySQL 的 root 密码
```

默认库名 `score_db`，账号 `root`。

## 三、跑起来

### 0. 一键脚本（本机已部署）

双击项目根目录里的脚本即可，路径已经写死在脚本里（不用配环境变量）：

| 脚本 | 作用 |
| --- | --- |
| `deploy.bat` | 重新打包 war → 清掉旧部署 → 拷进 Tomcat → 启动（改了代码后运行这个） |
| `start-server.bat` | 只启动 Tomcat（已在运行会提示，不会重复启动） |
| `stop-server.bat` | 停止 Tomcat |

桌面已放好「成绩管理系统」快捷方式，双击直接打开系统。
访问地址：<http://127.0.0.1:8080/score-management/>

> MySQL 服务 `MySQL84` 是开机自启的，所以重启电脑后只需要运行一次 `start-server.bat`。
> 如果想让 Tomcat 也开机自启：把 `start-server.bat` 的快捷方式放进
> `shell:startup`（Win+R 输入 `shell:startup` 回车）即可。

### 1. 初始化数据库


```powershell
# 本机 mysql 命令行客户端缺 OpenSSL DLL 起不来，用自带的小工具执行 schema.sql
cd "D:\javaee homework"
java -cp C:\Users\26834\.m2\repository\com\mysql\mysql-connector-j\8.4.0\mysql-connector-j-8.4.0.jar `
     tools/InitDb.java sql/schema.sql
```

输出 `schema executed OK` 和 `students=6 users=2 scores=10 javaAvg=70.0` 即成功。
（也可以直接 `mysql -uroot -p < sql/schema.sql`，效果一样。）

### 2. IDEA 里运行

1. `File → Open` 选择本目录（含 `pom.xml`），按 Maven 项目导入。
2. `Project Structure`：SDK 选 JDK 24，Language level 11。
3. `Run → Edit Configurations → + → Tomcat Server → Local`：
   - Application server 选 `D:\apache-tomcat-9.0.122`
   - Deployment 添加 `score-management:war exploded`，Application context 填 `/score-management`
4. 启动，访问 <http://localhost:8080/score-management/>

### 3. 命令行构建部署

```powershell
mvn clean package
Copy-Item target\score-management.war D:\apache-tomcat-9.0.122\webapps\ -Force
D:\apache-tomcat-9.0.122\bin\startup.bat
```

## 四、测试账号

| 账号 | 密码 | 角色 |
| --- | --- | --- |
| teacher | 123456 | 教师 |
| 2024001 | 123456 | 学生（张三） |

## 五、代码结构

```
src/main/java/com/example/score/
    util/DBUtil.java            加载驱动、取连接、关资源
    entity/Score.java           成绩实体（对应 score 表）
    entity/User.java            登录用户（对应 user 表）
    dao/ScoreDao.java           增成绩、按学号查、平均分、及格率、参考人数
    dao/UserDao.java            按用户名密码查用户
    dao/StudentDao.java         学号是否存在、查姓名
    servlet/LoginServlet.java   /login   登录、写 Session、按角色跳转
    servlet/LogoutServlet.java  /logout  销毁 Session
    servlet/ScoreServlet.java   /score   action=list / stats / add
    servlet/TestServlet.java    /test    临时自检：打印 DAO 结果，验证 JDBC 通不通
    filter/EncodingFilter.java  /*       POST 中文编码 UTF-8
    filter/LoginFilter.java     /teacher/* /student/* /score   登录 + 角色拦截

src/main/webapp/
    index.jsp                   首页（环境信息 + 入口）
    login.jsp                   登录页
    teacher/index.jsp           教师工作台
    teacher/addScore.jsp        录入成绩
    teacher/stats.jsp           成绩统计
    student/index.jsp           学生中心
    student/myScores.jsp        我的成绩
    css/style.css               样式
    WEB-INF/web.xml             过滤器、Session 超时、欢迎页

sql/schema.sql                  建库建表 + 测试数据
tools/InitDb.java               执行 schema.sql 的小工具
TEST-REPORT.md                  24 条功能测试记录（含手算校验）
DEPLOY.md                       部署步骤、部署后验证与常见故障排查
实验报告/                       实验一 ~ 实验八的 docx 报告
```

## 六、分层与关键设计

- **JSP**：只负责展示，用 JSTL（`c:forEach`、`c:if`、`c:choose`）循环和判断，不写业务 SQL。
- **Servlet**：接收参数、校验、调 DAO、把结果放进 request，forward 到 JSP（`/score?action=stats` 这类单一入口）。
- **DAO**：所有 SQL 都在这里，统一用 `PreparedStatement` + `?` 占位，防 SQL 注入；`DBUtil.close` 统一释放资源。
- **Filter**：`EncodingFilter` 统一 UTF-8；`LoginFilter` 判断 Session 里的 `role`，并拦截跨角色访问。

### 关键实现点（答辩可讲的）

1. `getPassRate` 用一条 SQL 同时取总数和及格数：
   `SUM(CASE WHEN score >= 60 THEN 1 ELSE 0 END)`，分母为 0 时返回 0，避免除零。
2. `getAvg` 用 `rs.wasNull()` 区分"没有记录"和"平均分真的是 0"。
3. 重复录入先用 `SELECT COUNT(*)` 查一次，已存在就直接提示；数据库唯一索引 `uk_student_course(student_no, course_name)` 再兜一层。
4. 分数校验在服务端做（`0 <= score <= 100`），不能只靠前端 `type=number`。

## 七、常见问题

| 现象 | 原因 / 解决 |
| --- | --- |
| 启动报 `NoClassDefFoundError: javax/servlet/...` | 用了 Tomcat 10+，换 Tomcat 9 |
| 页面 404 | Application context 不是 `/score-management`，或 war 没拷进 `webapps` |
| 中文乱码 | 检查 `EncodingFilter` 是否在 `web.xml` 里、JSP 是否 `pageEncoding="UTF-8"`、JDBC URL 是否带 `characterEncoding=utf8` |
| `Access denied for user 'root'` | 密码不对，改 `src/main/resources/db.properties` 里的 `db.password` |
| 端口 8080 被占 | 改 `conf/server.xml` 里的 Connector 端口，或先关掉旧 Tomcat |
