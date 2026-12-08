<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="http://java.sun.com/jsp/jstl/core" %>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>登录 - 成绩管理系统</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<div class="wrap" style="max-width:420px;padding-top:80px">
    <div class="card">
        <h1>成绩管理系统</h1>
        <p class="sub">教师录入与统计，学生查询个人成绩</p>

        <c:if test="${param.need == '1'}">
            <div class="msg err">请先登录后再访问该页面</div>
        </c:if>
        <c:if test="${param.logout == '1'}">
            <div class="msg ok">已退出登录</div>
        </c:if>
        <c:if test="${not empty error}">
            <div class="msg err">${error}</div>
        </c:if>

        <form method="post" action="${pageContext.request.contextPath}/login">
            <c:set var="lastUser" value="${not empty username ? username : param.username}"/>
            <label for="username">用户名</label>
            <input type="text" id="username" name="username" value="<c:out value='${lastUser}'/>"
                   placeholder="教师账号或学号" autocomplete="username">

            <label for="password">密码</label>
            <input type="password" id="password" name="password"
                   placeholder="请输入密码" autocomplete="current-password">

            <button type="submit">登 录</button>
        </form>

        <p class="sub" style="margin:18px 0 0">
            测试账号：教师 <b>teacher / 123456</b>，学生 <b>2024001 / 123456</b>
        </p>
    </div>
</div>
</body>
</html>
