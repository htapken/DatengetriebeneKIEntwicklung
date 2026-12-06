import java.util.*;
import java.util.function.BiFunction;

/** Evaluationsprotokoll: Rolling Origin und MASE (Termin 9). Aufruf: java -ea code/java/RollingMase.java */
public class RollingMase {
    // >>> snippet
    static double mase(double[] yTrue, double[] yPred, double[] yTrain, int m) {
        double skala = 0, fehler = 0;
        for (int i = m; i < yTrain.length; i++) skala += Math.abs(yTrain[i] - yTrain[i - m]);
        skala /= (yTrain.length - m);                                   // Naive-Fehler
        for (int i = 0; i < yTrue.length; i++) fehler += Math.abs(yTrue[i] - yPred[i]);
        return fehler / yTrue.length / skala;
    }

    static double rollingOrigin(double[] y, int h, int nFolds, BiFunction<double[], Integer, double[]> prognose) {
        double summe = 0;
        for (int k = nFolds; k >= 1; k--) {
            int cut = y.length - k * h;
            double[] vergangenheit = Arrays.copyOfRange(y, 0, cut);     // nur Vergangenheit sichtbar
            summe += mase(Arrays.copyOfRange(y, cut, cut + h), prognose.apply(vergangenheit, h), vergangenheit, 1);
        }
        return summe / nFolds;
    }
    // <<< snippet

    public static void main(String[] args) {
        Random r = new Random(9);
        double[] last = new double[24 * 40];
        for (int t = 0; t < last.length; t++) last[t] = 50 + 10 * Math.sin(2 * Math.PI * t / 24) + r.nextGaussian();
        double mNaiv = rollingOrigin(last, 24, 10, (v, h) -> { double[] p = new double[h]; Arrays.fill(p, v[v.length - 1]); return p; });
        double mSaison = rollingOrigin(last, 24, 10, (v, h) -> { double[] p = new double[h]; for (int i = 0; i < h; i++) p[i] = v[v.length - 24 + i % 24]; return p; });
        System.out.printf("MASE naiv = %.3f   MASE saisonnaiv = %.3f%n", mNaiv, mSaison);
        assert mSaison < mNaiv : "Bei starkem Tagesgang schlägt die saisonnaive Prognose die naive";
    }
}
