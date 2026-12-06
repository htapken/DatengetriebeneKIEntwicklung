// Validierungsregeln als Code: Die Pipeline bricht bei einem Verstoß ab (Termin 4).
// Übersetzen: g++ -std=c++17 -O2 -Wall regeln.cpp -o regeln
// Start (Projektwurzel): ./code/cpp/regeln [csv]
#include <algorithm>
#include <cassert>
#include <cmath>
#include <fstream>
#include <functional>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <vector>

struct Reihe { std::vector<double> ts, strom; };

// >>> snippet
const std::vector<std::pair<std::string, std::function<bool(const Reihe&)>>> REGELN = {
    {"zeit_monoton",    [](const Reihe& d) { return std::is_sorted(d.ts.begin(), d.ts.end()); }},
    {"keine_duplikate", [](const Reihe& d) { return std::set<double>(d.ts.begin(), d.ts.end()).size() == d.ts.size(); }},
    {"strom_plausibel", [](const Reihe& d) { return std::all_of(d.strom.begin(), d.strom.end(),
                            [](double v) { return std::isnan(v) || (v >= -50 && v <= 50); }); }},
    {"fehlquote_ok",    [](const Reihe& d) { return std::count_if(d.strom.begin(), d.strom.end(),
                            [](double v) { return std::isnan(v); }) < 0.02 * d.strom.size(); }},
};
// <<< snippet

int main(int argc, char** argv) {
    std::ifstream in(argc > 1 ? argv[1] : "uebung/daten/antrieb_messung.csv");
    if (!in) { std::cerr << "Datei nicht gefunden\n"; return 1; }
    std::string zeile; std::getline(in, zeile);
    Reihe r;
    while (std::getline(in, zeile)) {
        std::stringstream ss(zeile); std::string f[2];
        for (auto& s : f) std::getline(ss, s, ',');
        double t = std::stod(f[0]);
        if (!r.ts.empty() && std::set<double>(r.ts.end() - std::min<size_t>(r.ts.size(), 3), r.ts.end()).count(t)) continue;   // doppelten Zeitstempel vorab entfernen (Rohdatei enthält welche; Übung 4)
        r.ts.push_back(t); r.strom.push_back(f[1].empty() ? NAN : std::stod(f[1]));
    }
    bool alle = true;
    for (auto& [name, regel] : REGELN) { bool ok = regel(r); alle = alle && ok; std::cout << name << ": " << (ok ? "ok" : "VERSTOSS") << '\n'; }
    assert(alle && "Pipeline bricht bei Verstoß ab");
}
