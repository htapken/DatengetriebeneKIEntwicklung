// Erste Qualitätsprüfung eines Messdatensatzes (Termin 1).
// Übersetzen: g++ -std=c++17 -O2 -Wall qualitaet.cpp -o qualitaet
// Start (Projektwurzel): ./code/cpp/qualitaet [csv] [fs]
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

struct Kennzahlen { double fehlquote, duplikate; int luecken; double saettigung; };

// >>> pruefe
Kennzahlen pruefe(const std::vector<double>& zeit, const std::vector<double>& x, double fs, double lo, double hi) {
    int n = (int)x.size(), fehl = 0, dup = 0, luecken = 0, sat = 0;
    for (int i = 0; i < n; i++) {
        if (std::isnan(x[i])) { fehl++; continue; }
        if (x[i] <= lo || x[i] >= hi) sat++;
    }
    for (int i = 1; i < n; i++) {
        double dt = zeit[i] - zeit[i - 1];
        if (dt == 0) dup++;
        if (dt > 1.5 / fs) luecken++;
    }
    return {(double)fehl / n, (double)dup / n, luecken, (double)sat / n};
}
// <<< pruefe

static double zahl(const std::string& s) { return s.empty() ? NAN : std::stod(s); }   // leere Zelle = Fehlwert

int main(int argc, char** argv) {
    std::string pfad = argc > 1 ? argv[1] : "uebung/daten/antrieb_messung.csv";
    double fs = argc > 2 ? std::stod(argv[2]) : 1000.0;
    std::ifstream in(pfad);
    if (!in) { std::cerr << "Datei nicht gefunden: " << pfad << "\n"; return 1; }
    std::string zeile;
    std::getline(in, zeile);                            // Kopfzeile
    std::vector<double> zeit, strom, vib, temp;
    while (std::getline(in, zeile)) {
        std::stringstream ss(zeile);
        std::string f[4];
        for (auto& s : f) std::getline(ss, s, ',');
        zeit.push_back(std::stod(f[0])); strom.push_back(zahl(f[1])); vib.push_back(zahl(f[2])); temp.push_back(zahl(f[3]));
    }
    struct { const char* name; const std::vector<double>* x; double lo, hi; } kanaele[] = {
        {"strom_a", &strom, -20, 20}, {"vib_g", &vib, -10, 10}, {"temp_c", &temp, -40, 150}};
    for (auto& k : kanaele) {
        Kennzahlen z = pruefe(zeit, *k.x, fs, k.lo, k.hi);
        std::printf("%-8s fehlquote=%.4f  duplikate=%.4f  luecken=%d  saettigung=%.4f\n", k.name, z.fehlquote, z.duplikate, z.luecken, z.saettigung);
    }
}
