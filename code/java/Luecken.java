/** Lücken in Zeitstempeln zählen, mit Tests als Leitplanke (Termin 11). Aufruf: java -ea code/java/Luecken.java */
public class Luecken {
    static int zaehleLuecken(double[] zeit, double fs) {
        if (zeit.length < 2) return 0;
        int n = 0;
        for (int i = 1; i < zeit.length; i++) {
            double dt = zeit[i] - zeit[i - 1];
            if (dt <= 0) throw new IllegalArgumentException("Zeitstempel müssen streng monoton wachsen");
            if (dt > 1.5 / fs) n++;                       // Schwelle 1,5 Perioden, nicht 1: sonst Rundungsrauschen
        }
        return n;
    }

    public static void main(String[] args) {
        double[] t = new double[1000];
        for (int i = 0; i < t.length; i++) t[i] = i / 1000.0;
        assert zaehleLuecken(t, 1000) == 0;
        double[] mitLuecke = java.util.stream.DoubleStream.of(t).filter(v -> Math.round(v * 1000) != 100 && Math.round(v * 1000) != 500).toArray();
        assert zaehleLuecken(mitLuecke, 1000) == 2;
        boolean fehler = false;
        try { zaehleLuecken(new double[]{0, 0.001, 0.001}, 1000); } catch (IllegalArgumentException e) { fehler = true; }
        assert fehler : "Duplikat muss abgelehnt werden";
        assert zaehleLuecken(new double[0], 1000) == 0;
        System.out.println("Alle Tests bestanden");
    }
}
