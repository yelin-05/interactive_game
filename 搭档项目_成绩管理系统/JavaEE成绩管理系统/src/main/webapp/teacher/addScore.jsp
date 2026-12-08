<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="http://java.sun.com/jsp/jstl/core" %>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>录入成绩 - 成绩管理系统</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<div class="wrap">
    <div class="topbar">
        <div>
            <h1>录入成绩</h1>
            <p class="sub" style="margin:0">分数范围 0-100，同一学生同一课程只能录入一次</p>
        </div>
        <a class="btn ghost" href="${pageContext.request.contextPath}/teacher/index.jsp">返回</a>
    </div>

    <div class="card">
        <c:if test="${not empty msg}">
            <div class="msg ${ok ? 'ok' : 'err'}">${msg}</div>
        </c:if>

        <form method="post" action="${pageContext.request.contextPath}/score?action=add">
            <label for="studentNo">学号</label>
            <input type="text" id="studentNo" name="studentNo" value="<c:out value='${studentNo}'/>"
                   placeholder="例如 2024006" autocomplete="off">

            <label for="courseName">课程</label>
            <select id="courseName" name="courseName">
                <c:forEach var="c" items="${courses}">
                    <option value="${c}" ${c == courseName ? 'selected' : ''}>${c}</option>
                </c:forEach>
            </select>

            <label for="score">分数</label>
            <input type="text" id="score" name="score" value="<c:out value='${scoreValue}'/>"
                   placeholder="0 - 100" autocomplete="off">

            <button type="submit">提交录入</button>
        </form>
    </div>

    <p class="sub">本学期可录入课程：《Java程序设计》《数据库原理》</p>
</div>
</body>
</html>
