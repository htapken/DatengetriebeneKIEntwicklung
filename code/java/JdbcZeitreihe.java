import java.sql.*;

/** Zeitaggregation per JDBC auf PostgreSQL (Termin 2). Voraussetzung: Datenbank aus den Skripten
 *  uebung/daten/antriebsmonitor_datenbankskripte.zip (postgresql/01 bis 03) und der PostgreSQL-JDBC-Treiber:
 *    java -cp postgresql.jar code/java/JdbcZeitreihe.java
 *  Zugangsdaten über Umgebungsvariablen (nie im Quelltext): PGURL, PGUSER, PGPASSWORD. */
public class JdbcZeitreihe {
    public static void main(String[] args) throws SQLException {
        String url = System.getenv().getOrDefault("PGURL", "jdbc:postgresql://localhost:5432/antrieb");
        String sql = """
            SELECT date_trunc('second', ts) AS sekunde, avg(wert) AS mittel, max(wert) AS spitze
              FROM messwert
             WHERE messreihe_id = ? AND ts >= ? AND ts < ?
             GROUP BY 1 ORDER BY 1
            """;
        try (Connection c = DriverManager.getConnection(url, System.getenv("PGUSER"), System.getenv("PGPASSWORD"));
             PreparedStatement ps = c.prepareStatement(sql)) {          // Parameter binden: kein String-Zusammenbau, keine SQL-Injection
            ps.setInt(1, 2);
            ps.setTimestamp(2, Timestamp.valueOf("2026-03-04 10:00:00"));   // Ortszeit der JVM; bei Abweichung zur UTC-Zeitzone anpassen
            ps.setTimestamp(3, Timestamp.valueOf("2026-03-04 10:00:05"));
            try (ResultSet rs = ps.executeQuery()) {
                int n = 0;
                while (rs.next()) { n++; System.out.printf("%s  mittel=%.3f  spitze=%.3f%n", rs.getTimestamp("sekunde"), rs.getDouble("mittel"), rs.getDouble("spitze")); }
                System.out.println(n + " Zeilen");
            }
        }
    }
}
