/** Aliasing im Experiment: Ein 7-kHz-Signal bei 10 kHz Abtastrate erscheint bei 3 kHz (Termin 1).
 *  Aufruf: java -ea code/java/Aliasing.java */
public class Aliasing {
    public static void main(String[] args) {
        // >>> snippet
        int fs = 10_000, n = fs;                          // eine Sekunde, Auflösung 1 Hz
        double[] x = new double[n];
        for (int i = 0; i < n; i++) x[i] = Math.sin(2 * Math.PI * 7000.0 * i / fs);
        int bestK = 0; double bestA = 0;
        for (int k = 0; k <= n / 2; k++) {                // DFT-Betrag pro Frequenzlinie k (= k Hz)
            double re = 0, im = 0;
            for (int i = 0; i < n; i++) { double ph = 2 * Math.PI * k * i / n; re += x[i] * Math.cos(ph); im -= x[i] * Math.sin(ph); }
            double a = Math.hypot(re, im);
            if (a > bestA) { bestA = a; bestK = k; }
        }
        System.out.println(bestK);                        // 3000: Alias-Frequenz
        // <<< snippet
        assert bestK == 3000 : "Alias-Frequenz muss 3000 Hz sein";
    }
}
