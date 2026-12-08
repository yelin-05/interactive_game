package com.example.score.filter;

import javax.servlet.Filter;
import javax.servlet.FilterChain;
import javax.servlet.FilterConfig;
import javax.servlet.ServletException;
import javax.servlet.ServletRequest;
import javax.servlet.ServletResponse;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import javax.servlet.http.HttpSession;
import java.io.IOException;

/**
 * 登录 + 角色拦截过滤器（在 web.xml 里配置）。
 * 1. Session 里没有 role -> 踢回登录页
 * 2. 学生访问 /teacher/* 或教师访问 /student/* -> 跳回自己的首页
 */
public class LoginFilter implements Filter {

    @Override
    public void init(FilterConfig filterConfig) {
    }

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest req = (HttpServletRequest) request;
        HttpServletResponse resp = (HttpServletResponse) response;

        String path = req.getRequestURI().substring(req.getContextPath().length());
        HttpSession session = req.getSession(false);
        Object role = session == null ? null : session.getAttribute("role");

        String ctx = req.getContextPath();

        if (role == null) {
            // 未登录：重定向到登录页，并带上提示参数
            resp.sendRedirect(ctx + "/login.jsp?need=1");
            return;
        }

        if (path.startsWith("/teacher/") && !"teacher".equals(role)) {
            resp.sendRedirect(ctx + "/student/index.jsp");
            return;
        }

        if (path.startsWith("/student/") && !"student".equals(role)) {
            resp.sendRedirect(ctx + "/teacher/index.jsp");
            return;
        }

        chain.doFilter(request, response);
    }

    @Override
    public void destroy() {
    }
}
