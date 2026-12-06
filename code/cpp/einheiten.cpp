// Mapping von Quellspalten auf ein Zielschema und Einheitenumrechnung mit Referenzwerten testen (Termin 4).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall einheiten.cpp -o einheiten && ./einheiten
#include <cassert>
#include <cmath>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>

// >>> snippet
struct Ziel { std::string spalte, einheit; };
const std::map<std::string, Ziel> STROM = {{"I_L1", {"strom_l1", "A"}}, {"I_L2", {"strom_l2", "A"}}};
const std::map<std::string, double> FAKTOR = {{"g>m/s^2", 9.80665}, {"mA>A", 1e-3}};

double umrechnen(double wert, const std::string& von, const std::string& nach) {
    return von == nach ? wert : wert * FAKTOR.at(von + ">" + nach);
}
// <<< snippet

std::map<std::string, double> abbilden(const std::map<std::string, double>& zeile) {
    std::map<std::string, double> ziel;
    for (auto& [spalte, wert] : zeile) {
        auto it = STROM.find(spalte);
        if (it == STROM.end()) throw std::out_of_range("Spalte " + spalte + " fehlt im Mapping");
        ziel[it->second.spalte] = wert;
    }
    return ziel;
}

int main() {
    assert(umrechnen(1.0, "g", "m/s^2") == 9.80665);
    assert(std::fabs(umrechnen(1500, "mA", "A") - 1.5) < 1e-12);
    assert(umrechnen(5.0, "A", "A") == 5.0);
    for (auto& [k, v] : abbilden({{"I_L1", 5.01}, {"I_L2", 4.98}})) std::cout << k << '=' << v << ' ';
    std::cout << '\n';
    bool fehler = false;
    try { abbilden({{"I_L3", 1.0}}); } catch (const std::out_of_range& e) { fehler = true; std::cout << "Erwartete Meldung: " << e.what() << '\n'; }
    assert(fehler);
    std::cout << "Tests bestanden\n";
}
