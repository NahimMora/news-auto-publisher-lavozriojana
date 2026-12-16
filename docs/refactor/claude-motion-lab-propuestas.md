# Propuestas de documentación (NO aplicadas)

Entradas sugeridas para los documentos de producción. No se editaron
`docs/CURRENT_STATE.md`, `docs/BACKLOG` ni `docs/DECISIONS.md`: se aplican sólo
después de la aprobación visual del responsable.

## CURRENT_STATE (propuesta)

> **Visual Motion Lab (rama `claude/visual-motion-lab`, sin desplegar).** Motor
> experimental de Reels UM/DU con PixiJS 8 y Three.js dentro de Remotion
> (`remotion/src/lab`, composición `MotionLabReel`) y planificador semántico
> determinista (`lab/motion/planner.py`). Producción sigue usando `FormatReel`.
> Comparación ANTES/DESPUÉS en 6 noticias reales (2 holdout) con el mismo guion y
> voz. Estado: pendiente de aprobación visual del responsable.

## BACKLOG (propuesta)

- Tarjeta "fecha" sin día/mes ⇒ ficha destacada, no calendario vacío (holdout).
- Filtrar capturas de pantalla con texto en la galería de la nota fuente.
- Integrar el motor detrás de una variable por workflow
  (`FORMAT_REELS_RENDER_ENGINE=lab|format_reel`, default `format_reel`).
- Medir tiempo de render en el host de producción (hoy 45–65 s por Reel de 22 s
  con concurrencia 4) y su efecto sobre el render server y el disco C:.
- Pendientes del catálogo: viento, sol/UV, perímetro, rutas, serie temporal,
  documento, votación, deportes.

## DECISIONS (propuesta)

> **2026-12-16 — Motor gráfico del laboratorio.** Se eligió PixiJS 8 para foto
> con cámara 2.5D (`PerspectiveMesh`), clima y filtros (desplazamiento, blur,
> matriz de color), y Three.js para objetos con volumen real (provincia
> extruida del contorno IGN, monedas). Ambos se dibujan por cuadro desde el
> número de frame (sin ticker), con `delayRender`, semilla fija y liberación de
> recursos al desmontar. Alternativas: sólo DOM/CSS (insuficiente para clima y
> 3D), Lottie (no genera contenido desde datos), video de stock (no es la
> noticia). Riesgo: dependencia de WebGL en el render (`--gl=angle`).
