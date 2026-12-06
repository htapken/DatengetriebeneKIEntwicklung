// Lücken in Zeitstempeln zählen, mit Tests als Leitplanke (Termin 11).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall luecken.cpp -o luecken && ./luecken
#include <cassert>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <vector>

// >>> luecken
int zaehleLuecken(const std::vector<double>& zeit, double fs) {
    if (zeit.size() < 2) return 0;
    int n = 0;
    for (size_t i = 1; i < zeit.size(); i++) {
        double dt = zeit[i] - zeit[i - 1];
        if (dt <= 0) throw std::invalid_argument("Zeitstempel müssen streng monoton wachsen");
        if (dt > 1.5 / fs) n++;                         // Schwelle 1,5 Perioden, nicht 1: sonst Rundungsrauschen
    }
    return n;
}
// <<< luecken

int main() {
    std::vector<double> t(1000);
    for (int i = 0; i < 1000; i++) t[i] = i / 1000.0;
    assert(zaehleLuecken(t, 1000) == 0);
    std::vector<double> mitLuecke;
    for (double v : t) { long k = std::lround(v * 1000); if (k != 100 && k != 500) mitLuecke.push_back(v); }
    assert(zaehleLuecken(mitLuecke, 1000) == 2);
    bool fehler = false;
    try { zaehleLuecken({0, 0.001, 0.001}, 1000); } catch (const std::invalid_argument&) { fehler = true; }
    assert(fehler && "Duplikat muss abgelehnt werden");
    assert(zaehleLuecken({}, 1000) == 0);
    std::cout << "Alle Tests bestanden\n";
}
