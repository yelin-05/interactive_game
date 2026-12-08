package com.example.score.servlet;

import com.example.score.dao.ScoreDao;
import com.example.score.dao.StudentDao;
import com.example.score.entity.Score;

import javax.servlet.ServletException;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import javax.servlet.http.HttpSession;
import java.io.IOException;
import java.util.Arrays;
import java.util.List;

/**
 * 成绩控制器：
 * GET  /score?action=list   学生查看自己的成绩
 * GET  /score?action=stats  教师查看某门课的统计
 * POST /score?action=add    教师录入成绩
 */
@WebServlet("/score")
public class ScoreServlet extends HttpServlet {

    /** 课程下拉框的数据源，录入和统计共用，避免两处写死不一致 */
    public static final List<String> COURSES =
            Arrays.asList("Java程序设计", "数据库原理");

    private final ScoreDao scoreDao = new ScoreDao();
    private final StudentDao studentDao = new StudentDao();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        String action = req.getParameter("action");
        try {
            if ("list".equals(action)) {
                if (!requireRole(req, resp, "student")) {
                    return;
                }
                showList(req, resp);
            } else if ("stats".equals(action)) {
                if (!requireRole(req, resp, "teacher")) {
                    return;
                }
                showStats(req, resp);
            } else {
                resp.sendRedirect(req.getContextPath() + "/index.jsp");
            }
        } catch (Exception e) {
            throw new ServletException("查询成绩失败", e);
        }
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        if ("add".equals(req.getParameter("action"))) {
            if (!requireRole(req, resp, "teacher")) {
                return;
            }
            addScore(req, resp);
        } else {
            resp.sendRedirect(req.getContextPath() + "/index.jsp");
        }
    }

    /**
     * 角色校验：拦截“已登录但角色不符”的请求。
     * 例如学生直接请求 /score?action=add 录入成绩，或 /score?action=stats 查看统计，
     * 都会被这里挡下并返回 403，避免越权（LoginFilter 只判断是否登录，不做角色区分）。
     */
    private boolean requireRole(HttpServletRequest req, HttpServletResponse resp, String role)
            throws IOException {
        HttpSession session = req.getSession(false);
        Object current = session == null ? null : session.getAttribute("role");
        if (!role.equals(current)) {
            resp.sendError(HttpServletResponse.SC_FORBIDDEN, "无权访问该功能");
            return false;
        }
        return true;
    }

    /** 学生查看本人成绩，并算个人平均分 */
    private void showList(HttpServletRequest req, HttpServletResponse resp)
            throws Exception {
        HttpSession session = req.getSession(false);
        String studentNo = session == null ? null : (String) session.getAttribute("studentNo");
        if (studentNo == null) {
            resp.sendRedirect(req.getContextPath() + "/login.jsp?need=1");
            return;
        }

        List<Score> list = scoreDao.getByStudentNo(studentNo);
        double sum = 0;
        for (Score s : list) {
            sum += s.getScore();
        }
        double avg = list.isEmpty() ? 0 : sum / list.size();

        req.setAttribute("scores", list);
        req.setAttribute("count", list.size());
        req.setAttribute("avg", String.format("%.1f", avg));
        req.setAttribute("studentName", studentDao.getName(studentNo));
        req.getRequestDispatcher("/student/myScores.jsp").forward(req, resp);
    }

    /** 教师查看课程平均分、及格率 */
    private void showStats(HttpServletRequest req, HttpServletResponse resp)
            throws Exception {
        String courseName = req.getParameter("courseName");
        if (courseName == null || !COURSES.contains(courseName)) {
            courseName = COURSES.get(0);
        }

        double avg = scoreDao.getAvg(courseName);
        double passRate = scoreDao.getPassRate(courseName);
        int count = scoreDao.getCount(courseName);

        req.setAttribute("courseName", courseName);
        req.setAttribute("courses", COURSES);
        req.setAttribute("avg", String.format("%.1f", avg));
        req.setAttribute("passRate", String.format("%.1f", passRate));
        req.setAttribute("count", count);
        req.setAttribute("passCount", (int) Math.round(count * passRate / 100.0));
        req.getRequestDispatcher("/teacher/stats.jsp").forward(req, resp);
    }

    /** 教师录入成绩：参数校验 -> 学号存在性校验 -> 入库 */
    private void addScore(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        String studentNo = trim(req.getParameter("studentNo"));
        String courseName = trim(req.getParameter("courseName"));
        String scoreText = trim(req.getParameter("score"));

        String error = null;
        double score = -1;
        if (studentNo.isEmpty()) {
            error = "学号不能为空";
        } else if (!COURSES.contains(courseName)) {
            error = "请选择正确的课程";
        } else {
            try {
                score = Double.parseDouble(scoreText);
                if (score < 0 || score > 100) {
                    error = "分数必须在 0 到 100 之间";
                }
            } catch (NumberFormatException e) {
                error = "分数必须是数字";
            }
        }

        try {
            if (error == null && !studentDao.exists(studentNo)) {
                error = "学号 " + studentNo + " 不存在，请先确认学生已建档";
            }
            if (error == null && scoreDao.exists(studentNo, courseName)) {
                error = "学号 " + studentNo + " 的《" + courseName + "》成绩已存在，请勿重复录入";
            }
            if (error == null) {
                scoreDao.addScore(studentNo, courseName, score);
            }
        } catch (Exception e) {
            throw new ServletException("录入成绩失败", e);
        }

        req.setAttribute("msg", error == null ? "录入成功" : error);
        req.setAttribute("ok", error == null);
        // 回显用户填过的内容，避免录入失败后表单被清空
        req.setAttribute("studentNo", studentNo);
        req.setAttribute("courseName", courseName);
        req.setAttribute("scoreValue", scoreText);
        req.setAttribute("courses", COURSES);
        req.getRequestDispatcher("/teacher/addScore.jsp").forward(req, resp);
    }

    private static String trim(String s) {
        return s == null ? "" : s.trim();
    }
}
