import java.util.Arrays;

/** Dynamic Time Warping mit Sakoe-Chiba-Band (Termin 8). Aufruf: java -ea code/java/Dtw.java */
public class Dtw {
    // >>> snippet
    static double dtw(double[] a, double[] b, int band) {
        int n = a.length, m = b.length;
        double[][] d = new double[n + 1][m + 1];
        for (double[] z : d) Arrays.fill(z, Double.POSITIVE_INFINITY);
        d[0][0] = 0;
        for (int i = 1; i <= n; i++)
            for (int j = Math.max(1, i - band); j <= Math.min(m, i + band); j++) {
                double c = Math.abs(a[i - 1] - b[j - 1]);
                d[i][j] = c + Math.min(d[i - 1][j], Math.min(d[i][j - 1], d[i - 1][j - 1]));
            }
        return d[n][m];
    }
    // <<< snippet

    public static void main(String[] args) {
        int n = 120; double[] a = new double[n], b = new double[n]; double starr = 0;
        for (int i = 0; i < n; i++) {
            double t = 2 * Math.PI * i / (n - 1);
            a[i] = Math.sin(t); b[i] = Math.sin(t - 0.4);
            starr += Math.abs(a[i] - b[i]);
        }
        double dd = dtw(a, b, 20);
        System.out.printf("DTW = %.3f   Summe der Beträge (starr) = %.3f%n", dd, starr);
        assert dtw(a, a, 50) == 0.0;
        assert dd < starr : "DTW gleicht die Verschiebung aus";
        System.out.println("Tests bestanden");
    }
}
