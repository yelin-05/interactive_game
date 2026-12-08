<%@ page contentType="text/html;charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="http://java.sun.com/jsp/jstl/core" %>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>我的成绩 - 成绩管理系统</title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/style.css">
</head>
<body>
<div class="wrap">
    <div class="topbar">
        <div>
            <h1>我的成绩</h1>
            <p class="sub" style="margin:0">
                ${studentName}（${sessionScope.studentNo}）
            </p>
        </div>
        <a class="btn ghost" href="${pageContext.request.contextPath}/student/index.jsp">返回</a>
    </div>

    <div class="card">
        <c:choose>
            <c:when test="${empty scores}">
                <p class="empty">暂时还没有成绩记录。</p>
            </c:when>
            <c:otherwise>
                <table>
                    <thead>
                    <tr>
                        <th style="width:70px">序号</th>
                        <th>课程</th>
                        <th style="width:110px">分数</th>
                        <th style="width:110px">是否及格</th>
                    </tr>
                    </thead>
                    <tbody>
                    <c:forEach var="s" items="${scores}" varStatus="st">
                        <tr>
                            <td>${st.count}</td>
                            <td>${s.courseName}</td>
                            <td>${s.scoreText}</td>
                            <td>
                                <c:choose>
                                    <c:when test="${s.score >= 60}">及格</c:when>
                                    <c:otherwise>不及格</c:otherwise>
                                </c:choose>
                            </td>
                        </tr>
                    </c:forEach>
                    </tbody>
                    <tfoot>
                    <tr>
                        <td colspan="2">共 ${count} 门课程，个人平均分</td>
                        <td colspan="2">${avg} 分</td>
                    </tr>
                    </tfoot>
                </table>
            </c:otherwise>
        </c:choose>
    </div>
</div>
</body>
</html>
