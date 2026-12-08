import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.Statement;
import java.util.Properties;

/**
 * 建库脚本执行器。
 * 本机 mysql 命令行客户端缺少 OpenSSL DLL 起不来，所以用 JDBC 执行 schema.sql。
 * 连接信息从 src/main/resources/db.properties 读取（该文件不进 Git）。
 *
 * 用法（在项目根目录执行）：
 *   java -cp <mysql-connector-j.jar> tools/InitDb.java sql/schema.sql
 */
public class InitDb {

    public static void main(String[] args) throws Exception {
        Path propsFile = Path.of("src/main/resources/db.properties");
        Properties props = new Properties();
        try (InputStreamReader reader = new InputStreamReader(
                Files.newInputStream(propsFile), StandardCharsets.UTF_8)) {
            props.load(reader);
        }

        // 连接时先不指定库，脚本里自己 CREATE DATABASE / USE
        String url = "jdbc:mysql://localhost:3306/"
                + "?useSSL=false&serverTimezone=Asia/Shanghai&characterEncoding=utf8&allowPublicKeyRetrieval=true";

        Path file = Path.of(args.length > 0 ? args[0] : "sql/schema.sql");
        String content = Files.readString(file, StandardCharsets.UTF_8);

        StringBuilder cleaned = new StringBuilder();
        for (String line : content.split("\n")) {
            if (line.trim().startsWith("--")) {
                continue;
            }
            cleaned.append(line).append('\n');
        }

        try (Connection conn = DriverManager.getConnection(
                url, props.getProperty("db.username"), props.getProperty("db.password"))) {
            for (String raw : cleaned.toString().split(";")) {
                String sql = raw.trim();
                if (sql.isEmpty()) {
                    continue;
                }
                try (Statement st = conn.createStatement()) {
                    st.execute(sql);
                }
            }
            System.out.println("schema executed OK");

            try (Statement st = conn.createStatement();
                 ResultSet rs = st.executeQuery(
                         "SELECT (SELECT COUNT(*) FROM score_db.student),"
                                 + " (SELECT COUNT(*) FROM score_db.`user`),"
                                 + " (SELECT COUNT(*) FROM score_db.score),"
                                 + " (SELECT ROUND(AVG(score),2) FROM score_db.score WHERE course_name='Java程序设计')")) {
                if (rs.next()) {
                    System.out.println("students=" + rs.getInt(1)
                            + " users=" + rs.getInt(2)
                            + " scores=" + rs.getInt(3)
                            + " javaAvg=" + rs.getDouble(4));
                }
            }
        }
    }
}
