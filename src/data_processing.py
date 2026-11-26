import json
from pathlib import Path
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
CRUDOS = RAIZ / "data" / "raw"
PROCESADOS = RAIZ / "data" / "processed"

NUM = ["anio_debut", "mes_debut", "sin_grupo", "tamano_grupo", "anios_desde_debut_grupo",
       "empresa_conocida", "empresa_debuts_previos", "empresa_tasa_menores_previa"]
CAT = ["sexo", "tipo_grupo", "pais"]
PAISES = {"South Korea": "Corea del Sur", "Japan": "Japon", "China": "China", "United States": "Estados Unidos"}
TIPOS = {"girlGroups": "femenino", "boyGroups": "masculino", "coedGroups": "mixto"}


def carga_json(nombre):
    with open(CRUDOS / nombre, encoding="utf-8") as f:
        return json.load(f)


def inicio(elemento):
    periodo = elemento.get("period") or {}
    return periodo.get("start") or "9999"


def primero_antes_de(lista, anio):
    # el más antiguo que empezó antes o el mismo año del debut
    validos = [e for e in lista if inicio(e)[:4] <= anio]
    validos.sort(key=inicio)
    return validos[0] if validos else None


def tabla_grupos():
    filas = []
    for tipo, lista in carga_json("groups.json").items():
        for g in lista:
            miembros = g.get("memberHistory") or {}
            n = len(miembros.get("currentMembers") or []) + len(miembros.get("formerMembers") or [])
            filas.append({"grupo_id": g["id"], "tipo_grupo": tipo,
                          "grupo_debut": g["groupInfo"].get("debutDate"),
                          "tamano_grupo": n if n > 0 else np.nan})
    return pd.DataFrame(filas).drop_duplicates("grupo_id")


def tabla_idols():
    filas = []
    for sexo, lista in carga_json("idols.json").items():
        for x in lista:
            debut = (x.get("careerInfo") or {}).get("debutDate")
            anio = (debut or "9999")[:4]
            grupos = [g for g in x.get("groups") or [] if g.get("id")]
            grupo = primero_antes_de(grupos, anio)
            empresa = primero_antes_de((x.get("company") or {}).get("history") or [], anio)
            paises = [t.replace("Idols born in ", "") for t in x.get("tags") or [] if t.startswith("Idols born in ")]
            filas.append({"idol_id": x["id"],
                          "nombre": x["names"].get("stage"),
                          "sexo": "mujer" if sexo == "femaleIdols" else "hombre",
                          "nacimiento": (x.get("physicalInfo") or {}).get("birthDate"),
                          "debut": debut,
                          "pais": paises[0] if paises else np.nan,
                          "empresa": empresa["name"] if empresa else np.nan,
                          "grupo_id": grupo["id"] if grupo else np.nan})
    return pd.DataFrame(filas).drop_duplicates("idol_id")


def une_fuentes():
    return tabla_idols().merge(tabla_grupos(), on="grupo_id", how="left")


def limpia(df):
    df = df.copy()
    for c in ["nacimiento", "debut", "grupo_debut"]:
        df[c] = pd.to_datetime(df[c], errors="coerce")
    pasos = {"Todas las fichas": len(df)}
    df = df.dropna(subset=["nacimiento", "debut"])
    pasos["Con nacimiento y debut"] = len(df)
    # 1 de enero: fecha imprecisa
    df = df[~((df["debut"].dt.month == 1) & (df["debut"].dt.day == 1))]
    pasos["Sin debut el 1 de enero"] = len(df)
    df["edad_debut"] = (df["debut"] - df["nacimiento"]).dt.days / 365.25
    df = df[df["edad_debut"].between(8, 40)]
    pasos["Edad de 8 a 40 años"] = len(df)
    df.attrs["pasos"] = pasos
    df["menor"] = (df["edad_debut"] < 18).astype(int)
    return df


def historial_empresa(df):
    # solo cuenta debuts anteriores de la misma empresa
    g = df.groupby(["empresa", "debut"])["menor"].agg(["size", "sum"]).reset_index()
    g["empresa_debuts_previos"] = g.groupby("empresa")["size"].cumsum() - g["size"]
    menores_previos = g.groupby("empresa")["sum"].cumsum() - g["sum"]
    g["empresa_tasa_menores_previa"] = menores_previos / g["empresa_debuts_previos"].replace(0, np.nan)
    df = df.merge(g[["empresa", "debut", "empresa_debuts_previos", "empresa_tasa_menores_previa"]],
                  on=["empresa", "debut"], how="left")
    df["empresa_debuts_previos"] = df["empresa_debuts_previos"].fillna(0)
    return df


def crea_variables(df):
    df = df.sort_values("debut").reset_index(drop=True)
    df["anio_debut"] = df["debut"].dt.year
    df["mes_debut"] = df["debut"].dt.month
    df["sin_grupo"] = df["grupo_id"].isna().astype(int)
    df["tipo_grupo"] = df["tipo_grupo"].map(TIPOS).fillna("sin_grupo")
    df["anios_desde_debut_grupo"] = (df["debut"] - df["grupo_debut"]).dt.days / 365.25
    desconocido = df["pais"].isna()
    df["pais"] = df["pais"].map(PAISES).fillna("Otro")
    df.loc[desconocido, "pais"] = "Desconocido"
    df["empresa_conocida"] = df["empresa"].notna().astype(int)
    return historial_empresa(df)


if __name__ == "__main__":
    df = crea_variables(limpia(une_fuentes()))
    df.to_csv(PROCESADOS / "idols.csv", index=False)
    print(df.shape, df["menor"].mean())
