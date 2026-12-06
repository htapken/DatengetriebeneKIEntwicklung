"""Explorative Datenanalyse (EDA) der Fenstermerkmale, als Skript statt Notebook (Termin 6).
Aufruf (Projektwurzel): python code/python/eda.py   (schreibt eda_boxplot.png und eda_streumatrix.png)"""
import matplotlib
matplotlib.use("Agg")                                   # ohne Bildschirm; im Notebook entfällt diese Zeile
import pandas as pd
pd.read_csv("uebung/daten/lager_merkmale.csv").rename(columns={"crest": "crest", "kurtosis": "kurt"}).to_parquet("fenster_features.parquet")

# >>> snippet
import pandas as pd, matplotlib.pyplot as plt

df = pd.read_parquet("fenster_features.parquet")
print(df.groupby("zustand").size())            # Klassenverteilung
print(df.groupby("zustand")["rms"].describe()) # Lage und Streuung

df.boxplot(column="rms", by="zustand")         # Trennschärfe
plt.savefig("eda_boxplot.png")
pd.plotting.scatter_matrix(df[["rms", "kurt", "crest"]],
                           c=df["zustand"].astype("category").cat.codes)
plt.savefig("eda_streumatrix.png")
# <<< snippet
