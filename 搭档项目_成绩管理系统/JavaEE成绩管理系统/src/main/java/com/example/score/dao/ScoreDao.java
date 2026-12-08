package com.example.score.dao;

import com.example.score.entity.Score;
import com.example.score.util.DBUtil;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

/**
 * 成绩数据访问层。所有 SQL 都用 PreparedStatement，参数用 ? 占位，防 SQL 注入。
 */
public class ScoreDao {

    /**
     * 新增一条成绩。同一学生同一课程只能有一条记录（数据库里也有唯一索引兜底）。
     */
    public boolean addScore(String studentNo, String courseName, double score) throws SQLException {
        String sql = "INSERT INTO score (student_no, course_name, score) VALUES (?, ?, ?)";
        Connection conn = null;
        PreparedStatement ps = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, studentNo);
            ps.setString(2, courseName);
            ps.setDouble(3, score);
            return ps.executeUpdate() > 0;
        } finally {
            DBUtil.close(ps, conn);
        }
    }

    /**
     * 某学生某门课是否已经录入过成绩。
     */
    public boolean exists(String studentNo, String courseName) throws SQLException {
        String sql = "SELECT COUNT(*) FROM score WHERE student_no = ? AND course_name = ?";
        Connection conn = null;
        PreparedStatement ps = null;
        ResultSet rs = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, studentNo);
            ps.setString(2, courseName);
            rs = ps.executeQuery();
            return rs.next() && rs.getInt(1) > 0;
        } finally {
            DBUtil.close(rs, ps, conn);
        }
    }

    /**
     * 查询某学生的所有成绩。
     */
    public List<Score> getByStudentNo(String studentNo) throws SQLException {
        String sql = "SELECT id, student_no, course_name, score FROM score "
                + "WHERE student_no = ? ORDER BY course_name";
        List<Score> list = new ArrayList<>();
        Connection conn = null;
        PreparedStatement ps = null;
        ResultSet rs = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, studentNo);
            rs = ps.executeQuery();
            while (rs.next()) {
                Score s = new Score();
                s.setId(rs.getInt("id"));
                s.setStudentNo(rs.getString("student_no"));
                s.setCourseName(rs.getString("course_name"));
                s.setScore(rs.getDouble("score"));
                list.add(s);
            }
            return list;
        } finally {
            DBUtil.close(rs, ps, conn);
        }
    }

    /**
     * 某门课的平均分。没有记录时返回 0。
     */
    public double getAvg(String courseName) throws SQLException {
        String sql = "SELECT AVG(score) FROM score WHERE course_name = ?";
        Connection conn = null;
        PreparedStatement ps = null;
        ResultSet rs = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, courseName);
            rs = ps.executeQuery();
            if (rs.next()) {
                double avg = rs.getDouble(1);
                // 一行记录都没有时 AVG 返回 NULL，getDouble 得到 0，这里用 wasNull 区分
                return rs.wasNull() ? 0 : avg;
            }
            return 0;
        } finally {
            DBUtil.close(rs, ps, conn);
        }
    }

    /**
     * 某门课的参考人数。
     */
    public int getCount(String courseName) throws SQLException {
        String sql = "SELECT COUNT(*) FROM score WHERE course_name = ?";
        Connection conn = null;
        PreparedStatement ps = null;
        ResultSet rs = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, courseName);
            rs = ps.executeQuery();
            return rs.next() ? rs.getInt(1) : 0;
        } finally {
            DBUtil.close(rs, ps, conn);
        }
    }

    /**
     * 某门课的及格率，返回百分数值（例如 60.0 表示 60%）。
     * 总数为 0 时返回 0，避免除零。
     */
    public double getPassRate(String courseName) throws SQLException {
        String sql = "SELECT COUNT(*) AS total, "
                + "SUM(CASE WHEN score >= 60 THEN 1 ELSE 0 END) AS passed "
                + "FROM score WHERE course_name = ?";
        Connection conn = null;
        PreparedStatement ps = null;
        ResultSet rs = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, courseName);
            rs = ps.executeQuery();
            if (rs.next()) {
                int total = rs.getInt("total");
                int passed = rs.getInt("passed");
                if (total == 0) {
                    return 0;
                }
                return passed * 100.0 / total;
            }
            return 0;
        } finally {
            DBUtil.close(rs, ps, conn);
        }
    }
}
