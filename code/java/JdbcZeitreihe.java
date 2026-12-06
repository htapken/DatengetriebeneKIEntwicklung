import java.sql.*;

/** Zeitaggregation per JDBC (Termin 2). Benötigt den PostgreSQL-JDBC-Treiber im Klassenpfad:
 *    java -cp postgresql.jar code/java/JdbcZeitreihe.java
 *  Zugangsdaten über Umgebungsvariablen (nie im Quelltext): PGURL, PGUSER, PGPASSWORD. */
public class JdbcZeitreihe {
    public static void main(String[] args) throws SQLException {
        String url = System.getenv().getOrDefault("PGURL", "jdbc:postgresql://localhost:5432/antrieb");
        String sql = """
            SELECT date_trunc('minute', zeit) AS minute, avg(wert) AS mittel, max(wert) AS spitze
              FROM messwert
             WHERE sensor_id = ? AND zeit >= ? AND zeit < ?
             GROUP BY 1 ORDER BY 1
            """;
        try (Connection c = DriverManager.getConnection(url, System.getenv("PGUSER"), System.getenv("PGPASSWORD"));
             PreparedStatement ps = c.prepareStatement(sql)) {          // Parameter binden: kein String-Zusammenbau, keine SQL-Injection
            ps.setInt(1, 1);
            ps.setTimestamp(2, Timestamp.valueOf("2026-01-01 00:00:00"));
            ps.setTimestamp(3, Timestamp.valueOf("2026-01-01 01:00:00"));
            try (ResultSet rs = ps.executeQuery()) {
                while (rs.next()) System.out.printf("%s  mittel=%.3f  spitze=%.3f%n", rs.getTimestamp("minute"), rs.getDouble("mittel"), rs.getDouble("spitze"));
            }
        }
    }
}
