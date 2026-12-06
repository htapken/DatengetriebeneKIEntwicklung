// Hampel-Filter: gleitender Median und MAD (Termin 4).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall hampel.cpp -o hampel && ./hampel
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <random>
#include <vector>

double median(std::vector<double> a) {                  // Kopie: Sortieren verändert den Eingang nicht
    std::sort(a.begin(), a.end());
    size_t n = a.size();
    return n % 2 == 1 ? a[n / 2] : 0.5 * (a[n / 2 - 1] + a[n / 2]);
}

// >>> hampel
// true = Ausreißer. fenster ungerade; Fehlwerte (NaN) werden übersprungen.
std::vector<bool> hampel(const std::vector<double>& x, int fenster = 21, double schwelle = 6.0) {
    int n = (int)x.size(), h = fenster / 2;
    std::vector<bool> maske(n, false);
    for (int i = 0; i < n; i++) {
        if (std::isnan(x[i])) continue;
        std::vector<double> w;
        for (int j = std::max(0, i - h); j <= std::min(n - 1, i + h); j++)
            if (!std::isnan(x[j])) w.push_back(x[j]);
        double med = median(w);
        std::vector<double> abw;
        for (double v : w) abw.push_back(std::fabs(v - med));
        double mad = 1.4826 * median(abw);              // MAD ≈ Standardabweichung bei Normalverteilung
        maske[i] = mad > 0 && std::fabs(x[i] - med) > schwelle * mad;
    }
    return maske;
}
// <<< hampel

int main() {
    std::mt19937 gen(1);
    std::normal_distribution<double> rausch(0.0, 0.05);
    std::vector<double> s(500);
    for (int i = 0; i < 500; i++) s[i] = std::sin(i * 20.0 / 499) + rausch(gen);
    s[50] += 3; s[200] += 3; s[333] += 3;
    auto m = hampel(s);
    std::vector<int> treffer;
    for (int i = 0; i < (int)m.size(); i++) if (m[i]) treffer.push_back(i);
    std::cout << "Ausreißer bei Index:";
    for (int t : treffer) std::cout << ' ' << t;
    std::cout << '\n';
    assert((treffer == std::vector<int>{50, 200, 333}) && "Erwartet 50, 200, 333");
    assert(!hampel(std::vector<double>(100, 0.0))[10] && "Konstantes Signal darf nichts melden");
    std::cout << "Tests bestanden\n";
}
