<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="http://java.sun.com/jsp/jstl/core" %>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>成绩统计 - 成绩管理系统</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<div class="wrap">
    <div class="topbar">
        <div>
            <h1>成绩统计</h1>
            <p class="sub" style="margin:0">按课程统计平均分与及格率（及格线 60 分）</p>
        </div>
        <a class="btn ghost" href="${pageContext.request.contextPath}/teacher/index.jsp">返回</a>
    </div>

    <div class="card">
        <form method="get" action="${pageContext.request.contextPath}/score">
            <input type="hidden" name="action" value="stats">
            <label for="courseName">选择课程</label>
            <select id="courseName" name="courseName" onchange="this.form.submit()">
                <c:forEach var="c" items="${courses}">
                    <option value="${c}" ${c == courseName ? 'selected' : ''}>${c}</option>
                </c:forEach>
            </select>
            <button type="submit">查看统计</button>
        </form>
    </div>

    <div class="card">
        <h2>${courseName}</h2>
        <div class="stats">
            <div class="stat">
                <div class="k">平均分</div>
                <div class="v">${avg}</div>
            </div>
            <div class="stat">
                <div class="k">及格率</div>
                <div class="v">${passRate}%</div>
            </div>
            <div class="stat">
                <div class="k">参考人数</div>
                <div class="v">${count}</div>
            </div>
            <div class="stat">
                <div class="k">及格人数</div>
                <div class="v">${passCount}</div>
            </div>
        </div>
        <c:if test="${count == 0}">
            <p class="empty">这门课还没有任何成绩记录，统计结果为 0。</p>
        </c:if>
    </div>
</div>
</body>
</html>
