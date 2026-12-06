import java.util.*;

/** Hampel-Filter: gleitender Median und MAD (Termin 4). Aufruf: java -ea code/java/Hampel.java */
public class Hampel {
    static double median(double[] a, int n) {
        double[] b = Arrays.copyOf(a, n);
        Arrays.sort(b);
        return n % 2 == 1 ? b[n / 2] : 0.5 * (b[n / 2 - 1] + b[n / 2]);
    }

    /** true = Ausreißer. fenster ungerade; Fehlwerte (NaN) werden übersprungen. */
    static boolean[] hampel(double[] x, int fenster, double schwelle) {
        int n = x.length, h = fenster / 2;
        boolean[] maske = new boolean[n];
        double[] w = new double[fenster], abw = new double[fenster];
        for (int i = 0; i < n; i++) {
            if (Double.isNaN(x[i])) continue;
            int k = 0;
            for (int j = Math.max(0, i - h); j <= Math.min(n - 1, i + h); j++) if (!Double.isNaN(x[j])) w[k++] = x[j];
            double med = median(w, k);
            for (int j = 0; j < k; j++) abw[j] = Math.abs(w[j] - med);
            double mad = 1.4826 * median(abw, k);
            maske[i] = mad > 0 && Math.abs(x[i] - med) > schwelle * mad;
        }
        return maske;
    }

    public static void main(String[] args) {
        Random r = new Random(1);
        double[] s = new double[500];
        for (int i = 0; i < s.length; i++) s[i] = Math.sin(i * 20.0 / 499) + 0.05 * r.nextGaussian();
        s[50] += 3; s[200] += 3; s[333] += 3;
        boolean[] m = hampel(s, 21, 6.0);
        List<Integer> treffer = new ArrayList<>();
        for (int i = 0; i < m.length; i++) if (m[i]) treffer.add(i);
        System.out.println("Ausreißer bei Index: " + treffer);
        assert treffer.equals(List.of(50, 200, 333)) : "Erwartet 50, 200, 333";
        assert !hampel(new double[100], 21, 6.0)[10] : "Konstantes Signal darf nichts melden";
        System.out.println("Tests bestanden");
    }
}
