<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>成绩管理系统</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<div class="wrap">
    <div class="card">
        <h1>学生成绩管理系统</h1>
        <p class="sub">JSP + Servlet + JDBC + MySQL 课程设计</p>

        <div class="menu">
            <a class="item" href="${pageContext.request.contextPath}/login.jsp">
                <strong>进入系统</strong>
                <span>教师 / 学生统一登录入口</span>
            </a>
            <a class="item" href="${pageContext.request.contextPath}/test">
                <strong>数据库自检</strong>
                <span>检查 JDBC 连接与 DAO 是否正常</span>
            </a>
        </div>
    </div>

    <div class="card">
        <h2>运行环境</h2>
        <table>
            <tr><th style="width:160px">服务器</th><td><%= application.getServerInfo() %></td></tr>
            <tr><th>Servlet API</th><td><%= application.getMajorVersion() %>.<%= application.getMinorVersion() %></td></tr>
            <tr><th>Java 版本</th><td><%= System.getProperty("java.version") %></td></tr>
            <tr><th>当前时间</th><td><%= new java.text.SimpleDateFormat("yyyy-MM-dd HH:mm:ss").format(new java.util.Date()) %></td></tr>
        </table>
    </div>
</div>
</body>
</html>
