import java.util.Random;

/** Zeitversatz zweier Messgeräte per Kreuzkorrelation bestimmen (Termin 4). Aufruf: java -ea code/java/Zeitversatz.java */
public class Zeitversatz {
    static double[] signal(int n, double fs) {
        double[] s = new double[n];
        for (int i = 0; i < n; i++) {
            double t = i / fs;
            s[i] = Math.sin(2 * Math.PI * 5 * t) * Math.exp(-t) + 0.3 * Math.sin(2 * Math.PI * 23 * t + 1) + (t > 1.2 ? 0.8 : 0);
        }
        return s;
    }

    static double[] standardisiere(double[] x) {
        double m = 0, v = 0;
        for (double d : x) m += d;
        m /= x.length;
        for (double d : x) v += (d - m) * (d - m);
        double s = Math.sqrt(v / x.length);
        double[] z = new double[x.length];
        for (int i = 0; i < x.length; i++) z[i] = (x[i] - m) / s;
        return z;
    }

    // >>> snippet
    /** Versatz in Abtastwerten: Maximum der Kreuzkorrelation c[lag] = Σ a[i+lag]·b[i] (lag < 0: b liegt hinter a). */
    static int versatz(double[] a, double[] b, int maxLag) {
        int best = 0; double bestC = Double.NEGATIVE_INFINITY;
        for (int lag = -maxLag; lag <= maxLag; lag++) {
            double c = 0;
            for (int i = 0; i < b.length; i++) { int j = i + lag; if (j >= 0 && j < a.length) c += a[j] * b[i]; }
            if (c > bestC) { bestC = c; best = lag; }
        }
        return best;
    }
    // <<< snippet

    public static void main(String[] args) {
        double fs = 1000; int n = 2000, verschiebung = 37;
        Random r = new Random(4);
        double[] s = signal(n, fs), a = new double[n], b = new double[n];
        for (int i = 0; i < n; i++) {
            a[i] = s[i] + 0.05 * r.nextGaussian();
            b[i] = s[(i - verschiebung + n) % n] + 0.05 * r.nextGaussian();     // zyklisch verschoben wie np.roll
        }
        int lag = versatz(standardisiere(a), standardisiere(b), 200);
        System.out.println("Versatz in Sekunden: " + lag / fs);
        assert lag == -verschiebung : "Vorzeichen: lag < 0 heißt, b liegt hinter a";
    }
}
