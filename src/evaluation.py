import pickle
import numpy as np
import pandas as pd
from sklearn.metrics import balanced_accuracy_score, classification_report, confusion_matrix, roc_auc_score
from sklearn.utils import resample
from data_processing import RAIZ
from training import MODELOS, matriz


def carga(nombre):
    with open(MODELOS / nombre, "rb") as f:
        return pickle.load(f)


def intervalo_auc(y, p, n=1000):
    # bootstrap: se repite el AUC con muestras al azar del test
    aucs = []
    for i in range(n):
        ix = resample(np.arange(len(y)), random_state=i)
        aucs.append(roc_auc_score(y[ix], p[ix]))
    return np.percentile(aucs, [2.5, 97.5])


def evalua():
    test = pd.read_csv(RAIZ / "data" / "test" / "test.csv")
    config = carga("config.pkl")
    modelo = carga("final_model.pkl")
    y = test["menor"].values
    p = modelo.predict_proba(matriz(test, config["columnas"]))[:, 1]
    pred = (p >= config["umbral"]).astype(int)
    return {"y": y, "p": p, "pred": pred, "test": test,
            "auc": roc_auc_score(y, p), "ic": intervalo_auc(y, p),
            "bal": balanced_accuracy_score(y, pred),
            "cm": confusion_matrix(y, pred),
            "informe": classification_report(y, pred)}


if __name__ == "__main__":
    r = evalua()
    print("tasa base", r["y"].mean().round(3), "AUC", round(r["auc"], 3), "IC95", r["ic"].round(3),
          "balanced accuracy", round(r["bal"], 3))
    print(r["cm"])
    print(r["informe"])
