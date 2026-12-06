-- Referenzschema AntriebsMonitor (PostgreSQL), Termin 2
CREATE TABLE antrieb (
  antrieb_id      SERIAL PRIMARY KEY,
  typ             TEXT NOT NULL,
  nennleistung_kw NUMERIC(6,2) CHECK (nennleistung_kw > 0)
);

CREATE TABLE sensor (
  sensor_id     SERIAL PRIMARY KEY,
  antrieb_id    INT  NOT NULL REFERENCES antrieb,
  messgroesse   TEXT NOT NULL,      -- z. B. vibration_x, strom_l1
  einheit       TEXT NOT NULL,      -- z. B. m/s^2, A
  abtastrate_hz NUMERIC NOT NULL CHECK (abtastrate_hz > 0)
);

CREATE TABLE messreihe (
  messreihe_id SERIAL PRIMARY KEY,
  sensor_id    INT NOT NULL REFERENCES sensor,
  start_ts     TIMESTAMPTZ NOT NULL,
  drehzahl_rpm INT,
  last_nm      NUMERIC,
  zustand      TEXT            -- Label, z. B. gesund, lagerschaden
);

CREATE TABLE messwert (
  messreihe_id INT NOT NULL REFERENCES messreihe,
  ts           TIMESTAMPTZ NOT NULL,
  wert         DOUBLE PRECISION NOT NULL,
  PRIMARY KEY (messreihe_id, ts)
);
