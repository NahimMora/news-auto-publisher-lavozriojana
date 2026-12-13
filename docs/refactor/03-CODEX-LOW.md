# 03 — CODEX LOW | Cierre, verificación y entrega
Ejecutar únicamente tras 01-CODEX-HIGH.md y 02-CODEX-MEDIUM.md, con sus handoffs publicados. Leer docs/refactor/evidence/00-INDEX.md, 02-MEDIUM-REPORT.md, 02-RESULTS.json y 02-HANDOFF.md. Si falta alguno, no sustituirlo por conjeturas. No hacer investigación redundante ni rediseñar arquitectura. Trabajar en la rama indicada, nunca main; no desplegar, publicar, enviar mensajes ni ejecutar migraciones productivas.

## Tareas de bajo riesgo
1. Completar tareas pequeñas explícitas del handoff: formato, nombres, documentación, ejemplos, referencias, tests repetibles, correcciones simples con evidencia. Eliminar código muerto solo si High/Medium lo aprobó y se prueba que no se usa; no limpiar colas/datos reales.
2. Ejecutar suite de pruebas segura, lint/typecheck, simulaciones existentes, QA de fixtures y verificación de contratos web. Comprobar configuración de ejemplo, flags, valores por defecto, compatibilidad, rollback y ausencia de credenciales/datos privados en diff y reportes. No ejecutar build si implica migraciones contra DB real. No alterar guards o expectativas de tests para hacerlos pasar.
3. Revisar índice de métricas, reportes semanales e históricos JSON/Markdown; comprobar que un tercero pueda entender denominadores, ventanas, versiones y faltantes. Verificar que los resultados de visual QA, token/costos, scrapers y pruebas están realmente disponibles, sin inventar números. Mantener memoria histórica y trazabilidad.
4. Si aparece bug complejo, problema de seguridad/factualidad, cambio arquitectónico o regresión sin explicación, no improvisar: registrar reproducción, impacto, archivo y propuesta, escalar a Medium/High. No ocultar problemas bajo etiqueta de éxito.
5. Asegurar coordinación final con lavozriojana-news-app: versión del contrato, SHA, pruebas de compatibilidad, cambios que requieren despliegue coordinado, flags desactivados y rollback; no asumir que ambas ramas se desplegaron.

## Entrega verificable
Actualizar docs/refactor/evidence/00-INDEX.md y crear 03-LOW-REPORT.md y FINAL-REVIEW.md con:
- objetivo y alcance, tabla de estado por hallazgo P0–P3, qué se implementó y qué no, razones, ADR y alternativas;
- SHAs y links de cada etapa, archivos cambiados, pruebas exactas con resultados y fallos, baseline vs mediciones reales (diferenciar simulación/producción), ejemplos representativos y limitaciones;
- presupuesto observado/proyectado con método, métricas prioritarias de IG (seguidores, likes, geografía agregada), plan de evaluación a 7/30/90 días y ausencia explícita de datos no accesibles;
- riesgos, tareas pendientes ordenadas, rollback, instrucciones de revisión y orden de despliegue propuesto; veredicto APTO/NO APTO para revisión o despliegue coordinado, condicionado a pruebas y autorización, nunca declarar producción aplicada.
Actualizar CURRENT_STATE.md sin confundir rama con producción. Commit y push de todos los cambios y feedback seguro a rama independiente. Verificar diff, SHA y que main permanezca intacta; no merge. Dejar enlaces para que ChatGPT pueda auditar posteriormente el trabajo desde GitHub. No incluir información privada en repos públicos. No usar nuevas llamadas de IA de producción para reportes. No afirmar aprobación AdSense ni crecimiento aún no medido.
