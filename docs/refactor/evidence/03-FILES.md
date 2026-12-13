# Cambios desde d2c546d hasta LOW QA

El cierre documental agrega este inventario, la revisión final y enlaces en el índice e informe LOW. Python actualiza también CURRENT_STATE.

~~~text
decc26e medium(M1): proteger confirmaciones, canales, caché y datos públicos
6c1ed83 medium(M2): recuperar RSS, inventario de formatos y trazabilidad
da7cdca medium(M3): revalidar destino, vigencia y localidad antes de distribuir
a165044 medium(M4): validar piloto y aislar medición semanal
ee66c96 medium(M5): probar variantes, diversidad de tomas y lectura móvil
4affc69 medium(M1.1): exigir confirmación de identidad y fecha del CMS
70ed8dc medium(M2.1): registrar fallos del SDK y reservar captions concurrentes
a21821e medium(M4.1): comparar saldos con extremos diarios verificables
ce7a95e medium(M4.3): cruzar borrador de estación y veinte artículos públicos
165fac4 medium(M4.4): cerrar semanas y probar medición concurrente
fa5c847 medium(M1.3): proteger reservas ante caída y rotación del journal
d27b100 medium(M5.1): comparar arranque en frío y piezas 9:16
8dc6710 medium(M2.2): separar consumo informado y estimado y detectar rectificaciones tardías
533c87f medium(M1–M5): Cierre MEDIUM y traspaso a LOW
4332224 low(QA): Verificación conjunta y revisión visual

M	.env.example
M	docs/CURRENT_STATE.md
M	docs/DECISIONS.md
M	docs/KNOWN_ISSUES.md
M	docs/RUNBOOK.md
M	docs/analytics/INDEX.md
A	docs/analytics/synthetic/2026/W49/EDITORIAL_REPORT.md
A	docs/analytics/synthetic/2026/W49/PERFORMANCE_REPORT.md
A	docs/analytics/synthetic/2026/W49/READY
A	docs/analytics/synthetic/2026/W49/snapshot.json
M	docs/refactor/evidence/00-INDEX.md
A	docs/refactor/evidence/02-ADR.md
A	docs/refactor/evidence/02-HANDOFF.md
A	docs/refactor/evidence/02-MEDIUM-REPORT.md
A	docs/refactor/evidence/02-RESULTS.json
A	docs/refactor/evidence/03-LOW-REPORT.md
M	docs/refactor/evidence/FINDINGS.md
A	docs/refactor/evidence/PremiumSlide.png
A	docs/refactor/evidence/ReelCoverV2.png
A	docs/refactor/evidence/bench.json
A	docs/refactor/evidence/bench.py
A	docs/refactor/evidence/bloque-cold.png
A	docs/refactor/evidence/bloque.png
A	docs/refactor/evidence/cold.json
A	docs/refactor/evidence/localidad-cold.png
A	docs/refactor/evidence/localidad.png
A	docs/refactor/evidence/low-360.png
A	docs/refactor/evidence/low_visual.py
M	docs/refactor/evidence/m0_check.py
A	docs/refactor/evidence/montes.svg
A	docs/refactor/evidence/papel-cold.png
A	docs/refactor/evidence/papel.png
M	docs/refactor/evidence/pilot.py
A	docs/refactor/evidence/pilot.synthetic.json
A	docs/refactor/evidence/reel-qa.mp4
A	docs/refactor/evidence/sample_medium.py
A	docs/refactor/evidence/visual_medium.py
A	docs/refactor/evidence/week.synthetic.json
A	docs/refactor/evidence/week.synthetic.md
M	editorial_context/db.py
M	editorial_context/instrumentation.py
M	layout/image_generator.py
M	meta/run_format_reels.py
M	meta/run_social_formats.py
M	meta/whatsapp_worker.py
M	openIA/caption_generator.py
M	openIA/reel_generator.py
M	openIA/rewrite_news.py
M	pipeline/node_webapp/editorial.py
M	pipeline/node_webapp/publisher.py
M	remotion/src/v2/AutomaticInstagramCardV2.tsx
M	scraping/base_fenix.py
M	scraping/base_infobae.py
M	scraping/base_judiciales.py
M	scraping/base_mediosrioja.py
M	scraping/base_nuevarioja.py
M	scraping/base_paparazzi.py
M	scraping/base_tiempopopular.py
M	scraping/runner.py
M	sources/strategies/rss.py
M	tests/test_ai_client_instrumentation.py
A	tests/test_editorial_memory.py
M	tests/test_external_contracts.py
M	tests/test_fb_groups.py
M	tests/test_growth_measurement.py
M	tests/test_infobae_scraper.py
A	tests/test_medium.py
M	tests/test_newscast_v5.py
M	tests/test_t02_rotation.py
A	tests/test_weather_pilot.py
A	tests/test_weekly_export.py
M	tests/test_whatsapp.py
M	utils/ai_client.py
M	utils/ai_usage.py
M	utils/cost_controls.py
A	utils/editorial_card.py
A	utils/editorial_memory.py
M	utils/fb_groups.py
M	utils/format_reels.py
M	utils/growth_measurement.py
M	utils/newscast_v3.py
M	utils/newscast_v5.py
M	utils/nightly_newscast.py
M	utils/preflight.py
M	utils/queue_events.py
M	utils/wa_join_story.py
A	utils/weather_pilot.py
A	utils/weekly_export.py
~~~
