# Fuentes y verificación

| Fuente | Para qué | Enlace |
|---|---|---|
| kdapi (licencia MIT del repositorio) | Datos del proyecto: `idols.json`, `groups.json`, `metadata.json` (versión del 1/11/2026) | https://github.com/castdrian/kdapi |
| kpopping.com | Web de la que kdapi recopila los datos | https://kpopping.com |
| kpopnet.json 2.0.5 (CC0) | Solo para verificar | https://www.npmjs.com/package/kpopnet.json |
| Wikidata | Solo para verificar | https://www.wikidata.org |

## Tres comprobaciones
1. **Integridad.** Los tres archivos coinciden byte a byte con GitHub (hash git). En 4.758 idols, la fecha de nacimiento y la de debut coinciden con el texto de la propia ficha, sin diferencias.
2. **kpopnet.json.** 425 idols emparejados por nombre artístico y nombre real: el nacimiento coincide en el 97,2%. En 406 con fecha de debut, coincide el día exacto en el 74,4%, menos de un mes en el 88,7% y menos de un año en el 94,6%. La etiqueta menor/adulto coincide en el 98,3% (7 diferencias).
3. **Wikidata.** 504 idols emparejados por nombre, nombre coreano y sexo: el nacimiento coincide en 454 (90,1%). La etiqueta menor/adulto coincide en el 97,6% (12 diferencias). Parte de las diferencias parecen personas distintas con el mismo nombre.

## Lo que no se puede asegurar
- No se ha comprobado cada dato de las 4.821 personas; las comprobaciones 2 y 3 cubren muestras y pueden repetir idols.
- kpopping.com bloquea el acceso automático, así que no se ha podido contrastar directamente. Se puede revisar a mano abriendo el `profileUrl` de `data/raw/idols.json`.
- kpopnet y kdapi podrían compartir datos de origen. Las condiciones de kpopping.com deben consultarse antes de publicar.
- Hay discrepancias reales de fechas y no se ha corregido ninguna.

## Cómo se obtuvieron
1. Descarga directa de los tres JSON desde GitHub (rama principal) el 24/11/2026.
2. `src/data_processing.py` convierte los JSON en tabla y une idols y grupos por identificador.
3. Limpieza: de 10.754 a 4.872 con las dos fechas, 4.835 sin debut el 1 de enero y 4.821 con edad entre 8 y 40.

| Campo original | Variable del proyecto |
|---|---|
| `physicalInfo.birthDate` | nacimiento |
| `careerInfo.debutDate` | debut |
| etiqueta "Idols born in ..." | pais |
| `company.history` (primera, hasta el año de debut) | empresa |
| `groups` (primero, hasta el año de debut) | grupo |
| `groups.json` | tipo y tamaño del grupo, debut del grupo |

## Más comprobaciones
El notebook `04_Verificacion_Fuentes.ipynb` repite las comprobaciones de las fichas, kpopnet y Wikidata con código, y añade una cuarta: el año de inicio de carrera de Wikidata coincide con el de debut en el 80,1% de 413 idols, y en el 86,2% con un año o menos de diferencia. El inicio de carrera puede ser anterior al debut oficial.

| Fuente | Para qué | Enlace |
|---|---|---|
| Banco Mundial (población 0-14, paro juvenil, PIB, internet) | Prueba de variables extra | https://data.worldbank.org/country/korea-rep |

## Contexto (leyes, prensa y estudios)
Leídas el 25/11/2026. Son citas de contexto, no datos del modelo.

