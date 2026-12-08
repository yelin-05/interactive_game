package com.example.score.servlet;

import com.example.score.dao.StudentDao;
import com.example.score.dao.UserDao;
import com.example.score.entity.User;

import javax.servlet.ServletException;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import javax.servlet.http.HttpSession;
import java.io.IOException;

/**
 * 登录：POST /login。
 * 校验通过后把 role、username、student_no 放进 Session，再按角色跳不同首页。
 */
@WebServlet("/login")
public class LoginServlet extends HttpServlet {

    private final UserDao userDao = new UserDao();
    private final StudentDao studentDao = new StudentDao();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        req.getRequestDispatcher("/login.jsp").forward(req, resp);
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        String username = trim(req.getParameter("username"));
        String password = trim(req.getParameter("password"));

        if (username.isEmpty() || password.isEmpty()) {
            fail(req, resp, username, "用户名和密码都不能为空");
            return;
        }

        try {
            User user = userDao.login(username, password);
            if (user == null) {
                fail(req, resp, username, "用户名或密码错误");
                return;
            }

            // 登录成功，把角色和学号放进 Session，后面的页面和过滤器都从这里取
            HttpSession session = req.getSession();
            session.setAttribute("role", user.getRole());
            session.setAttribute("username", user.getUsername());
            session.setAttribute("studentNo", user.getStudentNo());
            if (user.isStudent() && user.getStudentNo() != null) {
                session.setAttribute("realName", studentDao.getName(user.getStudentNo()));
            } else {
                session.setAttribute("realName", "教师");
            }

            String ctx = req.getContextPath();
            if (user.isTeacher()) {
                resp.sendRedirect(ctx + "/teacher/index.jsp");
            } else {
                resp.sendRedirect(ctx + "/student/index.jsp");
            }
        } catch (Exception e) {
            throw new ServletException("登录查询失败", e);
        }
    }

    private void fail(HttpServletRequest req, HttpServletResponse resp,
                      String username, String message) throws ServletException, IOException {
        req.setAttribute("error", message);
        req.setAttribute("username", username);
        req.getRequestDispatcher("/login.jsp").forward(req, resp);
    }

    private static String trim(String s) {
        return s == null ? "" : s.trim();
    }
}
