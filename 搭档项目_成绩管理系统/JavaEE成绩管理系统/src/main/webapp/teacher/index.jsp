<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="http://java.sun.com/jsp/jstl/core" %>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>教师工作台 - 成绩管理系统</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<div class="wrap">
    <div class="topbar">
        <div>
            <h1>教师工作台</h1>
            <p class="sub" style="margin:0">欢迎，${sessionScope.realName}（${sessionScope.username}）</p>
        </div>
        <a class="btn ghost" href="${pageContext.request.contextPath}/logout">退出登录</a>
    </div>

    <div class="menu">
        <a class="item" href="${pageContext.request.contextPath}/teacher/addScore.jsp">
            <strong>录入成绩</strong>
            <span>按学号 + 课程录入 0-100 的分数</span>
        </a>
        <a class="item" href="${pageContext.request.contextPath}/score?action=stats">
            <strong>成绩统计</strong>
            <span>查看课程平均分与及格率</span>
        </a>
    </div>
</div>
</body>
</html>
