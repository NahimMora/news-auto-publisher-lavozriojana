# Laboratorio de placas IG (ig-lab/1)

Comparativa reproducible de la placa de Instagram 1080×1350 sobre 16 noticias reales.

- ANTES: `AutomaticInstagramCardV2` con exactamente los pasos de producción
  (`instagram_props_v2` → `_apply_growth_rules` → foco de foto → `rotation_layout`), flags
  de producción `VISUAL_STYLE_VERSION=v2`, `GROWTH_IMAGE_RULES_ENABLED=true`,
  `T02_LAYOUT_ROTATION_ENABLED=true`.
- DESPUÉS: `IgCardLab` (remotion/src/lab/IgCardLab.tsx) con props de `lab/ig/planner.py`.
  Mismo titular, bajada, destacados, localidad y foto; cambia el diseño según la semántica:
  `duro` (policiales/sensibles, sin emojis), `dato` (cifra del titular protagonista),
  `servicio` (información útil, dos variantes estables por nota), `portada` (tapa de revista).

Reproducir: `python -m lab.ig.run` (aislado como lab/motion; bajada/localidad en caché).
Las imágenes no se versionan (fotos de terceros): están en el artefacto privado.
Estado: pendiente de aprobación visual del responsable. Producción no cambia.
