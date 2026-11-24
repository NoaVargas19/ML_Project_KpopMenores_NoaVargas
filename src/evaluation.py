import pickle
import pandas as pd
import numpy as np
from sklearn.metrics import balanced_accuracy_score, classification_report, confusion_matrix, roc_auc_score
from sklearn.utils import resample
from data_processing import RAIZ
from training import MODELOS, matriz


def evalua():
    te = pd.read_csv(RAIZ / "data" / "test" / "test.csv")
    cfg = pickle.load(open(MODELOS / "config.pkl", "rb"))
    m = pickle.load(open(MODELOS / "final_model.pkl", "rb"))
    y = te["menor"].values
    p = m.predict_proba(matriz(te, cfg["columnas"]))[:, 1]
    pred = (p >= cfg["umbral"]).astype(int)
    aucs = []
    for i in range(1000):
        ix = resample(np.arange(len(y)), random_state=i)
        aucs.append(roc_auc_score(y[ix], p[ix]))
    return {"y": y, "p": p, "pred": pred, "auc": roc_auc_score(y, p), "ic": np.percentile(aucs, [2.5, 97.5]),
            "bal": balanced_accuracy_score(y, pred), "cm": confusion_matrix(y, pred),
            "informe": classification_report(y, pred), "test": te}


if __name__ == "__main__":
    r = evalua()
    print("tasa base", r["y"].mean().round(3), "AUC", round(r["auc"], 3), "IC95", r["ic"].round(3), "bal", round(r["bal"], 3))
    print(r["cm"]); print(r["informe"])
