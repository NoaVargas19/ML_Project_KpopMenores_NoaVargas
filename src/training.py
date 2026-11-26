import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_selection import SelectKBest
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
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
    if columnas is not None:
        X = X.reindex(columns=columnas, fill_value=0.0)
    return X


def cortes(df):
    # corte temporal: 64% entrenar, 16% validar, 20% test
    df = df[df["anio_debut"] >= 1992].sort_values("debut").reset_index(drop=True)
    a, b = int(len(df) * 0.64), int(len(df) * 0.8)
    return df.iloc[:a], df.iloc[a:b], df.iloc[b:]


def tuberia(modelo):
    return Pipeline([("imputer", SimpleImputer(strategy="median")),
                     ("scaler", StandardScaler()),
                     ("selectkbest", SelectKBest()),
                     ("classifier", modelo)])


def modelos(ratio):
    k = [8, 12, "all"]
    escalas = [StandardScaler(), MinMaxScaler()]
    return {
        "logistica": (tuberia(LogisticRegression(max_iter=2000, class_weight="balanced")),
                      {"selectkbest__k": k, "scaler": escalas, "classifier__C": [0.01, 0.1, 1, 10]}),
        "arbol": (tuberia(DecisionTreeClassifier(class_weight="balanced", random_state=42)),
                  {"selectkbest__k": k, "classifier__max_depth": [3, 5, 7], "classifier__min_samples_leaf": [10, 30]}),
        "random_forest": (tuberia(RandomForestClassifier(class_weight="balanced", random_state=42)),
                          {"selectkbest__k": k, "classifier__n_estimators": [200], "classifier__max_depth": [4, 7, 10]}),
        "gradient_boosting": (tuberia(GradientBoostingClassifier(random_state=42)),
                              {"selectkbest__k": k, "classifier__max_depth": [2, 3], "classifier__n_estimators": [50, 150],
                               "classifier__learning_rate": [0.05, 0.1]}),
        "xgboost": (tuberia(XGBClassifier(scale_pos_weight=ratio, random_state=42)),
                    {"selectkbest__k": k, "classifier__max_depth": [2, 4], "classifier__n_estimators": [50, 150],
                     "classifier__learning_rate": [0.05, 0.1]}),
        "knn": (tuberia(KNeighborsClassifier()),
                {"selectkbest__k": k, "scaler": escalas, "classifier__n_neighbors": [11, 31, 51]}),
        "svm": (tuberia(SVC(class_weight="balanced")),
                {"selectkbest__k": k, "classifier__C": [0.1, 1], "classifier__kernel": ["linear", "rbf"]}),
    }


def guarda(objeto, nombre):
    with open(MODELOS / nombre, "wb") as f:
        pickle.dump(objeto, f)


def main():
    df = pd.read_csv(PROCESADOS / "idols.csv", parse_dates=["debut"])
    train, val, test = cortes(df)
    X_train = matriz(train)
    columnas = list(X_train.columns)
    X_val = matriz(val, columnas)
    y_train, y_val = train["menor"], val["menor"]
    ratio = (y_train == 0).sum() / (y_train == 1).sum()

    filas, mejores = [], {}
    for nombre, (pipe, grid) in modelos(ratio).items():
        gs = GridSearchCV(pipe, grid, cv=5, scoring="roc_auc", n_jobs=-1).fit(X_train, y_train)
        mejores[nombre] = gs.best_estimator_
        guarda(gs.best_estimator_, f"trained_model_{nombre}.pkl")
        filas.append({"modelo": nombre, "auc_cv": gs.best_score_,
                      "auc_entrenamiento": gs.score(X_train, y_train),
                      "auc_validacion": gs.score(X_val, y_val),
                      "parametros": str(gs.best_params_)})
    comparativa = pd.DataFrame(filas).sort_values("auc_validacion", ascending=False)
    comparativa.to_csv(MODELOS / "comparativa.csv", index=False)
    print(comparativa.drop(columns="parametros").round(3).to_string())

    # SVC no da probabilidades, así que no puede ser el final
    final = comparativa[comparativa["modelo"] != "svm"]["modelo"].iloc[0]
    modelo = mejores[final]
    p_val = modelo.predict_proba(X_val)[:, 1]
    umbrales = np.round(np.arange(0.05, 0.95, 0.01), 2)
    puntos = [balanced_accuracy_score(y_val, p_val >= u) for u in umbrales]
    umbral = float(umbrales[np.argmax(puntos)])

    # se reentrena con entrenamiento y validación
    desarrollo = pd.concat([train, val])
    modelo.fit(matriz(desarrollo, columnas), desarrollo["menor"])
    guarda(modelo, "final_model.pkl")
    guarda({"columnas": columnas, "umbral": umbral, "modelo": final}, "config.pkl")
    desarrollo.to_csv(RAIZ / "data" / "train" / "train.csv", index=False)
    test.to_csv(RAIZ / "data" / "test" / "test.csv", index=False)
    print("final", final, "umbral", umbral, "train", len(train), "val", len(val), "test", len(test))


if __name__ == "__main__":
    main()
