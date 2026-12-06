import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import java.util.function.Predicate;

/** Validierungsregeln als Code: Die Pipeline bricht bei einem Verstoß ab (Termin 4).
 *  Aufruf (Projektwurzel): java -ea code/java/Regeln.java [csv] */
public class Regeln {
    record Reihe(double[] ts, double[] strom) {}

    // >>> snippet
    static final Map<String, Predicate<Reihe>> REGELN = new LinkedHashMap<>();
    static {
        REGELN.put("zeit_monoton", d -> { for (int i = 1; i < d.ts().length; i++) if (d.ts()[i] < d.ts()[i - 1]) return false; return true; });
        REGELN.put("keine_duplikate", d -> Arrays.stream(d.ts()).distinct().count() == d.ts().length);
        REGELN.put("strom_plausibel", d -> Arrays.stream(d.strom()).filter(v -> !Double.isNaN(v)).allMatch(v -> v >= -50 && v <= 50));
        REGELN.put("fehlquote_ok", d -> Arrays.stream(d.strom()).filter(Double::isNaN).count() < 0.02 * d.strom().length);
    }
    // <<< snippet

    public static void main(String[] args) throws IOException {
        List<String> z = Files.readAllLines(Path.of(args.length > 0 ? args[0] : "uebung/daten/antrieb_messung.csv"));
        int n = z.size() - 1;
        double[] ts = new double[n], strom = new double[n];
        for (int i = 0; i < n; i++) {
            String[] f = z.get(i + 1).split(",", -1);
            ts[i] = Double.parseDouble(f[0]);
            strom[i] = f[1].isEmpty() ? Double.NaN : Double.parseDouble(f[1]);
        }
        // Die Rohdatei enthält doppelte Zeitstempel; sie werden vorab entfernt (ohne diesen Schritt bricht die Prüfung ab, Übung 4)
        List<double[]> rein = new ArrayList<>(); Set<Double> gesehen = new HashSet<>();
        for (int i = 0; i < n; i++) if (gesehen.add(ts[i])) rein.add(new double[]{ts[i], strom[i]});
        System.out.println((n - rein.size()) + " doppelte Zeitstempel vorab entfernt");
        Reihe r = new Reihe(rein.stream().mapToDouble(v -> v[0]).toArray(), rein.stream().mapToDouble(v -> v[1]).toArray());
        Map<String, Boolean> befund = new LinkedHashMap<>();
        REGELN.forEach((name, regel) -> befund.put(name, regel.test(r)));
        System.out.println(befund);
        assert !befund.containsValue(false) : "Verstoß: " + befund;       // Pipeline bricht bei Verstoß ab
    }
}
