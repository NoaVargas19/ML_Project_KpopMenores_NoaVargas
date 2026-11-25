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
