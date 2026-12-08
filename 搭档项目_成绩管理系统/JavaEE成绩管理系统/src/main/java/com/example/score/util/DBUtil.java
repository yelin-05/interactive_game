package com.example.score.util;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.Properties;

/**
 * JDBC 工具类：
 * 1. 从 classpath 下的 db.properties 读取驱动、URL、账号密码（不把密码写死在代码里）
 * 2. getConnection() 获取连接
 * 3. close(...) 按 ResultSet -> Statement -> Connection 的顺序释放资源
 */
public class DBUtil {

    private static final String URL;
    private static final String USERNAME;
    private static final String PASSWORD;

    static {
        Properties props = new Properties();
        try (InputStream in = DBUtil.class.getClassLoader().getResourceAsStream("db.properties")) {
            if (in == null) {
                throw new IllegalStateException("类路径下找不到 db.properties，请参考 db.properties.example 创建");
            }
            props.load(new InputStreamReader(in, StandardCharsets.UTF_8));
            Class.forName(props.getProperty("db.driver"));
        } catch (Exception e) {
            // 配置或驱动有问题，后面所有数据库操作都没有意义，直接让类初始化失败
            throw new ExceptionInInitializerError("数据库配置加载失败: " + e.getMessage());
        }
        URL = props.getProperty("db.url");
        USERNAME = props.getProperty("db.username");
        PASSWORD = props.getProperty("db.password");
    }

    private DBUtil() {
    }

    /**
     * 获取数据库连接，调用方负责关闭。
     */
    public static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(URL, USERNAME, PASSWORD);
    }

    /**
     * 关闭资源。ResultSet 和 Statement 允许为 null（比如只执行 insert 时没有结果集）。
     * 先关结果集，再关语句，最后关连接。
     */
    public static void close(ResultSet rs, Statement stmt, Connection conn) {
        if (rs != null) {
            try {
                rs.close();
            } catch (SQLException e) {
                e.printStackTrace();
            }
        }
        if (stmt != null) {
            try {
                stmt.close();
            } catch (SQLException e) {
                e.printStackTrace();
            }
        }
        if (conn != null) {
            try {
                conn.close();
            } catch (SQLException e) {
                e.printStackTrace();
            }
        }
    }

    /**
     * 没有结果集时的重载（insert / update / delete 用这个）。
     */
    public static void close(Statement stmt, Connection conn) {
        close(null, stmt, conn);
    }
}
