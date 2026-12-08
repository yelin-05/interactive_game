package com.example.score.servlet;

import com.example.score.dao.ScoreDao;
import com.example.score.entity.Score;

import javax.servlet.ServletException;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.io.PrintWriter;
import java.util.List;

/**
 * 临时自测 Servlet：验证数据库连通性和 ScoreDao 的四个方法。
 * 阶段一验证通过后可以删掉，或者保留访问 /test 做健康检查。
 */
@WebServlet("/test")
public class TestServlet extends HttpServlet {

    private final ScoreDao scoreDao = new ScoreDao();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp)
            throws ServletException, IOException {
        resp.setContentType("text/plain;charset=UTF-8");
        PrintWriter out = resp.getWriter();
        try {
            List<Score> list = scoreDao.getByStudentNo("2024001");
            out.println("== getByStudentNo(2024001) ==");
            for (Score s : list) {
                out.println(s);
            }
            out.println("== getAvg(Java程序设计) = " + scoreDao.getAvg("Java程序设计"));
            out.println("== getPassRate(Java程序设计) = " + scoreDao.getPassRate("Java程序设计"));
            out.println("== getAvg(不存在的课) = " + scoreDao.getAvg("不存在的课"));
            out.println("== getPassRate(不存在的课) = " + scoreDao.getPassRate("不存在的课"));
        } catch (Exception e) {
            out.println("FAILED: " + e.getClass().getName() + ": " + e.getMessage());
            e.printStackTrace();
        }
    }
}
