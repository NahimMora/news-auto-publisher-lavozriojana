# Cierre LOW · 13/12/2026

[Revisión conjunta](FINAL-REVIEW.md) · [Pruebas](03-LOW-REPORT.md) · [Archivos](03-FILES.md). Apto para revisión técnica. Despliegue bloqueado. Los cortes siguientes conservan el estado de cada etapa.

## MEDIUM · rama aislada, integración bloqueada
[Informe](02-MEDIUM-REPORT.md) · [Resultados](02-RESULTS.json) · [Traspaso](02-HANDOFF.md) · [Revisión](FINDINGS.md). Se conserva el corte anterior como histórico. LOW autorizado el 13/12. Se conserva el orden cronológico de la evidencia.

# Auditoría HIGH · La Voz Riojana · 12/12/2026

**Actualización del 12/12 · M0 completado para QA aislada.** [Conciliación M0](M0.md) · [Revisión de prioridades](M0-REVIEW.md) · [Handoff vigente](01-HANDOFF.md). Las referencias HIGH siguientes son históricas. La rama de implementación es base/refactor-editorial-2026-12-m0.

**Etapa HIGH documentada. MEDIUM pendiente de aprobación.** No desplegar este árbol sobre el checkout operativo. Hay discrepancias entre ramas y P0 sin resolver. Único cambio funcional del perfil en esta rama, desactivación del carrusel matutino. No se cambió el supervisor.

|Leer en orden|Qué permite revisar|
|---|---|
|[Informe](01-HIGH-REPORT.md) · [matriz A01–22](FINDINGS.md)|Recorrido, prioridades y limitaciones|
|[Baseline](01-BASELINE.json) · [reproducción](measure.py) · [pruebas y fallos](QA.md)|Definiciones en el informe, cortes 7/30/60/90 días|
|[Módulos](MODULES.md) · [llamadas](CALLS.md) · [fuentes y canales](SOURCES.md)|Código, activos, configuración, cobertura y referencias externas|
|[Decisiones](01-DESIGN.md) · [casos](golden.json) · [piloto](pilot.py)|Ficha, costos, validación, investigación y experimentos|
|[Dirección visual](VISUAL.md) · [galería](galeria.html)|Observación de outputs y ocho prototipos offline|
|[Contrato](CONTRACT.md) · [fixture](contract.json) · [reproducción](check.py)|C1–3 compartidos. SHA-256 abreviado del contrato y fixture en el árbol de trabajo f2c24c7a7d1fb6f y eb5623b9d8d61ac respectivamente, dependientes de finales de línea|
|[Web HIGH](https://github.com/NahimMora/lavozriojana-news-app/tree/docs/refactor-editorial-2026-12/docs/refactor/evidence) · [auditoría web](https://github.com/NahimMora/lavozriojana-news-app/blob/docs/refactor-editorial-2026-12/docs/refactor/evidence/01-WEB-AUDIT.md) · [memoria](../../analytics/INDEX.md)|Muestra pública, diseño de estadísticas y privacidad|
|[Traspaso MEDIUM](01-HANDOFF.md)|Dependencias, flags, pruebas, reservas y rollback|

## Historial

Rama docs/refactor-editorial-2026-12 desde 8e826cd7a7796cd23072da9e7786fbeb25a6c7b9, main observado 4c919af. 7b55248 perfil matutino, 7a49298 auditoría y contrato, f09e998 diseño y piloto. El commit que contiene este índice cierra la entrega. [HEAD actual](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commits/docs/refactor-editorial-2026-12) · [diff contra main](https://github.com/NahimMora/news-auto-publisher-lavozriojana/compare/main...docs/refactor-editorial-2026-12) · [solo HIGH](https://github.com/NahimMora/news-auto-publisher-lavozriojana/compare/8e826cd...docs/refactor-editorial-2026-12).

Web desde 3b454a2, main 73487c5, informe 03013c5, índice c89d0f3. [Diff web](https://github.com/NahimMora/lavozriojana-news-app/compare/main...docs/refactor-editorial-2026-12). No modificar evidencia pasada para simular una prueba exitosa. Cada etapa agrega su propia fecha, resultados y revisión.
