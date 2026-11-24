# Memoria

## Objetivo
Predecir si un idol debuta con menos de 18 años para priorizar revisiones. No mide explotación.

## Datos
Ver [fuentes](fuentes.md). De 10.754 idols quedan 4.821 con nacimiento y debut válidos, edad entre 8 y 40, y debut que no sea 1 de enero (fecha imprecisa).

## Variables
Sexo, tipo de grupo, país, año y mes de debut, tamaño del grupo, años desde el debut del grupo, sin grupo, empresa conocida, debuts previos de la empresa y proporción de menores en ellos. Las empresas y grupos posteriores al año de debut se descartan. Para modelar se usan debuts desde 1992.

## Modelos
Siete supervisados con Pipeline y GridSearchCV, y KMeans con PCA. Final: XGBoost, por AUC en validación.

## Resultado en test (960 debuts)
AUC 0,662 (IC 95%: 0,619 a 0,703), balanced accuracy 0,624, recall de menores 0,67 y precisión 0,28.

## Limitaciones
Fechas con errores, valores desconocidos, idols de un mismo grupo no independientes y posible sesgo de la web. `tamano_grupo` usa el historial completo del grupo, aunque el modelo final no la selecciona. El intervalo bootstrap trata a los idols como independientes.
