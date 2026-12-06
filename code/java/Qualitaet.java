import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** Erste Qualitätsprüfung eines Messdatensatzes (Termin 1). Aufruf: java code/java/Qualitaet.java [csv] [fs] */
public class Qualitaet {
    record Kennzahlen(double fehlquote, double duplikate, int luecken, double saettigung) {}

    static Kennzahlen pruefe(double[] zeit, double[] x, double fs, double lo, double hi) {
        int n = x.length, fehl = 0, dup = 0, luecken = 0, sat = 0;
        for (int i = 0; i < n; i++) {
            if (Double.isNaN(x[i])) { fehl++; continue; }
            if (x[i] <= lo || x[i] >= hi) sat++;
        }
        for (int i = 1; i < n; i++) {
            double dt = zeit[i] - zeit[i - 1];
            if (dt == 0) dup++;
            if (dt > 1.5 / fs) luecken++;
        }
        return new Kennzahlen((double) fehl / n, (double) dup / n, luecken, (double) sat / n);
    }

    public static void main(String[] args) throws IOException {
        Path pfad = Path.of(args.length > 0 ? args[0] : "uebung/daten/antrieb_messung.csv");
        double fs = args.length > 1 ? Double.parseDouble(args[1]) : 1000.0;
        List<String> alle = Files.readAllLines(pfad);
        List<String> zeilen = alle.subList(1, alle.size());
        int n = zeilen.size();
        double[] zeit = new double[n], strom = new double[n], vib = new double[n], temp = new double[n];
        for (int i = 0; i < n; i++) {
            String[] f = zeilen.get(i).split(",", -1);
            zeit[i] = Double.parseDouble(f[0]);
            strom[i] = f[1].isEmpty() ? Double.NaN : Double.parseDouble(f[1]);
            vib[i] = f[2].isEmpty() ? Double.NaN : Double.parseDouble(f[2]);   // leere Zelle = Fehlwert
            temp[i] = f[3].isEmpty() ? Double.NaN : Double.parseDouble(f[3]);
        }
        System.out.println("strom_a  " + pruefe(zeit, strom, fs, -20, 20));
        System.out.println("vib_g    " + pruefe(zeit, vib, fs, -10, 10));
        System.out.println("temp_c   " + pruefe(zeit, temp, fs, -40, 150));
    }
}
