// Zeitversatz zweier Messgeräte per Kreuzkorrelation bestimmen (Termin 4).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall zeitversatz.cpp -o zeitversatz && ./zeitversatz
#include <cassert>
#include <cmath>
#include <iostream>
#include <limits>
#include <random>
#include <vector>

std::vector<double> standardisiere(const std::vector<double>& x) {
    double m = 0, v = 0;
    for (double d : x) m += d;
    m /= x.size();
    for (double d : x) v += (d - m) * (d - m);
    double s = std::sqrt(v / x.size());
    std::vector<double> z(x.size());
    for (size_t i = 0; i < x.size(); i++) z[i] = (x[i] - m) / s;
    return z;
}

// >>> snippet
// Versatz in Abtastwerten: Maximum der Kreuzkorrelation c[lag] = Σ a[i+lag]·b[i] (lag < 0: b liegt hinter a)
int versatz(const std::vector<double>& a, const std::vector<double>& b, int maxLag) {
    int best = 0; double bestC = -std::numeric_limits<double>::infinity();
    for (int lag = -maxLag; lag <= maxLag; lag++) {
        double c = 0;
        for (int i = 0; i < (int)b.size(); i++) { int j = i + lag; if (j >= 0 && j < (int)a.size()) c += a[j] * b[i]; }
        if (c > bestC) { bestC = c; best = lag; }
    }
    return best;
}
// <<< snippet

int main() {
    const double fs = 1000, PI = std::acos(-1.0);
    const int n = 2000, verschiebung = 37;
    std::mt19937 gen(4);
    std::normal_distribution<double> rausch(0.0, 0.05);
    std::vector<double> s(n), a(n), b(n);
    for (int i = 0; i < n; i++) {
        double t = i / fs;
        s[i] = std::sin(2 * PI * 5 * t) * std::exp(-t) + 0.3 * std::sin(2 * PI * 23 * t + 1) + (t > 1.2 ? 0.8 : 0);
    }
    for (int i = 0; i < n; i++) { a[i] = s[i] + rausch(gen); b[i] = s[(i - verschiebung + n) % n] + rausch(gen); }
    int lag = versatz(standardisiere(a), standardisiere(b), 200);
    std::cout << "Versatz in Sekunden: " << lag / fs << '\n';
    assert(lag == -verschiebung && "Vorzeichen: lag < 0 heißt, b liegt hinter a");
}
