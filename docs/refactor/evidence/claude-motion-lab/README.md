# Evidencia — Visual Motion Lab

Estado: **pendiente de aprobación visual del responsable.** Nada de esto está
desplegado ni aprobado; no se afirma mejora de retención.

- Motor congelado: `bd6440a`. Holdout registrado en `f7a5444` (`holdout.json`)
  antes de renderizarlo; los dos casos holdout se renderizaron con ese código
  sin ninguna edición.
- `index.json`: versiones y hashes de los 6 casos. Por caso, `manifest.json`
  (insumo, medios, voz, plan, MP4 ANTES/DESPUÉS, comando) y `plan.json`.
- `budget.json`: libro de gasto de IA del laboratorio.
- Los MP4 no se suben al repositorio público (medios de terceros): están en el
  artefacto privado de comparación; sus SHA-256 están en cada manifiesto.

## Casos

| Caso | Tipo | Nota | Publicada | Holdout |
|---|---|---|---|---|
| `um-emiten-alerta-amarilla-por-tormentas-y-piden-pre` | UM | Alerta amarilla por tormentas y mosquitos | 12/12/2026 | no |
| `um-controlan-un-incendio-en-un-complejo-de-departam` | UM | Controlan incendio en complejo de departamentos | 12/12/2026 | no |
| `du-una-familia-tipo-necesito-737-000-para-cubrir-la` | DU | Canasta básica: $1.658.000 para no ser pobre | 11/12/2026 | no |
| `du-habilitan-tres-nuevos-centros-para-desechar-esco` | DU | Nuevos centros de transferencia de residuos | 11/12/2026 | no |
| `um-un-incendio-dano-una-vivienda-en-tuizon` | UM | Incendio en una vivienda de Tuizón | 13/12/2026 | **sí** |
| `du-cuotas-de-colegios-privados-alcanzan-los-500-mil` | DU | Cuotas de colegios privados llegan a 500 mil | 11/12/2026 | **sí** |

## Defectos observados en el holdout (no corregidos, a propósito)

1. **Cuotas de colegios, escena 4:** el tramo es una tarjeta "fecha" sin día ni
   mes explícitos ("habilitaron el pago de matrícula") y el calendario sale en
   blanco. Regla pendiente: sin fecha concreta, la tarjeta "fecha" no debe usar
   calendario (pasar a ficha destacada).
2. **Cuotas de colegios, escena 3:** el comparador muestra "500 MIL" contra
   "100 MIL" con rótulos del guion; es correcto respecto del guion, pero las
   etiquetas son largas y en mayúsculas pequeñas: legibilidad a revisar en
   el teléfono.
3. **Cuotas de colegios:** una foto de la galería es una captura con texto; en
   el fondo desenfocado se leen restos de titulares. Falta filtrar capturas de
   pantalla en la galería.
4. **Incendio en Tuizón:** Tuizón no está en el nomenclador, así que se aplicó
   la regla "sin nomenclador ⇒ foto + rótulos" (sin mapa) y la baliza del
   gancho. No se vio un defecto en la hoja de contactos; falta revisarlo en el
   teléfono.

## Defectos conocidos en los casos de desarrollo

- El encuadre de la provincia 3D gira hacia la derecha al final de la escena.
- Las monedas 3D son ilustrativas (no representan la escala del monto).
