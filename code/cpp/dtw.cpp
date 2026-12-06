// Dynamic Time Warping mit Sakoe-Chiba-Band (Termin 8).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall dtw.cpp -o dtw && ./dtw
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <limits>
#include <vector>

// >>> snippet
double dtw(const std::vector<double>& a, const std::vector<double>& b, int band = 50) {
    const double INF = std::numeric_limits<double>::infinity();
    int n = (int)a.size(), m = (int)b.size();
    std::vector<std::vector<double>> D(n + 1, std::vector<double>(m + 1, INF));
    D[0][0] = 0.0;
    for (int i = 1; i <= n; i++)
        for (int j = std::max(1, i - band); j <= std::min(m, i + band); j++) {
            double c = std::fabs(a[i - 1] - b[j - 1]);
            D[i][j] = c + std::min({D[i - 1][j], D[i][j - 1], D[i - 1][j - 1]});
        }
    return D[n][m];
}
// <<< snippet

int main() {
    const double PI = std::acos(-1.0);
    int n = 120; std::vector<double> a(n), b(n); double starr = 0;
    for (int i = 0; i < n; i++) {
        double t = 2 * PI * i / (n - 1);
        a[i] = std::sin(t); b[i] = std::sin(t - 0.4);
        starr += std::fabs(a[i] - b[i]);
    }
    double dd = dtw(a, b, 20);
    std::printf("DTW = %.3f   Summe der Beträge (starr) = %.3f\n", dd, starr);
    assert(dtw(a, a) == 0.0);
    assert(dd < starr && "DTW gleicht die Verschiebung aus");
    std::puts("Tests bestanden");
}
