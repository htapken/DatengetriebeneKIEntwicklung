import java.util.*;

/** Mapping von Quellspalten auf ein Zielschema und Einheitenumrechnung mit Referenzwerten testen (Termin 4).
 *  Aufruf: java -ea code/java/Einheiten.java */
public class Einheiten {
    // >>> snippet
    record Ziel(String spalte, String einheit) {}
    static final Map<String, Ziel> STROM = Map.of("I_L1", new Ziel("strom_l1", "A"), "I_L2", new Ziel("strom_l2", "A"));
    static final Map<String, Double> FAKTOR = Map.of("g>m/s^2", 9.80665, "mA>A", 1e-3);

    static double umrechnen(double wert, String von, String nach) {
        return von.equals(nach) ? wert : wert * FAKTOR.get(von + ">" + nach);
    }
    // <<< snippet

    static Map<String, Double> abbilden(Map<String, Double> zeile) {
        Map<String, Double> ziel = new TreeMap<>();
        for (var e : zeile.entrySet()) {
            Ziel z = STROM.get(e.getKey());
            if (z == null) throw new NoSuchElementException("Spalte " + e.getKey() + " fehlt im Mapping");
            ziel.put(z.spalte(), e.getValue());
        }
        return ziel;
    }

    public static void main(String[] args) {
        assert umrechnen(1.0, "g", "m/s^2") == 9.80665;
        assert Math.abs(umrechnen(1500, "mA", "A") - 1.5) < 1e-12;
        assert umrechnen(5.0, "A", "A") == 5.0;
        System.out.println(abbilden(Map.of("I_L1", 5.01, "I_L2", 4.98)));
        boolean fehler = false;
        try { abbilden(Map.of("I_L3", 1.0)); } catch (NoSuchElementException e) { fehler = true; System.out.println("Erwartete Meldung: " + e.getMessage()); }
        assert fehler;
        System.out.println("Tests bestanden");
    }
}
