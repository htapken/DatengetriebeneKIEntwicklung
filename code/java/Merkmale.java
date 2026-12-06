import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** Zeitmerkmale und Spektrum der gleichgerichteten Schwingung (vereinfachte Hüllkurve), Termin 6.
 *  Aufruf: java code/java/Merkmale.java [csv] */
public class Merkmale {
    public static void main(String[] args) throws IOException {
        Path pfad = Path.of(args.length > 0 ? args[0] : "uebung/daten/lager_signal.csv");
        List<String> z = Files.readAllLines(pfad);
        int n = z.size() - 1;
        double fs = 12_800, x[] = new double[n];
        for (int i = 0; i < n; i++) x[i] = Double.parseDouble(z.get(i + 1).split(",")[1]);

        double mean = Arrays.stream(x).average().orElse(0), q = 0, max = 0, m4 = 0, var = 0;
        for (double v : x) { q += v * v; max = Math.max(max, Math.abs(v)); var += (v - mean) * (v - mean); m4 += Math.pow(v - mean, 4); }
        double rms = Math.sqrt(q / n);
        System.out.printf("rms=%.3f crest=%.2f kurtosis=%.3f%n", rms, max / rms, (m4 / n) / Math.pow(var / n, 2));

        // Hochpass durch Abzug eines gleitenden Mittels (5 ms), danach Betrag: einfache Hüllkurve ohne Hilbert-Transformation
        int w = 64;
        double[] h = new double[n];
        for (int i = 0; i < n; i++) {
            int a = Math.max(0, i - w / 2), b = Math.min(n - 1, i + w / 2);
            double s = 0; for (int j = a; j <= b; j++) s += x[j];
            h[i] = Math.abs(x[i] - s / (b - a + 1));
        }
        double hm = Arrays.stream(h).average().orElse(0);
        double besteA = 0, besteF = 0;
        for (double f = 30; f <= 400; f += 1) {                // DFT nur an den interessierenden Frequenzen
            double re = 0, im = 0;
            for (int i = 0; i < n; i++) { double ph = 2 * Math.PI * f * i / fs; re += (h[i] - hm) * Math.cos(ph); im -= (h[i] - hm) * Math.sin(ph); }
            double amp = Math.hypot(re, im) / n;
            if (amp > besteA) { besteA = amp; besteF = f; }
        }
        System.out.printf("Hüllkurve: stärkste Linie bei %.0f Hz (erwartet: 87 Hz oder ein Vielfaches)%n", besteF);
    }
}
