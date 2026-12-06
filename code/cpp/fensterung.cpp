// Fensterung mit Überlappung (Termin 6).
// Übersetzen: g++ -std=c++17 -O2 -Wall fensterung.cpp -o fensterung
// Start (Projektwurzel): ./code/cpp/fensterung [csv]
#include <cassert>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

// >>> snippet
std::vector<std::vector<double>> fenster(const std::vector<double>& x, size_t laenge, size_t schritt) {
    size_t n = (x.size() - laenge) / schritt + 1;
    std::vector<std::vector<double>> w(n);
    for (size_t i = 0; i < n; i++) w[i].assign(x.begin() + i * schritt, x.begin() + i * schritt + laenge);
    return w;                                             // Form (n, laenge)
}
// <<< snippet

int main(int argc, char** argv) {
    std::ifstream in(argc > 1 ? argv[1] : "uebung/daten/lager_signal.csv");
    if (!in) { std::cerr << "Datei nicht gefunden\n"; return 1; }
    std::string zeile; std::getline(in, zeile);
    std::vector<double> x;
    while (std::getline(in, zeile)) x.push_back(std::stod(zeile.substr(zeile.find(',') + 1)));
    auto w = fenster(x, 2048, 1024);                      // 50 % Überlappung
    std::printf("Form: (%zu, %zu) | RMS je Fenster:", w.size(), w[0].size());
    for (auto& f : w) { double q = 0; for (double v : f) q += v * v; std::printf(" %.3f", std::sqrt(q / f.size())); }
    std::printf("\n");
    assert(w.size() == (x.size() - 2048) / 1024 + 1);
    assert(std::equal(w[1].begin(), w[1].begin() + 1024, w[0].begin() + 1024));
}
