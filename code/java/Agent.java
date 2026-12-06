import java.util.*;
import java.util.function.Function;

/** Minimale Agentenschleife mit Werkzeugen (Termin 9). Das Modell ist austauschbar; offline läuft ein Regelmodell.
 *  Aufruf: java -ea code/java/Agent.java */
public class Agent {
    // Entscheidung des Modells: entweder Werkzeugaufruf oder Antwort (sealed + records: Java 17+)
    sealed interface Entscheidung permits Aufruf, Antwort {}
    record Aufruf(String werkzeug, Map<String, Object> args) implements Entscheidung {}
    record Antwort(String text) implements Entscheidung {}
    record Eintrag(String rolle, Object inhalt) {}

    interface Modell { Entscheidung entscheide(List<Eintrag> verlauf); }

    /** Werkzeuge: kleine, nur lesende Funktionen mit Allowlist. */
    static final Map<String, Function<Map<String, Object>, Object>> WERKZEUGE = Map.of(
        "rms", a -> {
            double[] w = (double[]) a.get("werte"); double s = 0;
            for (double v : w) s += v * v;
            return Math.sqrt(s / w.length);
        },
        "pruefe_grenzwert", a -> (Double) a.get("wert") > (Double) a.get("grenze"));

    static List<Eintrag> agent(String aufgabe, Modell modell, int maxSchritte) {
        List<Eintrag> verlauf = new ArrayList<>(List.of(new Eintrag("aufgabe", aufgabe)));
        for (int schritt = 1; schritt <= maxSchritte; schritt++) {      // harte Obergrenze
            switch (modell.entscheide(verlauf)) {
                case Antwort a -> { verlauf.add(new Eintrag("antwort", a.text())); return verlauf; }
                case Aufruf c -> {
                    var f = WERKZEUGE.get(c.werkzeug());
                    if (f == null) { verlauf.add(new Eintrag("fehler", "Werkzeug nicht erlaubt: " + c.werkzeug())); continue; }
                    try { verlauf.add(new Eintrag("beobachtung", f.apply(c.args()))); }
                    catch (RuntimeException e) { verlauf.add(new Eintrag("beobachtung", "Fehler: " + e.getMessage())); }
                }
            }
        }
        verlauf.add(new Eintrag("abbruch", "maxSchritte erreicht"));
        return verlauf;
    }

    /** Regelmodell: stellt die Entscheidungen eines LLM nach (Kennzahl berechnen, Grenzwert prüfen, antworten). */
    static class RegelModell implements Modell {
        public Entscheidung entscheide(List<Eintrag> v) {
            long b = v.stream().filter(e -> e.rolle().equals("beobachtung")).count();
            if (b == 0) return new Aufruf("rms", Map.of("werte", new double[]{4.9, 5.1, 5.0, 5.2}));
            if (b == 1) return new Aufruf("pruefe_grenzwert", Map.of("wert", v.get(v.size() - 1).inhalt(), "grenze", 6.0));
            return new Antwort("Grenzwert " + ((Boolean) v.get(v.size() - 1).inhalt() ? "überschritten" : "eingehalten"));
        }
    }

    public static void main(String[] args) {
        var lauf = agent("Ist der Motorstrom im Grenzwert?", new RegelModell(), 8);
        lauf.forEach(e -> System.out.println(e.rolle() + " " + e.inhalt()));
        assert lauf.get(lauf.size() - 1).rolle().equals("antwort");
        var endlos = agent("x", v -> new Aufruf("rms", Map.of("werte", new double[]{1})), 3);
        assert endlos.get(endlos.size() - 1).rolle().equals("abbruch") : "Obergrenze muss die Schleife stoppen";
        var boese = agent("x", v -> v.size() < 2 ? new Aufruf("loesche_alles", Map.of()) : new Antwort("ok"), 3);
        assert boese.stream().anyMatch(e -> e.rolle().equals("fehler")) : "Unbekannte Werkzeuge dürfen nie laufen";
        System.out.println("Tests bestanden");
    }
}
