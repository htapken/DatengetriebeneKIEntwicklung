// int8-Quantisierung von Hand (Termin 10).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall quantisierung.cpp -o quantisierung && ./quantisierung
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <random>
#include <vector>

struct Quant { std::vector<int8_t> q; float skala; };

// >>> quantisiere
Quant quantisiere(const std::vector<float>& w) {
    float max = 0;
    for (float v : w) max = std::max(max, std::fabs(v));
    float s = max / 127.f;
    Quant r{std::vector<int8_t>(w.size()), s};
    for (size_t i = 0; i < w.size(); i++)
        r.q[i] = (int8_t)std::max(-127L, std::min(127L, std::lround(w[i] / s)));
    return r;
}
// <<< quantisiere

int main() {
    std::mt19937 gen(3);
    std::normal_distribution<float> verteilung(0.f, 0.2f);
    std::vector<float> w(64 * 32);
    for (float& v : w) v = verteilung(gen);
    Quant qt = quantisiere(w);
    float maxFehler = 0;
    for (size_t i = 0; i < w.size(); i++) maxFehler = std::max(maxFehler, std::fabs(w[i] - qt.q[i] * qt.skala));
    std::printf("Skala %.5f; Speicher %zu B -> %zu B; max. Fehler %.5f (<= s/2 = %.5f)\n",
                qt.skala, w.size() * 4, qt.q.size(), maxFehler, qt.skala / 2);
    assert(maxFehler <= qt.skala / 2 + 1e-6f && "Rundungsfehler darf s/2 nicht überschreiten");
}
