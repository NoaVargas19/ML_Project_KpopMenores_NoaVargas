# Memoria

## 1. Problema y objetivo
Predecir si un idol debuta con menos de 18 años (la edad de la Convención de la ONU; en Corea la mayoría de edad legal es 19) para priorizar revisiones de quienes protegen a menores. Es clasificación binaria desbalanceada (20,2% de menores).

## 2. Datos
Fuentes y verificación en [fuentes.md](fuentes.md). De 10.754 idols quedan 4.821.

## 3. Decisiones
- **Fuga de información:** no se usan edad, fecha de nacimiento, visitas, premios ni actividad posterior. El historial de empresa solo mira atrás.
- **Corte temporal:** se entrena con debuts antiguos y se prueba con los recientes, que es como se usaría.
- **Fechas del 1 de enero:** se descartan porque suelen indicar que solo se conoce el año.
- **Métrica:** AUC para elegir el modelo, porque con clases desbalanceadas la accuracy engaña. Balanced accuracy para elegir el umbral.

## 4. Modelos
Logística, árbol, random forest, gradient boosting, XGBoost, KNN y SVM, con Pipeline y GridSearchCV. Final: XGBoost, por AUC en validación (0,680), con umbral 0,51. Random forest queda en 0,678: la diferencia es pequeña. SVM no podía ser el final porque no da probabilidades.

| Modelo | AUC validación cruzada | AUC entrenamiento | AUC validación |
|---|---|---|---|
| xgboost | 0.617 | 0.661 | 0.680 |
| random_forest | 0.616 | 0.731 | 0.678 |
| gradient_boosting | 0.628 | 0.680 | 0.650 |
| svm | 0.632 | 0.670 | 0.641 |
| arbol | 0.601 | 0.652 | 0.635 |
| logistica | 0.635 | 0.635 | 0.630 |
| knn | 0.621 | 0.697 | 0.622 |

En validación cruzada los modelos quedan entre 0,601 y 0,635, muy parecidos. Ninguno destaca con claridad, así que la poca señal está en los datos.

## 5. Resultado en test (960 debuts)
AUC 0,662 (IC 95%: 0,619 a 0,703) y balanced accuracy 0,624. Encuentra 127 de los 190 menores (67%), el 28% de los avisos son menores y señala por error a 324 de 770 adultos (42%). Revisando el 20% con más puntuación, el 34,4% son menores frente al 19,8% de media.

## 6. Interpretación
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

Importancia no significa causa.

## 7. No supervisado
KMeans probó de 2 a 7 grupos. La mejor silueta es 0,329 con 7, el máximo probado. Un grupo de 160 idols tiene un 47,5% de menores. PCA explica el 29,1% de la varianza con dos componentes.

## 8. Uso y negocio
La app ordena los casos y avisa. Una persona revisa siempre. Con el modelo hacen falta 2,9 revisiones por cada menor encontrado, frente a 5,1 al azar (un 42% menos). No se calcula el ROI en dinero porque falta el coste real de una revisión.

Demo: [kpop-menores-noavargas.streamlit.app](https://kpop-menores-noavargas.streamlit.app)

## 9. Limitaciones y siguientes pasos
Fechas con errores, vacíos, grupos compartidos entre entrenamiento y test (26), sesgo de la web. Lo siguiente sería usar datos oficiales y más historial de empresas.

## 10. Ampliación
`04_Verificacion_Fuentes.ipynb` repite las comprobaciones con código. `05_Analisis_Adicional.ipynb` estudia la evolución, la ley de 2014, las empresas, la robustez y el Banco Mundial. Conclusión: la ley no muestra un cambio claro con estos datos, y ninguna fuente extra mejora el modelo.

## 11. Presentaciones
- Negocio, la que se presenta (10 diapositivas): [negocio.pdf](negocio.pdf) · [negocio.pptx](negocio.pptx)
- Datos y modelo, la técnica, de apoyo para las preguntas (12 diapositivas): [ds.pdf](ds.pdf) · [ds.pptx](ds.pptx)
