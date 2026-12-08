package com.example.score.dao;

import com.example.score.entity.User;
import com.example.score.util.DBUtil;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

/**
 * 用户登录校验。
 */
public class UserDao {

    /**
     * 按用户名 + 密码查用户，查不到返回 null。
     * 用 PreparedStatement：即使输入 ' or '1'='1 也只会被当成普通字符串，防 SQL 注入。
     */
    public User login(String username, String password) throws SQLException {
        String sql = "SELECT id, username, password, role, student_no "
                + "FROM `user` WHERE username = ? AND password = ?";
        Connection conn = null;
        PreparedStatement ps = null;
        ResultSet rs = null;
        try {
            conn = DBUtil.getConnection();
            ps = conn.prepareStatement(sql);
            ps.setString(1, username);
            ps.setString(2, password);
            rs = ps.executeQuery();
            if (rs.next()) {
                User u = new User();
                u.setId(rs.getInt("id"));
                u.setUsername(rs.getString("username"));
                u.setPassword(rs.getString("password"));
                u.setRole(rs.getString("role"));
                u.setStudentNo(rs.getString("student_no"));
                return u;
            }
            return null;
        } finally {
            DBUtil.close(rs, ps, conn);
        }
    }
}
