# M0 · registro de conciliación por archivo

Comparación 8e826cd → 2822cec, orden Git. M modificado, A incorporado, D ausente en la operativa. 38 M + 24 A + 3 D. Las tres D se rescatan. Decisión O = blob exacto de 2822cec, H = blob exacto de 4e217ad, P = perfil de O con solo el literal aprobado por HIGH. [Prueba reproducible](m0_verify.py). No hay eliminación ni elección automática por fecha. Las 19 altas documentales posteriores a 8e826cd se conservan fuera de estas 65.

|Nº|Estado|Archivo|Decisión|Qué se preserva y control|
|---:|---|---|---|---|
|1|M|.env.example|O|Variables de ejemplo para nuevas rutas. Nunca usar como entorno activo|
|2|M|cli.py|O|Comando ai-usage estima por etapa. No usar como factura|
|3|A|config/efemerides_riojanas.json|O|Catálogo de efemérides locales. Preservar selección editorial antes de recurrir a Wikipedia|
|4|M|docs/CURRENT_STATE.md|O|Estado del operador posterior a HIGH inicial. Leer junto con corte M0|
|5|M|docs/DECISIONS.md|O|Historial de decisiones de operación, sin reescritura|
|6|M|docs/KNOWN_ISSUES.md|O|Incidencias y límites del host. No sustituir por la versión de noviembre inicial|
|7|M|docs/SOCIAL_FORMATS.md|O|Cambios de formatos. Distinguir configuración histórica de proceso vigente|
|8|D|docs/refactor/01-CODEX-HIGH.md|H|Consigna original HIGH, conserva evidencia y alcance|
|9|D|docs/refactor/02-CODEX-MEDIUM.md|H|Consigna MEDIUM, no ejecutada|
|10|D|docs/refactor/03-CODEX-LOW.md|H|Consigna LOW, no ejecutada|
|11|M|editorial_context/bundle.py|O|Antigüedad y coincidencia de fuente oficial. Barrera más estricta en policiales|
|12|M|layout/image_generator.py|O|Transmite layout T02 al render. A13 pierde ese dato en la proyección|
|13|A|meta/run_format_reels.py|O|Orquesta UM, DU y EF. Revisar A14/A16 antes de ampliar|
|14|M|meta/run_paparazzi_videos.py|O|Control de valor local, descarte y canales por trabajo|
|15|A|meta/run_wa_aportes_story.py|O|Historia de aportes condicionada a Instagram y horario|
|16|M|openIA/rewrite_news.py|O|Combinada, diferimiento y filtros. No volver al camino anterior por defecto|
|17|M|pipeline/node_webapp/editorial.py|O|Contexto temporal y avisos de día relativo o inventado|
|18|A|pipeline/run_disk_cleanup.py|O|Nueva etapa local de mantenimiento. No ejecutar en M0|
|19|A|remotion/public/fonts/JetBrainsMono-Bold.ttf|O|Activo binario de tipografía monoespaciada, verificar blob sin transformación|
|20|A|remotion/public/fonts/OFL-JetBrainsMono.txt|O|Conservar licencia OFL asociada al binario|
|21|M|remotion/src/v2/AutomaticInstagramCardV2.tsx|O|Portada de localidad y bloque de color además de PhotoTop|
|22|M|remotion/src/v2/fonts.ts|O|Registro de tipografía utilizada por composiciones nuevas|
|23|M|remotion/src/v2/register.tsx|O|Registrar FormatReel y WaAportesStory con duración y props|
|24|A|remotion/src/v2/social/FormatReel.tsx|O|Motor visual vertical de formatos, incluidas tarjetas y subtítulos|
|25|A|remotion/src/v2/social/WaAportesStory.tsx|O|Pieza vertical para recibir aportes, diferente de sumar suscriptores|
|26|M|run_24x7.py|O|Integración en ciclo y timeouts de trabajos nuevos, limpieza sin canal|
|27|M|scraping/base_nuevarioja.py|O|Rescate de bajada de Nueva Rioja. Evitar perder contexto y duplicar párrafo|
|28|M|scripts/run_nightly_newscast.ps1|O|Documenta ida y vuelta del modelo de voz. No inferir activación de 3.8 por comentario|
|29|M|scripts/start_24x7_production.ps1|P|Perfil operativo más excepción única HIGH. Comparar literal completo|
|30|A|tests/fixtures/scrapers/nuevarioja_article_bajada.html|O|Fixture de bajada fuera del cuerpo|
|31|M|tests/test_ai_client_instrumentation.py|O|Cobertura de instrumentación e inferencia de etapa|
|32|A|tests/test_cost_controls.py|O|Casos de cupos, heurística, caché y reescritura|
|33|M|tests/test_deployment_modes.py|O|Verifica nuevas etapas y modo observe|
|34|A|tests/test_disk_cleanup.py|O|Pruebas de antigüedad, prefijo y archivos en uso en temporales|
|35|M|tests/test_editorial_context_bundle.py|O|Regresión de antecedentes y elegibilidad oficial|
|36|A|tests/test_editorial_temporal.py|O|Fechas de fuente y expresiones relativas|
|37|A|tests/test_efemerides_auto.py|O|Elegibilidad y selección de efemérides automáticas|
|38|A|tests/test_format_reels.py|O|Plan, montaje y controles de formatos UM/DU/EF|
|39|M|tests/test_local_video_reels.py|O|Reglas de video local y canales|
|40|M|tests/test_newscast_v3.py|O|Regresión de noticiero y alineación|
|41|A|tests/test_reel_render_tuning.py|O|Concurrencia, caché y prioridad del render después del arranque|
|42|A|tests/test_reel_value_gate.py|O|Umbrales por tipo y fallo de IA sin aprobación|
|43|M|tests/test_same_event.py|O|Caminos separado y combinado para actualización del mismo hecho|
|44|M|tests/test_scraper_fixtures.py|O|Comprueba extracción de bajada con fixture|
|45|A|tests/test_t02_rotation.py|O|Regresión de variantes y determinismo T02|
|46|A|tests/test_wa_aportes_story.py|O|Elegibilidad de historia de aportes con simulación|
|47|M|utils/ai_client.py|O|Inferencia de etapa y registro de SDK directos sin identidad completa|
|48|A|utils/ai_usage.py|O|Estimación de consumo por modelo y precios configurables|
|49|M|utils/config.py|O|Validación de flags de los nuevos módulos, sin activar integraciones|
|50|A|utils/cost_controls.py|O|Heurística, ritmo diario, nacional y caption cacheado. A09 requiere invalidación|
|51|A|utils/disk_cleanup.py|O|Reglas de antigüedad para copias de trabajo. No ejecutar limpieza|
|52|A|utils/efemerides_auto.py|O|Fuente Wikipedia, vínculo, licencias y dos llamadas propias|
|53|A|utils/format_reels.py|O|Estado por tipo/URL, selección, voz, render y entrega. A14/A16|
|54|M|utils/growth_image_rules.py|O|Rotación con semilla por URL y alternativa por título|
|55|M|utils/newscast_align.py|O|Separación de palabras fusionadas, cortes y negaciones|
|56|M|utils/newscast_v3.py|O|Métricas de revisión visual mediante SDK|
|57|M|utils/nightly_newscast.py|O|Soporte de voz, recorte de preámbulo y medición TTS/visión|
|58|M|utils/paparazzi_video_jobs.py|O|Trabajos con canales y elegibilidad para video local|
|59|M|utils/publish_selection.py|O|Exclusión configurable de recortes de radio de Fénix para reels locales|
|60|M|utils/reel_editorial_score.py|O|Control de valor separado del score histórico de reels|
|61|M|utils/social_caption.py|O|Caption diferido cuando falta el derivado web|
|62|M|utils/story_publisher.py|O|Identificación de cliente para medios de Wikimedia|
|63|M|utils/video_renderer.py|O|Prioridad IDLE, concurrencia 2 y caché 1024 MiB por defecto tras arranque|
|64|A|utils/wa_aportes_story.py|O|Agenda y props del pedido de aportes. No exportar el número a informes|
|65|M|whatsapp/wa.mjs|O|Versión dinámica de WhatsApp Web y diagnóstico de conexión posteriores al arranque|
