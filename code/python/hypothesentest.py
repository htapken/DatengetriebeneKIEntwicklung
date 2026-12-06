"""Hypothesentest und Effektgröße: Mann-Whitney-U auf RMS-Werten gesunder und defekter Fenster (Termin 6).
Aufruf (Projektwurzel): python code/python/hypothesentest.py"""
import pandas as pd

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
rms_gesund = d.loc[d["zustand"] == "gesund", "rms"].to_numpy()
rms_defekt = d.loc[d["zustand"] == "aussenring", "rms"].to_numpy()

# >>> snippet
import numpy as np
from scipy.stats import mannwhitneyu

u, p = mannwhitneyu(rms_gesund, rms_defekt, alternative="two-sided")
auc = u / (len(rms_gesund) * len(rms_defekt))   # P(gesund > defekt)
print(f"p = {p:.3g}, Überlegenheitswahrscheinlichkeit = {auc:.2f}")
# <<< snippet
