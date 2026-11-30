import pickle
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent.parent
sys.path.append(str(RAIZ / "src"))
from training import matriz

st.set_page_config(page_title="Menores en el K-pop", page_icon="🎤", layout="wide")

PAISES = {"Corea del Sur": "Corea del Sur", "Japon": "Japón", "China": "China",
          "Estados Unidos": "Estados Unidos", "Otro": "Otro país", "Desconocido": "Desconocido"}
TIPOS = {"femenino": "Grupo femenino", "masculino": "Grupo masculino",
         "mixto": "Grupo mixto", "sin_grupo": "Solista / sin grupo"}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


@st.cache_resource
def carga_modelo():
    with open(RAIZ / "models" / "final_model.pkl", "rb") as f:
        modelo = pickle.load(f)
    with open(RAIZ / "models" / "config.pkl", "rb") as f:
        config = pickle.load(f)
    return modelo, config


@st.cache_data
def carga_datos():
    return pd.read_csv(RAIZ / "data" / "processed" / "idols.csv", parse_dates=["debut"])


@st.cache_data
def puntuaciones_test():
    # puntuaciones del test para situar cada caso entre los debuts recientes
    modelo, config = carga_modelo()
    test = pd.read_csv(RAIZ / "data" / "test" / "test.csv")
    return np.sort(modelo.predict_proba(matriz(test, config["columnas"]))[:, 1])


def num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def pct(x):
    return f"{x * 100:.0f}%"


