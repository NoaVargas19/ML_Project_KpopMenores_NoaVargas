# Menores en el K-pop
Proyecto de Machine Learning de Noa Vargas. Predice si un idol debuta con menos de 18 años.

## Estructura
`data`, `notebooks`, `src`, `models`, `app_streamlit` y `docs`.

## Ejecutar
```
python -m venv .venv
.venv\Scripts\python -m pip install -r app_streamlit/requirements.txt
.venv\Scripts\python src/data_processing.py
.venv\Scripts\python src/training.py
.venv\Scripts\python src/evaluation.py
.venv\Scripts\python -m streamlit run app_streamlit/app.py
```
Fuentes y verificación en [docs/fuentes.md](docs/fuentes.md).
