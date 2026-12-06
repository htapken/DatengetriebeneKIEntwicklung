// Minimale Agentenschleife mit Werkzeugen (Termin 9). Das Modell ist austauschbar; offline läuft ein Regelmodell.
// Übersetzen und starten: g++ -std=c++17 -O2 -Wall agent.cpp -o agent && ./agent
#include <cassert>
#include <cmath>
#include <functional>
#include <iostream>
#include <map>
#include <string>
#include <variant>
#include <vector>

using Wert = std::variant<double, bool, std::string>;
using Args = std::map<std::string, std::vector<double>>;
struct Aufruf { std::string werkzeug; Args args; };
struct Antwort { std::string text; };
using Entscheidung = std::variant<Aufruf, Antwort>;       // entweder Werkzeugaufruf oder Antwort (std::variant: C++17)
struct Eintrag { std::string rolle; std::string inhalt; };
using Modell = std::function<Entscheidung(const std::vector<Eintrag>&)>;

// Werkzeuge: kleine, nur lesende Funktionen mit Allowlist
static const std::map<std::string, std::function<std::string(const Args&)>> WERKZEUGE = {
    {"rms", [](const Args& a) {
        const auto& w = a.at("werte"); double s = 0;
        for (double v : w) s += v * v;
        return std::to_string(std::sqrt(s / w.size()));
    }},
    {"pruefe_grenzwert", [](const Args& a) { return std::string(a.at("wert")[0] > a.at("grenze")[0] ? "true" : "false"); }},
};

// >>> agent
std::vector<Eintrag> agent(const std::string& aufgabe, const Modell& modell, int maxSchritte = 8) {
    std::vector<Eintrag> verlauf{{"aufgabe", aufgabe}};
    for (int schritt = 1; schritt <= maxSchritte; schritt++) {          // harte Obergrenze
        Entscheidung e = modell(verlauf);
        if (auto* a = std::get_if<Antwort>(&e)) { verlauf.push_back({"antwort", a->text}); return verlauf; }
        const Aufruf& c = std::get<Aufruf>(e);
        auto f = WERKZEUGE.find(c.werkzeug);
        if (f == WERKZEUGE.end()) { verlauf.push_back({"fehler", "Werkzeug nicht erlaubt: " + c.werkzeug}); continue; }
        try { verlauf.push_back({"beobachtung", f->second(c.args)}); }
        catch (const std::exception& ex) { verlauf.push_back({"beobachtung", std::string("Fehler: ") + ex.what()}); }
    }
    verlauf.push_back({"abbruch", "maxSchritte erreicht"});
    return verlauf;
}
// <<< agent

// Regelmodell: stellt die Entscheidungen eines LLM nach (Kennzahl berechnen, Grenzwert prüfen, antworten)
Entscheidung regelModell(const std::vector<Eintrag>& v) {
    int b = 0; for (auto& e : v) if (e.rolle == "beobachtung") b++;
    if (b == 0) return Aufruf{"rms", {{"werte", {4.9, 5.1, 5.0, 5.2}}}};
    if (b == 1) return Aufruf{"pruefe_grenzwert", {{"wert", {std::stod(v.back().inhalt)}}, {"grenze", {6.0}}}};
    return Antwort{std::string("Grenzwert ") + (v.back().inhalt == "true" ? "überschritten" : "eingehalten")};
}

int main() {
    auto lauf = agent("Ist der Motorstrom im Grenzwert?", regelModell, 8);
    for (auto& e : lauf) std::cout << e.rolle << ' ' << e.inhalt << '\n';
    assert(lauf.back().rolle == "antwort");
    auto endlos = agent("x", [](const std::vector<Eintrag>&) -> Entscheidung { return Aufruf{"rms", {{"werte", {1.0}}}}; }, 3);
    assert(endlos.back().rolle == "abbruch" && "Obergrenze muss die Schleife stoppen");
    auto boese = agent("x", [](const std::vector<Eintrag>& v) -> Entscheidung {
        if (v.size() < 2) return Aufruf{"loesche_alles", {}};
        return Antwort{"ok"}; }, 3);
    bool fehler = false; for (auto& e : boese) if (e.rolle == "fehler") fehler = true;
    assert(fehler && "Unbekannte Werkzeuge dürfen nie laufen");
    std::cout << "Tests bestanden\n";
}
