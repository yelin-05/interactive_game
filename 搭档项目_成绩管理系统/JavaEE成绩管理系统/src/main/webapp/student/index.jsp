<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>学生中心 - 成绩管理系统</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<div class="wrap">
    <div class="topbar">
        <div>
            <h1>学生中心</h1>
            <p class="sub" style="margin:0">
                欢迎，${sessionScope.realName}（学号 ${sessionScope.studentNo}）
            </p>
        </div>
        <a class="btn ghost" href="${pageContext.request.contextPath}/logout">退出登录</a>
    </div>

    <div class="menu">
        <a class="item" href="${pageContext.request.contextPath}/score?action=list">
            <strong>我的成绩</strong>
            <span>查看各科成绩与个人平均分</span>
        </a>
    </div>
</div>
</body>
</html>
