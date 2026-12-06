import java.util.Random;

/** int8-Quantisierung von Hand (Termin 10). Aufruf: java -ea code/java/Quantisierung.java */
public class Quantisierung {
    record Quant(byte[] q, float skala) {}

    static Quant quantisiere(float[] w) {
        float max = 0;
        for (float v : w) max = Math.max(max, Math.abs(v));
        float s = max / 127f;
        byte[] q = new byte[w.length];
        for (int i = 0; i < w.length; i++) q[i] = (byte) Math.max(-127, Math.min(127, Math.round(w[i] / s)));
        return new Quant(q, s);
    }

    public static void main(String[] args) {
        Random r = new Random(3);
        float[] w = new float[64 * 32];
        for (int i = 0; i < w.length; i++) w[i] = (float) (0.2 * r.nextGaussian());
        Quant qt = quantisiere(w);
        float maxFehler = 0;
        for (int i = 0; i < w.length; i++) maxFehler = Math.max(maxFehler, Math.abs(w[i] - qt.q()[i] * qt.skala()));
        System.out.printf("Skala %.5f; Speicher %d B -> %d B; max. Fehler %.5f (<= s/2 = %.5f)%n",
                qt.skala(), w.length * 4, qt.q().length, maxFehler, qt.skala() / 2);
        assert maxFehler <= qt.skala() / 2 + 1e-6f : "Rundungsfehler darf s/2 nicht überschreiten";
    }
}
