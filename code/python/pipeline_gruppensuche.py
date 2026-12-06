"""Pipeline mit Gruppensuche: Standardisierung und Boosting, Hyperparameter mit GroupKFold (Termin 7).
Aufruf (Projektwurzel): python code/python/pipeline_gruppensuche.py"""
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

d = pd.read_csv("uebung/daten/lager_merkmale.csv")
X, y, g = d[["rms", "crest", "kurtosis", "huellkurve_peak"]], d["zustand"], d["messreihe"]
tr, te = next(GroupShuffleSplit(test_size=0.25, random_state=0).split(X, y, g))        # Test: ganze Messreihen zurückhalten
X_train, y_train, g_train = X.iloc[tr], y.iloc[tr], g.iloc[tr]

# >>> snippet
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import GridSearchCV, GroupKFold

pipe  = make_pipeline(StandardScaler(),
                      GradientBoostingClassifier(random_state=0))
raster = {"gradientboostingclassifier__max_depth": [2, 3],
          "gradientboostingclassifier__n_estimators": [100, 300]}
suche = GridSearchCV(pipe, raster, cv=GroupKFold(5), scoring="f1_macro")
suche.fit(X_train, y_train, groups=g_train)
# <<< snippet
print("beste Parameter:", suche.best_params_, "| f1_macro (Validierung):", round(suche.best_score_, 3))
print("Test (ungesehene Messreihen):", round(suche.score(X.iloc[te], y.iloc[te]), 3))
