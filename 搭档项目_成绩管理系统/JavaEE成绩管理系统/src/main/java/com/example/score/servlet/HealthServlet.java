package com.example.score.servlet;

import com.example.score.util.DBUtil;

import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.io.PrintWriter;
import java.sql.Connection;

/**
 * 部署后的健康检查：浏览器或脚本访问 /health，
 * 返回 status=UP 表示应用活着，db=UP 表示数据库连得上。
 * 部署验证脚本只认这两个值，避免"页面打得开但数据库连不上"被误判为成功。
 */
@WebServlet("/health")
public class HealthServlet extends HttpServlet {

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        resp.setContentType("text/plain;charset=UTF-8");
        PrintWriter out = resp.getWriter();

        Connection conn = null;
        String db = "DOWN";
        try {
            conn = DBUtil.getConnection();
            if (conn.isValid(3)) {
                db = "UP";
            }
        } catch (Exception e) {
            e.printStackTrace();
        } finally {
            DBUtil.close(null, null, conn);
        }

        out.println("status=" + ("UP".equals(db) ? "UP" : "DOWN") + ",db=" + db + ",version=1.0");
    }
}
