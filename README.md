# Menores en el K-pop

Proyecto de Machine Learning de Noa Vargas (The Bridge). Predice si un idol debuta con menos de 18 años para ayudar a decidir **qué debuts revisar primero**.

**Demo en vivo:** [kpop-menores-noavargas.streamlit.app](https://kpop-menores-noavargas.streamlit.app)

## Contexto
En el K-pop muchos artistas debutan siendo adolescentes. Una ONG, un regulador o el equipo de protección de una agencia no puede revisar todos los debuts. El modelo los ordena para aprovechar mejor un tiempo limitado.

**Pregunta:** con lo que se sabe de un debut, ¿qué idols tienen más opciones de ser menores?

**Marco legal (según prensa):** desde 2014, los menores de 15 años tienen un máximo de 35 horas semanales y no pueden trabajar de 22:00 a 6:00. Desde agosto de 2025 las agencias deben nombrar un responsable de protección de jóvenes. Un estudio de 2026 con 16 exaprendices halló 15,9 años de media al empezar (muestra pequeña). Enlaces en [docs/fuentes.md](docs/fuentes.md).

## Datos y fuentes
| Fuente | Uso |
|---|---|
| [kdapi](https://github.com/castdrian/kdapi), recopilado de kpopping.com | Datos del proyecto: 10.754 idols y 3.107 grupos (1/11/2026) |
| [kpopnet.json](https://www.npmjs.com/package/kpopnet.json) | Solo verificación |
| [Wikidata](https://www.wikidata.org) | Solo verificación |
| [Banco Mundial](https://data.worldbank.org/country/korea-rep) | Prueba de variables extra |
| Prensa, ley y artículos académicos | Contexto |

**Verificación**
- Los archivos coinciden con GitHub byte a byte y con el texto de las fichas en 4.758 idols.
- kpopnet (425 idols): nacimiento igual en el 97,2%. Menor/adulto coincide en el 98,3% de 406.
- Wikidata (504 idols): nacimiento igual en el 90,1%. Menor/adulto coincide en el 97,6%.
- kpopping.com no permite el acceso automático, así que no se contrastó directamente. Las muestras no prueban que todos los datos sean correctos.

Detalle en [docs/fuentes.md](docs/fuentes.md).

## Limpieza
| Paso | Idols |
|---|---|
| Total | 10.754 |
| Con fecha de nacimiento y de debut | 4.872 |
| Sin debut el 1 de enero (fecha imprecisa) | 4.835 |
| Edad de debut entre 8 y 40 | 4.821 |

El **20,2%** debutó siendo menor.

![Edad de debut](docs/img/edad_debut.png)

## Variables
Once: sexo, tipo de grupo, país, año y mes de debut, sin grupo, tamaño del grupo, años desde el debut del grupo, empresa conocida, debuts previos de la empresa y proporción de menores en ellos. El historial usa solo debuts anteriores y se descartan empresas y grupos posteriores al debut.

## Análisis
- Mujeres 23,9% (IC 95%: 22,3 a 25,5) y hombres 15,1% (13,6 a 16,6).
- Nacidos en Japón 34,4% (308 idols), Corea del Sur 19,0% (ANOVA para Japón, p = 1,5e-10).
- Otros países: Tailandia 33,3% (33), Estados Unidos 26,5% (102), China 22,6% (124), Canadá 20,0% (15), Filipinas 18,8% (16), Taiwán 18,5% (27), Hong Kong 14,3% (14), Australia 8,3% (12), Vietnam 20,0% (10), otros 17,1% (76). Con menos de 30 idols no se puede concluir.
- Doble origen según la ficha: coreano-estadounidense 29,1% (79 idols, IC 95%: 19,0 a 39,2), coreano-japonés 35,0% (20), coreano-canadiense 22,2% (9), coreano-australiano 0% (8), coreano-chino 20,0% (5). Son muestras pequeñas y no equivale a tener dos pasaportes.
- Historial de la empresa: Mann-Whitney, p = 9,5e-26 (1.682 idols).
- Asociaciones, no causas. Con tantas pruebas, un p-valor cercano a 0,05 no basta.

![Países](docs/img/paises.png)

![Historial de la empresa](docs/img/historial_empresa.png)

## Metodología
1. Corte temporal desde 1992: 3.071 debuts para entrenar, 768 para validar y 960 para el test. Así se evalúa con debuts más recientes.
2. Pipeline con imputación por mediana, escalado, SelectKBest y modelo.
3. GridSearchCV con 5 particiones y métrica AUC.
4. `class_weight` o `scale_pos_weight` para el desbalanceo en los modelos que lo permiten.
5. El modelo y el umbral se eligen en validación. El test no se usa para elegir.
6. KMeans y PCA como análisis no supervisado.

## Resultados
| Modelo | AUC validación cruzada | AUC entrenamiento | AUC validación |
|---|---|---|---|
| xgboost | 0.617 | 0.661 | 0.680 |
| random_forest | 0.616 | 0.731 | 0.678 |
| gradient_boosting | 0.628 | 0.680 | 0.650 |
| svm | 0.632 | 0.670 | 0.641 |
| arbol | 0.601 | 0.652 | 0.635 |
| logistica | 0.635 | 0.635 | 0.630 |
| knn | 0.621 | 0.697 | 0.622 |

![Modelos](docs/img/modelos.png)

El final es **XGBoost** (umbral 0.51). Random forest queda casi igual. SVM no podía ser el final porque no da probabilidades.

**Test (960 debuts, 190 menores)**
| Métrica | Valor |
|---|---|
| AUC | 0.662 (IC 95%: 0.619 a 0.703) |
| Balanced accuracy | 0.624 |
| Menores encontrados | 127 de 190 (67%) |
| Precisión en menores | 28% |
| Adultos señalados por error | 324 de 770 (42%) |

![ROC](docs/img/roc.png) ![Confusión](docs/img/confusion.png)

**Para priorizar:** revisando el 20% con más puntuación, el 34,4% son menores (media 19,8%) y se encuentra el 34,7% de todos ellos.

### Importancia de variables
| Variable | Importancia |
|---|---|
| pais_Japon | 0.231 |
| empresa_tasa_menores_previa | 0.211 |
| sexo_hombre | 0.165 |
| empresa_conocida | 0.136 |
| pais_Corea del Sur | 0.116 |
| tipo_grupo_femenino | 0.093 |
| empresa_debuts_previos | 0.048 |
| sexo_mujer | 0.000 |

![Importancia](docs/img/importancia.png)

### Análisis adicional
- **Evolución:** de 33,0% de menores (1995-1999, 103 idols) a 17,8% (2010-2014); después, entre 17,7% y 21,0%.
- **Ley de 2014:** 18,1% antes y 20,1% después, con intervalos solapados. La edad de debut no cambia de forma clara (Mann-Whitney, p = 0,096).
- **Robustez:** quitar el historial de la empresa baja el AUC de validación de 0,680 a 0,643. El año no aporta.
- **Grupos ya vistos:** sin ellos (908 idols del test), el AUC del modelo final pasa de 0,662 a 0,659.
- **Banco Mundial:** con sus indicadores el AUC de validación baja de 0,680 a 0,668, así que no se usan.

### No supervisado
KMeans probó de 2 a 7 grupos. La mejor silueta es 0,329 con 7, el máximo probado. Un grupo de 160 idols tiene un 47,5% de menores. PCA con dos componentes explica el 29,1%.

## Conclusiones
- El historial de la empresa, el sexo y el país aportan información.
- El modelo ordena mejor que el azar, pero la señal es modesta: sirve para priorizar, no para decidir.
- El valor económico no se ha calculado porque faltan costes reales de revisión.

## Limitaciones
- Datos de una web de fans, con muchos vacíos y algunas fechas erróneas.
- Idols de un mismo grupo no son independientes: 26 grupos tienen miembros en entrenamiento y en test, y el intervalo bootstrap no lo tiene en cuenta.
- `tamano_grupo` usa el historial completo del grupo, aunque el modelo final no la selecciona.
- Las tasas cambian con el tiempo y no se conoce la situación de cada persona.

## Presentaciones
- Datos y modelo (técnica, de apoyo): [Google Slides](https://docs.google.com/presentation/d/1D8Y6dLG0bLliHoXqj4fUEdhzsgWG5Bn4bi8U0vhu5ag/edit?usp=sharing) · [PDF](docs/ds.pdf)
- Negocio (la que se presenta): [Google Slides](https://docs.google.com/presentation/d/1cyLA6T45JNv4rXBJ4XYeLr53JKS_y04ICn3L8PgK1LE/edit?usp=sharing) · [PDF](docs/negocio.pdf)

## Estructura
- `data`: crudos, procesados, train y test.
- `notebooks`: fuentes, limpieza y EDA, entrenamiento y evaluación, verificación de fuentes, análisis adicional, países y modelos guardados.
- `src`: código. `models`: modelos. `app_streamlit`: demo. `docs`: memoria, fuentes, imágenes y presentaciones.

## Ejecutar
```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src/data_processing.py
.venv\Scripts\python src/training.py
.venv\Scripts\python src/evaluation.py
.venv\Scripts\python -m streamlit run app_streamlit/app.py
```
Datos: licencia MIT del repositorio kdapi. kpopping.com tiene sus propias condiciones.
