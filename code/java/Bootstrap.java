import java.util.*;

/** Bootstrap-Konfidenzintervall des Medians (Termin 6). Aufruf: java -ea code/java/Bootstrap.java */
public class Bootstrap {
    static double median(double[] a) {
        double[] b = a.clone(); Arrays.sort(b);
        int n = b.length;
        return n % 2 == 1 ? b[n / 2] : 0.5 * (b[n / 2 - 1] + b[n / 2]);
    }

    // >>> snippet
    static double[] intervall(double[] x, int wiederholungen, long seed) {
        Random rng = new Random(seed);
        double[] med = new double[wiederholungen], stich = new double[x.length];
        for (int k = 0; k < wiederholungen; k++) {
            for (int i = 0; i < x.length; i++) stich[i] = x[rng.nextInt(x.length)];     // Ziehen mit Zurücklegen
            med[k] = median(stich);
        }
        Arrays.sort(med);
        return new double[]{med[(int) (0.025 * wiederholungen)], med[(int) (0.975 * wiederholungen) - 1]};   // 95-%-Intervall
    }
    // <<< snippet

    public static void main(String[] args) {
        Random r = new Random(1);
        double[] x = new double[40];
        for (int i = 0; i < x.length; i++) x[i] = 0.9 + 0.12 * r.nextGaussian();       // 40 RMS-Werte defekter Fenster (synthetisch)
        double[] ci = intervall(x, 2000, 0);
        System.out.printf("[%.4f, %.4f]%n", ci[0], ci[1]);
        assert ci[0] < median(x) && median(x) < ci[1];
    }
}