modelo, config = carga_modelo()
datos = carga_datos()
umbral = config["umbral"]
tasa_base = datos["menor"].mean()

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
html, body, [class*="st-"], .stMarkdown, button, input { font-family: 'Plus Jakarta Sans', sans-serif; }
.block-container { padding-top: 2rem; max-width: 1150px; }
.hero {
  background: linear-gradient(120deg, #1F1630 0%, #4A1D4F 55%, #FF1A44 130%);
  border-radius: 24px; padding: 2.4rem 2.6rem; color: #fff; margin-bottom: 1.6rem;
  position: relative; overflow: hidden;
}
.hero::after {
  content: ""; position: absolute; right: -60px; top: -60px; width: 260px; height: 260px;
  border-radius: 50%; background: radial-gradient(circle, rgba(255,26,68,.55), transparent 70%);
}
.hero .tag { display: inline-block; font-size: .75rem; letter-spacing: .12em; font-weight: 700;
  text-transform: uppercase; background: rgba(255,255,255,.14); padding: .3rem .75rem; border-radius: 999px; }
.hero h1 { color: #fff; font-size: 2.5rem; font-weight: 800; line-height: 1.1; margin: .8rem 0 .5rem; padding: 0; }
.hero p { color: rgba(255,255,255,.82); font-size: 1.05rem; margin: 0; max-width: 640px; }
.card { background: #fff; border: 1px solid #F1DDE3; border-radius: 20px; padding: 1.5rem 1.6rem;
  box-shadow: 0 8px 28px rgba(31,22,48,.06); }
.score-card .label { font-size: .8rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: #8A7790; }
.score-card .score { font-size: 4.2rem; font-weight: 800; line-height: 1; margin: .4rem 0 .8rem; }
.badge { display: inline-flex; align-items: center; gap: .45rem; font-weight: 700; padding: .45rem 1rem;
  border-radius: 999px; font-size: .95rem; }
.alta .score { color: #FF1A44; }
.alta .badge { background: #FFE3E9; color: #C0002A; }
.normal .score { color: #1F1630; }
.normal .badge { background: #E8F6EE; color: #1E7A47; }
.gauge { position: relative; height: 14px; border-radius: 999px; background: #F4ECEF; margin: 1.6rem 0 .5rem; }
.gauge .fill { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 999px;
  background: linear-gradient(90deg, #FFB3C1, #FF1A44); }
.normal .gauge .fill { background: linear-gradient(90deg, #C9C2D6, #6E5F80); }
.gauge .mark { position: absolute; top: -6px; width: 3px; height: 26px; background: #1F1630; border-radius: 2px; }
.gauge-legend { display: flex; justify-content: space-between; font-size: .8rem; color: #8A7790; }
.stats { display: grid; grid-template-columns: 1fr 1fr; gap: .9rem; margin-top: 1rem; }
.stat { background: #FFF6F8; border-radius: 16px; padding: 1rem 1.1rem; }
.stat .v { font-size: 1.6rem; font-weight: 800; color: #1F1630; }
.stat .t { font-size: .85rem; color: #6B5A70; line-height: 1.35; margin-top: .15rem; }
.note { font-size: .82rem; color: #8A7790; margin-top: 1rem; line-height: 1.45; }
.section-title { font-size: 1.15rem; font-weight: 800; color: #1F1630; margin: 0 0 .9rem; }
.bars .row { display: grid; grid-template-columns: 210px 1fr 54px; align-items: center; gap: .8rem; margin: .55rem 0; }
.bars .name { font-size: .9rem; color: #3D2F45; text-align: right; }
.bars .track { background: #F4ECEF; border-radius: 999px; height: 12px; overflow: hidden; }
.bars .bar { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #FFB3C1, #FF1A44); }
.bars .bar.gris { background: #C9C2D6; }
.bars .val { font-weight: 700; font-size: .9rem; color: #1F1630; }
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: .9rem; margin-bottom: 1.2rem; }
.kpi { background: #fff; border: 1px solid #F1DDE3; border-radius: 18px; padding: 1.1rem 1.2rem; }
.kpi .v { font-size: 2rem; font-weight: 800; color: #FF1A44; }
.kpi .t { font-size: .85rem; color: #6B5A70; line-height: 1.35; }
.footer { text-align: center; color: #8A7790; font-size: .82rem; margin-top: 2.5rem; padding-top: 1.2rem;
  border-top: 1px solid #F1DDE3; }
div[data-testid="stTabs"] button p { font-size: 1rem; font-weight: 600; }
@media (max-width: 800px) { .kpis { grid-template-columns: 1fr 1fr; } .hero h1 { font-size: 1.9rem; }
  .bars .row { grid-template-columns: 130px 1fr 48px; } }
</style>
""")

st.html(f"""
<div class="hero">
  <span class="tag">Proyecto de Machine Learning · Noa Vargas</span>
  <h1>¿Quién debuta en el K-pop siendo menor?</h1>
  <p>Introduce los datos de un debut y el modelo indica si se parece a los de idols menores de 18 años,
  para decidir qué casos revisar primero. En los datos, {pct(tasa_base)} de los idols debutó siendo menor.</p>
</div>
""")

tab_eval, tab_modelo = st.tabs(["Evaluar un debut", "Cómo funciona el modelo"])

with tab_eval:
    izq, der = st.columns([5, 6], gap="large")

    with izq:
        with st.container(border=True):
            st.html('<div class="section-title">Datos del debut</div>')
            c1, c2 = st.columns(2)
            sexo = c1.radio("Sexo", ["mujer", "hombre"], format_func=str.capitalize, horizontal=True)
            tipo = c2.selectbox("Tipo de grupo", list(TIPOS), format_func=TIPOS.get)
            pais = st.selectbox("País de nacimiento", list(PAISES), format_func=PAISES.get)
            empresas = datos["empresa"].value_counts()
            empresa = st.selectbox("Empresa", ["Desconocida"] + list(empresas[empresas >= 5].index),
                                   help="Empresas con al menos 5 idols en los datos.")
            c3, c4 = st.columns(2)
            anio = c3.number_input("Año de debut", 1992, 2027, 2026, step=1)
            mes = c4.selectbox("Mes de debut", range(1, 13), index=5, format_func=lambda m: MESES[m - 1].capitalize())

    previos = datos[(datos["empresa"] == empresa) & (datos["debut"] < f"{anio}-{mes:02d}-01")]
    tasa_empresa = previos["menor"].mean() if len(previos) else np.nan
    fila = pd.DataFrame([{
        "anio_debut": anio, "mes_debut": mes, "sin_grupo": int(tipo == "sin_grupo"),
        "tamano_grupo": np.nan, "anios_desde_debut_grupo": np.nan,
        "empresa_conocida": int(empresa != "Desconocida"), "empresa_debuts_previos": len(previos),
        "empresa_tasa_menores_previa": tasa_empresa,
        "sexo": sexo, "tipo_grupo": tipo, "pais": pais}])
    p = float(modelo.predict_proba(matriz(fila, config["columnas"]))[:, 1][0])
    alta = p >= umbral
    percentil = np.searchsorted(puntuaciones_test(), p) / len(puntuaciones_test())

    if empresa == "Desconocida":
        stat_empresa = ('<div class="v">—</div><div class="t">Empresa desconocida: el modelo no usa su historial</div>')
    elif len(previos) == 0:
        stat_empresa = ('<div class="v">0</div><div class="t">debuts previos de esta empresa en los datos</div>')
    else:
        stat_empresa = (f'<div class="v">{pct(tasa_empresa)}</div><div class="t">de menores en los '
                        f'{len(previos)} debuts previos de la empresa (media {pct(tasa_base)})</div>')

    with der:
        st.html(f"""
        <div class="card score-card {'alta' if alta else 'normal'}">
          <div class="label">Puntuación del modelo</div>
          <div class="score">{num(p)}</div>
          <span class="badge">{'● Revisar con prioridad' if alta else '● Prioridad normal'}</span>
          <div class="gauge">
            <div class="fill" style="width:{p * 100:.1f}%"></div>
            <div class="mark" style="left:calc({umbral * 100:.1f}% - 1px)" title="Umbral"></div>
          </div>
          <div class="gauge-legend"><span>0</span><span>Umbral {num(umbral)}</span><span>1</span></div>
          <div class="stats">
            <div class="stat"><div class="v">{pct(percentil)}</div>
              <div class="t">de los debuts recientes del test tienen una puntuación más baja</div></div>
            <div class="stat">{stat_empresa}</div>
          </div>
          <div class="note">La puntuación ordena casos; no es la probabilidad real de que sea menor.
          Una persona debe revisar siempre cada caso.</div>
        </div>
        """)

with tab_modelo:
    st.html(f"""
    <div class="kpis">
      <div class="kpi"><div class="v">0,662</div><div class="t">AUC en test (IC 95%: 0,619 a 0,703)</div></div>
      <div class="kpi"><div class="v">67%</div><div class="t">de los menores del test detectados (recall)</div></div>
      <div class="kpi"><div class="v">28%</div><div class="t">de los avisos son menores (precisión)</div></div>
      <div class="kpi"><div class="v">−42%</div><div class="t">revisiones por menor encontrado: 2,9 frente a 5,1 al azar</div></div>
    </div>
    """)
    a, b = st.columns(2, gap="large")
    importancias = [("País: Japón", .231), ("Menores previos de la empresa", .211), ("Sexo: hombre", .165),
                    ("Empresa conocida", .136), ("País: Corea del Sur", .116), ("Grupo femenino", .093),
                    ("Debuts previos de la empresa", .048)]
    filas = "".join(f'<div class="row"><div class="name">{n}</div><div class="track">'
                    f'<div class="bar" style="width:{v / .231 * 100:.0f}%"></div></div>'
                    f'<div class="val">{num(v, 3)}</div></div>' for n, v in importancias)
    with a:
        st.html(f'<div class="card"><div class="section-title">Qué pesa más en XGBoost</div>'
                f'<div class="bars">{filas}</div>'
                f'<div class="note">Importancia no significa causa.</div></div>')
    with b:
        st.html("""
        <div class="card"><div class="section-title">Revisando el 20% con más puntuación</div>
          <div class="bars">
            <div class="row"><div class="name">Con el modelo</div><div class="track">
              <div class="bar" style="width:100%"></div></div><div class="val">34,4%</div></div>
            <div class="row"><div class="name">Al azar</div><div class="track">
              <div class="bar gris" style="width:57.6%"></div></div><div class="val">19,8%</div></div>
          </div>
          <div class="note">Porcentaje de menores entre los casos revisados en el test (960 debuts recientes).
          Modelo final: XGBoost con Pipeline y GridSearchCV, entrenado con debuts anteriores y evaluado con los más recientes.</div>
        </div>
        """)

st.html("""
<div class="footer">Datos: kdapi (kpopping.com), verificados con kpopnet y Wikidata ·
Herramienta para priorizar revisiones, no para decidir sobre una persona.</div>
""")
