// Bootstrap-Konfidenzintervall des Medians (Termin 6).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall bootstrap.cpp -o bootstrap && ./bootstrap
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <random>
#include <vector>

double median(std::vector<double> a) {
    std::sort(a.begin(), a.end());
    size_t n = a.size();
    return n % 2 == 1 ? a[n / 2] : 0.5 * (a[n / 2 - 1] + a[n / 2]);
}

// >>> snippet
std::pair<double, double> intervall(const std::vector<double>& x, int wiederholungen, unsigned seed) {
    std::mt19937 rng(seed);
    std::uniform_int_distribution<size_t> wahl(0, x.size() - 1);
    std::vector<double> med(wiederholungen), stich(x.size());
    for (int k = 0; k < wiederholungen; k++) {
        for (auto& v : stich) v = x[wahl(rng)];                       // Ziehen mit Zurücklegen
        med[k] = median(stich);
    }
    std::sort(med.begin(), med.end());
    return {med[(size_t)(0.025 * wiederholungen)], med[(size_t)(0.975 * wiederholungen) - 1]};   // 95-%-Intervall
}
// <<< snippet

int main() {
    std::mt19937 gen(1);
    std::normal_distribution<double> d(0.9, 0.12);
    std::vector<double> x(40);
    for (auto& v : x) v = d(gen);                                     // 40 RMS-Werte defekter Fenster (synthetisch)
    auto [lo, hi] = intervall(x, 2000, 0);
    std::printf("[%.4f, %.4f]\n", lo, hi);
    assert(lo < median(x) && median(x) < hi);
}
