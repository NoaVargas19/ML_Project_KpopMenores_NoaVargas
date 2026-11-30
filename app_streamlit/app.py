import pickle
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

# Carpeta principal del proyecto
RAIZ = Path(__file__).parent.parent

# 1. Cargar el modelo, su configuración y los datos
modelo = pickle.load(open(RAIZ / "models" / "final_model.pkl", "rb"))
config = pickle.load(open(RAIZ / "models" / "config.pkl", "rb"))
datos = pd.read_csv(RAIZ / "data" / "processed" / "idols.csv", parse_dates=["debut"])

st.title("🎤 ¿Quién debuta en el K-pop siendo menor?")
st.write("Proyecto de Machine Learning de Noa Vargas. Con los datos de un debut, el modelo dice "
         "si se parece a los de idols menores de 18 años, para saber qué casos revisar primero.")

probar, graficas, glosario = st.tabs(["Probar el modelo", "Gráficas del proyecto", "Palabras clave"])

# ---------- Pestaña 1: probar el modelo ----------
with probar:
    # 2. El usuario rellena los datos del debut
    sexo = st.selectbox("Sexo", ["mujer", "hombre"])
    tipo = st.selectbox("Tipo de grupo", ["femenino", "masculino", "mixto", "sin_grupo"])
    pais = st.selectbox("País de nacimiento", ["Corea del Sur", "Japon", "China", "Estados Unidos", "Otro", "Desconocido"])
    empresas = datos["empresa"].value_counts()
    empresa = st.selectbox("Empresa", ["Desconocida"] + list(empresas[empresas >= 5].index))
    anio = st.slider("Año de debut", 1992, 2027, 2026)
    mes = st.slider("Mes de debut", 1, 12, 6)

    # 3. Historial de la empresa: sus debuts anteriores a esta fecha
    previos = datos[(datos["empresa"] == empresa) & (datos["debut"] < f"{anio}-{mes:02d}-01")]

    if st.button("Calcular", type="primary"):
        # 4. Crear una fila con las mismas columnas que usó el modelo al entrenar
        fila = pd.DataFrame([{
            "anio_debut": anio,
            "mes_debut": mes,
            "sin_grupo": int(tipo == "sin_grupo"),
            "tamano_grupo": np.nan,
            "anios_desde_debut_grupo": np.nan,
            "empresa_conocida": int(empresa != "Desconocida"),
            "empresa_debuts_previos": len(previos),
            "empresa_tasa_menores_previa": previos["menor"].mean() if len(previos) else np.nan,
            "sexo": sexo,
            "tipo_grupo": tipo,
            "pais": pais,
        }])
        fila = pd.get_dummies(fila, dtype=float).reindex(columns=config["columnas"], fill_value=0.0)

        # 5. Predecir y mostrar el resultado
        puntuacion = float(modelo.predict_proba(fila)[0, 1])
        umbral = config["umbral"]
        st.metric("Puntuación (de 0 a 1)", round(puntuacion, 2))
        st.progress(puntuacion)
        if puntuacion >= umbral:
            st.warning(f"Revisar con prioridad (pasa del umbral de {umbral})")
        else:
            st.success(f"Prioridad normal (no llega al umbral de {umbral})")
        st.write("Debuts anteriores de esta empresa en los datos:", len(previos))
        st.caption("La puntuación sirve para ordenar casos, no es una probabilidad real. "
                   "Una persona tiene que revisar cada caso.")

# ---------- Pestaña 2: gráficas ----------
GRAFICAS = [
    ("1. Limpieza de datos", "limpieza.png",
     "Empecé con 10.754 fichas de idols. Quité las que no tenían fecha de nacimiento o de debut, "
     "las de debut el 1 de enero (fecha poco fiable) y edades raras. Quedan 4.821."),
    ("2. Edad de debut", "edad_debut.png",
     "En rosa, los que debutaron con menos de 18 años: 976 de 4.821, un 20%. Es decir, 1 de cada 5."),
    ("3. Mujeres y hombres", "sexo.png",
     "Las mujeres debutan siendo menores más a menudo (24%) que los hombres (15%). "
     "Las rayitas negras son el margen de error (intervalo de confianza)."),
    ("4. País de nacimiento", "paises.png",
     "Los nacidos en Japón tienen más menores (34%). Los países en azul claro tienen menos de 30 idols, "
     "así que con ellos no se pueden sacar conclusiones."),
    ("5. La empresa", "historial_empresa.png",
     "Si una empresa ya debutó a muchos menores antes, es más probable que vuelva a hacerlo."),
    ("6. Comparación de modelos", "modelos.png",
     "Probé 7 modelos. XGBoost fue el mejor por poco. La línea de puntos es lo que sacaría alguien adivinando al azar (0,5)."),
    ("7. Curva ROC", "roc.png",
     "Cuanto más se separa la línea rosa de la gris (azar), mejor. El área bajo la línea rosa es el AUC: 0,66."),
    ("8. Matriz de confusión", "confusion.png",
     "De 190 menores del test, el modelo encontró 127. Pero también marcó a 324 adultos por error."),
    ("9. Qué variables pesan más", "importancia.png",
     "Lo que más usa el modelo: nacer en Japón, el historial de la empresa y el sexo. Que pese no significa que sea la causa."),
    ("10. Para qué sirve", "priorizar.png",
     "Si se revisa el 20% de casos con más puntuación, el 34% son menores. Revisando al azar serían el 20%."),
    ("11. KMeans (sin etiquetas)", "kmeans.png",
     "KMeans hace grupos de idols parecidos sin saber quién es menor. Un grupo de 160 idols tiene un 47% de menores."),
]

with graficas:
    for titulo, archivo, texto in GRAFICAS:
        st.subheader(titulo)
        st.image(str(RAIZ / "docs" / "img" / archivo))
        st.write(texto)
        st.divider()

# ---------- Pestaña 3: palabras clave ----------
with glosario:
    st.markdown("""
**Modelo supervisado:** aprende con ejemplos de los que ya sé la respuesta (menor o adulto).

**XGBoost:** el modelo que elegí. Hace muchos árboles de decisión pequeños, uno detrás de otro,
y cada uno intenta corregir los fallos del anterior.

**Árbol de decisión:** una serie de preguntas tipo "¿nació en Japón? → sí / no" hasta llegar a una respuesta.

**AUC:** nota del modelo entre 0,5 (adivinar al azar) y 1 (perfecto). El mío saca 0,66:
es mejor que el azar, pero no es perfecto.

**KMeans:** otra cosa distinta. Es un modelo *no supervisado*: agrupa idols parecidos sin saber quién es menor.

**Umbral:** a partir de qué puntuación digo "revisar con prioridad". El mío es 0,51.

**Recall (67%):** de todos los menores, cuántos encuentra el modelo.

**Precisión (28%):** de todos los avisos del modelo, cuántos son menores de verdad.

**Train y test:** entreno con los debuts más antiguos y pruebo con los más recientes,
para ver si funciona con casos que no ha visto.
""")
