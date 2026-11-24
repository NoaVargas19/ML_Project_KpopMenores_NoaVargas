import json
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
CRUDOS = RAIZ / "data" / "raw"
PROCESADOS = RAIZ / "data" / "processed"


def carga_json(nombre):
    with open(CRUDOS / nombre, encoding="utf-8") as f:
        return json.load(f)


def tabla_grupos():
    filas = []
    for tipo, lista in carga_json("groups.json").items():
        for g in lista:
            h = g.get("memberHistory") or {}
            n = len(h.get("currentMembers") or []) + len(h.get("formerMembers") or [])
            filas.append({"grupo_id": g["id"], "tipo_grupo": tipo,
                          "grupo_debut": g["groupInfo"].get("debutDate"),
                          "tamano_grupo": n if n > 0 else np.nan})
    return pd.DataFrame(filas).drop_duplicates("grupo_id")


def tabla_idols():
    filas = []
    for sexo, lista in carga_json("idols.json").items():
        for x in lista:
            fis = x.get("physicalInfo") or {}
            car = x.get("careerInfo") or {}
            paises = [t.replace("Idols born in ", "") for t in x.get("tags") or []
                      if t.startswith("Idols born in ")]
            # solo grupos y empresas anteriores al debut
            anio = (car.get("debutDate") or "9999")[:4]
            vale = lambda e: ((e.get("period") or {}).get("start") or "9999")[:4] <= anio
            gr = sorted([g for g in x.get("groups") or [] if g.get("id") and vale(g)],
                        key=lambda g: (g.get("period") or {}).get("start") or "9999")
            emp = sorted([e for e in (x.get("company") or {}).get("history") or [] if vale(e)],
                         key=lambda e: (e.get("period") or {}).get("start") or "9999")
            filas.append({"idol_id": x["id"], "nombre": x["names"].get("stage"),
                          "sexo": "mujer" if sexo == "femaleIdols" else "hombre",
                          "nacimiento": fis.get("birthDate"), "debut": car.get("debutDate"),
                          "pais": paises[0] if paises else np.nan,
                          "empresa": emp[0]["name"] if emp else np.nan,
                          "grupo_id": gr[0]["id"] if gr else np.nan,
                          "n_grupos": len(gr)})
    return pd.DataFrame(filas).drop_duplicates("idol_id")


def une_fuentes():
    return tabla_idols().merge(tabla_grupos(), on="grupo_id", how="left")


def limpia(df):
    df = df.copy()
    for c in ["nacimiento", "debut", "grupo_debut"]:
        df[c] = pd.to_datetime(df[c], errors="coerce")
    df = df.dropna(subset=["nacimiento", "debut"])
    # 1 de enero: fecha imprecisa
    df = df[~((df["debut"].dt.month == 1) & (df["debut"].dt.day == 1))]
    df["edad_debut"] = (df["debut"] - df["nacimiento"]).dt.days / 365.25
    df = df[df["edad_debut"].between(8, 40)]
    df["menor"] = (df["edad_debut"] < 18).astype(int)
    return df


def crea_variables(df):
    df = df.sort_values("debut").reset_index(drop=True)
    df["anio_debut"] = df["debut"].dt.year
    df["mes_debut"] = df["debut"].dt.month
    df["sin_grupo"] = df["grupo_id"].isna().astype(int)
    tipos = {"girlGroups": "femenino", "boyGroups": "masculino", "coedGroups": "mixto"}
    df["tipo_grupo"] = df["tipo_grupo"].map(tipos).fillna("sin_grupo")
    df["anios_desde_debut_grupo"] = (df["debut"] - df["grupo_debut"]).dt.days / 365.25
    paises = {"South Korea": "Corea del Sur", "Japan": "Japon", "China": "China", "United States": "Estados Unidos"}
    df["pais"] = df["pais"].map(paises).where(df["pais"].isin(paises), "Otro").where(df["pais"].notna(), "Desconocido")
    df["empresa_conocida"] = df["empresa"].notna().astype(int)
    # solo debuts anteriores de la empresa
    g = df.groupby(["empresa", "debut"])["menor"].agg(["size", "sum"]).reset_index()
    g["previos"] = g.groupby("empresa")["size"].cumsum() - g["size"]
    g["menores_previos"] = g.groupby("empresa")["sum"].cumsum() - g["sum"]
    df = df.merge(g[["empresa", "debut", "previos", "menores_previos"]], on=["empresa", "debut"], how="left")
    df["empresa_debuts_previos"] = df["previos"].fillna(0)
    df["empresa_tasa_menores_previa"] = np.where(df["previos"] > 0, df["menores_previos"] / df["previos"], np.nan)
    return df.drop(columns=["previos", "menores_previos"])


NUM = ["anio_debut", "mes_debut", "sin_grupo", "tamano_grupo", "anios_desde_debut_grupo",
       "empresa_conocida", "empresa_debuts_previos", "empresa_tasa_menores_previa"]
CAT = ["sexo", "tipo_grupo", "pais"]


if __name__ == "__main__":
    df = crea_variables(limpia(une_fuentes()))
    PROCESADOS.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESADOS / "idols.csv", index=False)
    print(df.shape, df["menor"].mean())