| Fuente | Qué aporta |
|---|---|
| [The Korea Times, 22/10/2026](https://www.koreatimes.co.kr/entertainment/k-pop/20261022/cover-story-kids-on-stage-how-young-is-too-young-to-debut-in-k-pop) | Menores de 15: 35 horas semanales y sin trabajo de 22:00 a 6:00. No hay sanción directa por incumplir las horas; multa de hasta 10 millones de wones por no corregir. |
| [Soompi, 9/7/2014](https://www.soompi.com/article/627343wpp/agencies-react-to-new-35-hour-work-week-law-for-child-entertainers) | Entrada en vigor del límite de 35 horas (29/7/2014), 40 para mayores de 15. |
| [Asia Business Daily, 1/8/2025](https://view.asiae.co.kr/en/article/2025073119340323449) | Responsable de protección de jóvenes obligatorio desde agosto de 2025. |
| [The Kyunghyang Shinmun, 30/9/2026](https://www.khan.co.kr/en/article/202609302306017/) | 16 exaprendices: 15,9 años de media al empezar (muestra pequeña). |
| [The Korea Times, 1/12/2025](https://www.koreatimes.co.kr/entertainment/k-pop/20251201/why-teen-k-pop-trainee-numbers-are-dropping-despite-greater-investment) | 1.170 aprendices en 2022 frente a 1.895 en 2020 (KOCCA). |
| [New Straits Times, 17/8/2026](https://www.nst.com.my/amp/lifestyle/groove/2026/08/1513161/showbiz-beyond-bts-why-82pct-k-pop-groups-disband-within-decade) | Estudio de 1.182 grupos: el 18% llega a 10 años. |
| [An, Chairin (2025)](https://scholarworks.sookmyung.ac.kr/item/ea7475bc-b89a-4082-bf07-dadacd1936a3) | Artículo académico sobre la falta de protección laboral de los idols. DOI 10.1080/10632921.2025.2504979 |
| [The Regulatory Review, 18/4/2026](https://www.theregreview.org/2026/04/18/seminar-k-pops-global-rise-tests-labor-protections/) | Resumen de estudios sobre protección laboral. |

## Cómo y por qué se recluta a menores
Releídas el 26/11/2026 para la diapositiva de contexto. Kyunghyang Shinmun y The Korea Times de 2025 se leyeron en traducciones al inglés.

| Fuente | Qué aporta |
|---|---|
| The Korea Times, 1/12/2025 | Las agencias eligen aprendices por audiciones y los forman en canto, baile e idiomas. Jornada de 9 de la mañana a unas 10 de la noche en una gran agencia. Un trabajador del sector: pasados los 20, muchos se sienten demasiado mayores. Formar aprendices es una inversión cara. |
| The Kyunghyang Shinmun, 30/9/2026 | 16 exaprendices: empezaron con 15,9 años de media; la más joven, con 12,2. Practicaban a diario de 10 de la mañana a 10 de la noche. |
| The Korea Times, 22/10/2026 | El crítico Jung Duk-hyun: la carrera de un idol es corta y debutar joven da más tiempo. Corea no fija una edad mínima de debut. |

El dato de Statista sobre edades de aprendices no se usa porque la página no se pudo leer. Las cifras de la ley provienen de prensa, no del texto legal.

## Países y doble origen
`06_Paises_DobleOrigen.ipynb` usa el país de nacimiento y la descripción de las fichas de kdapi, y las nacionalidades (P27) de Wikidata, descargadas el 25/11/2026. De 602 idols emparejados (nombre, sexo y fecha), 19 tienen varias nacionalidades. Wikidata no distingue bien las antiguas de las actuales.

## BTS como ejemplo
Los miembros de BTS no tienen fechas en kdapi. Sus nacimientos (P569) y la fundación del grupo (P571, 13/6/2013) se descargaron de Wikidata el 27/11/2026 en `data/raw/verificacion/bts_wikidata.csv` y se usan en el notebook 02: 3 de 7 debutaron siendo menores (Jung Kook, V y Jimin). Que debutar joven ya no es tabú lo dice el crítico Jung Duk-hyun en The Korea Times (22/10/2026).

## Mayoría de edad
El proyecto usa 18 años, la edad que la Convención de la ONU sobre los Derechos del Niño toma como fin de la infancia. En Corea del Sur la mayoría de edad legal es 19 años según el Código Civil (consultado en Wikipedia, "Age of majority", 27/11/2026). En Japón es 18 desde 2022 y en China también 18; no es cierto que en la mayoría de Asia sea 21. Con un corte en 19 años, el 30,6% de los debuts desde 1992 serían de menores (notebook 05, Otras edades de corte).
