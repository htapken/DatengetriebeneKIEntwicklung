// Aliasing im Experiment: Ein 7-kHz-Signal bei 10 kHz Abtastrate erscheint bei 3 kHz (Termin 1).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall aliasing.cpp -o aliasing && ./aliasing
#include <cassert>
#include <cmath>
#include <iostream>
#include <vector>

int main() {
    const double PI = std::acos(-1.0);
    // >>> snippet
    const int fs = 10000, n = fs;                         // eine Sekunde, Auflösung 1 Hz
    std::vector<double> x(n);
    for (int i = 0; i < n; i++) x[i] = std::sin(2 * PI * 7000.0 * i / fs);
    int bestK = 0; double bestA = 0;
    for (int k = 0; k <= n / 2; k++) {                    // DFT-Betrag pro Frequenzlinie k (= k Hz)
        double re = 0, im = 0;
        for (int i = 0; i < n; i++) { double ph = 2 * PI * k * i / n; re += x[i] * std::cos(ph); im -= x[i] * std::sin(ph); }
        double a = std::hypot(re, im);
        if (a > bestA) { bestA = a; bestK = k; }
    }
    std::cout << bestK << '\n';                           // 3000: Alias-Frequenz
    // <<< snippet
    assert(bestK == 3000 && "Alias-Frequenz muss 3000 Hz sein");
}
