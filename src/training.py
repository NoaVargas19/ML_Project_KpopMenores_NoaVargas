import pickle
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_selection import SelectKBest
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier
from data_processing import CAT, NUM, PROCESADOS, RAIZ

MODELOS = RAIZ / "models"


def matriz(df, columnas=None):
    X = pd.get_dummies(df[NUM + CAT], columns=CAT, dtype=float)
    return X if columnas is None else X.reindex(columns=columnas, fill_value=0.0)


def cortes(df):
    df = df[df["anio_debut"] >= 1992].sort_values("debut").reset_index(drop=True)
    i, j = int(len(df) * .64), int(len(df) * .8)
    return df.iloc[:i], df.iloc[i:j], df.iloc[j:]


def tuberia(modelo):
    return Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler()),
                     ("selectkbest", SelectKBest()), ("classifier", modelo)])


def espacios(ratio):
    k = {"selectkbest__k": [8, 12, "all"]}
    esc = {"scaler": [StandardScaler(), MinMaxScaler()]}
    return {
        "logistica": (tuberia(LogisticRegression(max_iter=2000, class_weight="balanced")),
                      {**k, **esc, "classifier__C": [.01, .1, 1, 10]}),
        "arbol": (tuberia(DecisionTreeClassifier(class_weight="balanced", random_state=42)),
                  {**k, "classifier__max_depth": [3, 5, 7], "classifier__min_samples_leaf": [10, 30]}),
        "random_forest": (tuberia(RandomForestClassifier(class_weight="balanced", random_state=42)),
                          {**k, "classifier__n_estimators": [200], "classifier__max_depth": [4, 7, 10]}),
        "gradient_boosting": (tuberia(GradientBoostingClassifier(random_state=42)),
                              {**k, "classifier__max_depth": [2, 3], "classifier__n_estimators": [50, 150],
                               "classifier__learning_rate": [.05, .1]}),
        "xgboost": (tuberia(XGBClassifier(scale_pos_weight=ratio, random_state=42)),
                    {**k, "classifier__max_depth": [2, 4], "classifier__n_estimators": [50, 150],
                     "classifier__learning_rate": [.05, .1]}),
        "knn": (tuberia(KNeighborsClassifier()), {**k, **esc, "classifier__n_neighbors": [11, 31, 51]}),
        "svm": (tuberia(SVC(class_weight="balanced")),
                {**k, "classifier__C": [.1, 1], "classifier__kernel": ["linear", "rbf"]}),
    }


def puntua(m, X):
    return m.predict_proba(X)[:, 1] if hasattr(m, "predict_proba") else m.decision_function(X)


def main():
    df = pd.read_csv(PROCESADOS / "idols.csv", parse_dates=["debut"])
    tr, va, te = cortes(df)
    Xtr = matriz(tr); cols = list(Xtr.columns); Xva = matriz(va, cols)
    ytr, yva = tr["menor"], va["menor"]
    ratio = (ytr == 0).sum() / (ytr == 1).sum()
    filas, mejores = [], {}
    for n, (p, g) in espacios(ratio).items():
        gs = GridSearchCV(p, g, cv=5, scoring="roc_auc", n_jobs=-1).fit(Xtr, ytr)
        mejores[n] = gs.best_estimator_
        filas.append({"modelo": n, "auc_cv": gs.best_score_, "auc_entrenamiento": roc_auc_score(ytr, puntua(gs, Xtr)),
                      "auc_validacion": roc_auc_score(yva, puntua(gs, Xva)), "parametros": str(gs.best_params_)})
        with open(MODELOS / f"trained_model_{n}.pkl", "wb") as f:
            pickle.dump(gs.best_estimator_, f)
    res = pd.DataFrame(filas).sort_values("auc_validacion", ascending=False)
    res.to_csv(MODELOS / "comparativa.csv", index=False)
    print(res.drop(columns="parametros").round(3).to_string())
    # SVC no da probabilidades
    final = [n for n in res["modelo"] if n != "svm"][0]
    m = mejores[final]
    s = puntua(m, Xva)
    umbrales = np.round(np.arange(.05, .95, .01), 2)
    umbral = umbrales[int(np.argmax([balanced_accuracy_score(yva, s >= u) for u in umbrales]))]
    dev = pd.concat([tr, va])
    m.fit(matriz(dev, cols), dev["menor"])
    with open(MODELOS / "final_model.pkl", "wb") as f:
        pickle.dump(m, f)
    with open(MODELOS / "config.pkl", "wb") as f:
        pickle.dump({"columnas": cols, "umbral": float(umbral), "modelo": final}, f)
    dev.to_csv(RAIZ / "data" / "train" / "train.csv", index=False)
    te.to_csv(RAIZ / "data" / "test" / "test.csv", index=False)
    print("final", final, "umbral", umbral, len(tr), len(va), len(te))


if __name__ == "__main__":
    main()
