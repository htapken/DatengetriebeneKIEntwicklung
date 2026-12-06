import java.io.IOException;
import java.nio.file.*;
import java.util.*;

/** Fensterung mit Überlappung (Termin 6). Aufruf (Projektwurzel): java -ea code/java/Fensterung.java [csv] */
public class Fensterung {
    // >>> snippet
    static double[][] fenster(double[] x, int laenge, int schritt) {
        int n = (x.length - laenge) / schritt + 1;
        double[][] w = new double[n][];
        for (int i = 0; i < n; i++) w[i] = Arrays.copyOfRange(x, i * schritt, i * schritt + laenge);
        return w;                                         // Form (n, laenge)
    }
    // <<< snippet

    public static void main(String[] args) throws IOException {
        List<String> z = Files.readAllLines(Path.of(args.length > 0 ? args[0] : "uebung/daten/lager_signal.csv"));
        double[] x = z.stream().skip(1).mapToDouble(s -> Double.parseDouble(s.split(",")[1])).toArray();
        double[][] w = fenster(x, 2048, 1024);            // 50 % Überlappung
        System.out.print("Form: (" + w.length + ", " + w[0].length + ") | RMS je Fenster:");
        for (double[] f : w) System.out.printf(" %.3f", Math.sqrt(Arrays.stream(f).map(v -> v * v).average().orElse(0)));
        System.out.println();
        assert w.length == (x.length - 2048) / 1024 + 1;
        assert Arrays.equals(Arrays.copyOfRange(w[1], 0, 1024), Arrays.copyOfRange(w[0], 1024, 2048));
    }
}
