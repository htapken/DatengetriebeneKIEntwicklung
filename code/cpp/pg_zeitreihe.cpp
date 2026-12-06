// Parametrisierte Zeitaggregation auf PostgreSQL mit libpq (Termin 2). Parameter werden gebunden, nie in den SQL-Text geschrieben.
// Voraussetzung: Datenbank aus uebung/daten/antriebsmonitor_datenbankskripte.zip (postgresql/01 bis 03), libpq-dev.
// Übersetzen: g++ -std=c++17 -O2 -Wall pg_zeitreihe.cpp -o pg_zeitreihe -I/usr/include/postgresql -lpq
// Start: PGHOST=localhost PGUSER=... PGPASSWORD=... ./pg_zeitreihe   (Zugangsdaten nie im Quelltext)
#include <libpq-fe.h>
#include <cstdio>
#include <cstdlib>

int main() {
    PGconn* c = PQconnectdb("dbname=antrieb");                   // übrige Angaben liest libpq aus den PG*-Variablen
    if (PQstatus(c) != CONNECTION_OK) { std::fprintf(stderr, "Verbindung fehlgeschlagen: %s", PQerrorMessage(c)); return 1; }
    // >>> snippet
    const char* sql =
        "SELECT date_trunc('second', ts) AS sekunde, avg(wert) AS mittel, max(wert) AS spitze "
        "FROM messwert WHERE messreihe_id = $1 AND ts >= $2 AND ts < $3 GROUP BY 1 ORDER BY 1";
    const char* par[3] = {"2", "2026-03-04 09:00:00+00", "2026-03-04 09:00:05+00"};   // gebundene Parameter
    PGresult* r = PQexecParams(c, sql, 3, nullptr, par, nullptr, nullptr, 0);
    // <<< snippet
    if (PQresultStatus(r) != PGRES_TUPLES_OK) { std::fprintf(stderr, "Abfrage fehlgeschlagen: %s", PQerrorMessage(c)); PQclear(r); PQfinish(c); return 1; }
    for (int i = 0; i < PQntuples(r); i++)
        std::printf("%s  mittel=%.3f  spitze=%.3f\n", PQgetvalue(r, i, 0), std::atof(PQgetvalue(r, i, 1)), std::atof(PQgetvalue(r, i, 2)));
    std::printf("%d Zeilen\n", PQntuples(r));
    PQclear(r); PQfinish(c);
}
