// Evaluationsprotokoll: Rolling Origin und MASE (Termin 9).
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall rolling_mase.cpp -o rolling_mase && ./rolling_mase
#include <cassert>
#include <cmath>
#include <cstdio>
#include <functional>
#include <random>
#include <vector>

using Reihe = std::vector<double>;

// >>> snippet
double mase(const Reihe& yTrue, const Reihe& yPred, const Reihe& yTrain, size_t m = 1) {
    double skala = 0, fehler = 0;
    for (size_t i = m; i < yTrain.size(); i++) skala += std::fabs(yTrain[i] - yTrain[i - m]);
    skala /= (yTrain.size() - m);                                       // Naive-Fehler
    for (size_t i = 0; i < yTrue.size(); i++) fehler += std::fabs(yTrue[i] - yPred[i]);
    return fehler / yTrue.size() / skala;
}

double rollingOrigin(const Reihe& y, size_t h, int nFolds, const std::function<Reihe(const Reihe&, size_t)>& prognose) {
    double summe = 0;
    for (int k = nFolds; k >= 1; k--) {
        size_t cut = y.size() - k * h;
        Reihe vergangenheit(y.begin(), y.begin() + cut);                // nur Vergangenheit sichtbar
        Reihe ziel(y.begin() + cut, y.begin() + cut + h);
        summe += mase(ziel, prognose(vergangenheit, h), vergangenheit);
    }
    return summe / nFolds;
}
// <<< snippet

int main() {
    const double PI = std::acos(-1.0);
    std::mt19937 gen(9);
    std::normal_distribution<double> rausch(0.0, 1.0);
    Reihe last(24 * 40);
    for (size_t t = 0; t < last.size(); t++) last[t] = 50 + 10 * std::sin(2 * PI * t / 24) + rausch(gen);
    double mNaiv = rollingOrigin(last, 24, 10, [](const Reihe& v, size_t h) { return Reihe(h, v.back()); });
    double mSaison = rollingOrigin(last, 24, 10, [](const Reihe& v, size_t h) {
        Reihe p(h); for (size_t i = 0; i < h; i++) p[i] = v[v.size() - 24 + i % 24]; return p; });
    std::printf("MASE naiv = %.3f   MASE saisonnaiv = %.3f\n", mNaiv, mSaison);
    assert(mSaison < mNaiv && "Bei starkem Tagesgang schlägt die saisonnaive Prognose die naive");
}
