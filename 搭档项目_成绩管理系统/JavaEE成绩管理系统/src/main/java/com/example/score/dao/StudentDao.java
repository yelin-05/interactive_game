package com.example.score.dao;

import com.example.score.util.DBUtil;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

/**
 * 学生信息查询（录成绩时校验学号、页面上显示姓名）。
 */
public class StudentDao {

    /**
     * 学号是否存在。
     */
    public boolean exists(String studentNo) throws SQLException {
        String sql = "SELECT 1 FROM student WHERE student_no = ?";
        Connection conn = null;
        PreparedStatement ps = null;
        ResultSet rs = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, studentNo);
            rs = ps.executeQuery();
            return rs.next();
        } finally {
            DBUtil.close(rs, ps, conn);
        }
    }

    /**
     * 按学号查姓名，查不到返回 null。
     */
    public String getName(String studentNo) throws SQLException {
        String sql = "SELECT name FROM student WHERE student_no = ?";
        Connection conn = null;
        PreparedStatement ps = null;
        ResultSet rs = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, studentNo);
            rs = ps.executeQuery();
            return rs.next() ? rs.getString("name") : null;
        } finally {
            DBUtil.close(rs, ps, conn);
        }
    }
}
