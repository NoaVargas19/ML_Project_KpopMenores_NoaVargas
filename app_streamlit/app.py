import pickle
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
sys.path.append(str(RAIZ / "src"))
from training import matriz

with open(RAIZ / "models" / "final_model.pkl", "rb") as f:
    modelo = pickle.load(f)
with open(RAIZ / "models" / "config.pkl", "rb") as f:
    config = pickle.load(f)
datos = pd.read_csv(RAIZ / "data" / "processed" / "idols.csv", parse_dates=["debut"])

st.title("Prioridad de revisión de debuts en el K-pop")
st.write("Estima si un debut se parece a los de idols menores de 18 años. No detecta explotación.")

sexo = st.selectbox("Sexo", ["mujer", "hombre"])
tipo = st.selectbox("Tipo de grupo", ["femenino", "masculino", "mixto", "sin_grupo"])
pais = st.selectbox("País de nacimiento", ["Corea del Sur", "Japon", "China", "Estados Unidos", "Otro", "Desconocido"])
empresas = datos["empresa"].value_counts()
empresa = st.selectbox("Empresa", ["Desconocida"] + list(empresas[empresas >= 5].index))
anio = st.slider("Año de debut", 1992, 2027, 2026)
mes = st.slider("Mes de debut", 1, 12, 6)

previos = datos[(datos["empresa"] == empresa) & (datos["debut"] < f"{anio}-{mes:02d}-01")]
fila = pd.DataFrame([{
    "anio_debut": anio, "mes_debut": mes, "sin_grupo": int(tipo == "sin_grupo"),
    "tamano_grupo": np.nan, "anios_desde_debut_grupo": np.nan,
    "empresa_conocida": int(empresa != "Desconocida"), "empresa_debuts_previos": len(previos),
    "empresa_tasa_menores_previa": previos["menor"].mean() if len(previos) else np.nan,
    "sexo": sexo, "tipo_grupo": tipo, "pais": pais}])

if st.button("Calcular"):
    p = modelo.predict_proba(matriz(fila, config["columnas"]))[:, 1][0]
    st.metric("Puntuación (0 a 1)", round(float(p), 2))
    if p >= config["umbral"]:
        st.warning("Revisar con prioridad")
    else:
        st.success("Prioridad normal")
    st.write("Debuts anteriores de la empresa en los datos:", len(previos))
    st.caption("La puntuación ordena casos, no es una probabilidad real. Una persona debe revisar cada caso.")
