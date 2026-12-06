// Zeitmerkmale und Spektrum der gleichgerichteten Schwingung (vereinfachte Hüllkurve), Termin 6.
// Übersetzen: g++ -std=c++17 -O2 -Wall merkmale.cpp -o merkmale
// Start (Projektwurzel): ./code/cpp/merkmale [csv]
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    std::string pfad = argc > 1 ? argv[1] : "uebung/daten/lager_signal.csv";
    std::ifstream in(pfad);
    if (!in) { std::cerr << "Datei nicht gefunden: " << pfad << "\n"; return 1; }
    std::string zeile; std::getline(in, zeile);
    std::vector<double> x;
    while (std::getline(in, zeile)) x.push_back(std::stod(zeile.substr(zeile.find(',') + 1)));
    const int n = (int)x.size();
    const double fs = 12800, PI = std::acos(-1.0);

    // >>> merkmale
    double mean = std::accumulate(x.begin(), x.end(), 0.0) / n, q = 0, max = 0, m4 = 0, var = 0;
    for (double v : x) {
        q += v * v; max = std::max(max, std::fabs(v));
        var += (v - mean) * (v - mean); m4 += std::pow(v - mean, 4);
    }
    double rms = std::sqrt(q / n);
    std::printf("rms=%.3f crest=%.2f kurtosis=%.3f\n", rms, max / rms, (m4 / n) / std::pow(var / n, 2));
    // <<< merkmale

    // Hochpass durch Abzug eines gleitenden Mittels (5 ms), danach Betrag: einfache Hüllkurve ohne Hilbert-Transformation
    int w = 64;
    std::vector<double> h(n);
    for (int i = 0; i < n; i++) {
        int a = std::max(0, i - w / 2), b = std::min(n - 1, i + w / 2);
        double s = 0; for (int j = a; j <= b; j++) s += x[j];
        h[i] = std::fabs(x[i] - s / (b - a + 1));
    }
    double hm = std::accumulate(h.begin(), h.end(), 0.0) / n, besteA = 0, besteF = 0;
    for (double f = 30; f <= 400; f += 1) {             // DFT nur an den interessierenden Frequenzen
        double re = 0, im = 0;
        for (int i = 0; i < n; i++) { double ph = 2 * PI * f * i / fs; re += (h[i] - hm) * std::cos(ph); im -= (h[i] - hm) * std::sin(ph); }
        double amp = std::hypot(re, im) / n;
        if (amp > besteA) { besteA = amp; besteF = f; }
    }
    std::printf("Hüllkurve: stärkste Linie bei %.0f Hz (erwartet: 87 Hz oder ein Vielfaches)\n", besteF);
}
