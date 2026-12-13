# LOW · Repetición de pruebas y revisión de evidencias

## QA · Verificación conjunta y revisión visual

13/12/2026 · Verificación local desde las bases M0 en clones temporales. Repetir sin .env productivo, con LVR_DATA_DIR, LVR_LOGS_DIR, LVR_OUTPUT_DIR y LVR_FOTOS_DIR temporales y publicación apagada. Ejecutar desde la raíz correspondiente. Comparar con los JSON de MEDIUM, que conservan su fecha de corte anterior a LOW.

|Prueba|Resultado|
|---|---|
|python -W error::DeprecationWarning -m unittest discover tests -v|1530 de 1530 en 60,931 s, mismo total que MEDIUM|
|python cli.py doctor --scope core --json y python cli.py run-once --dry-run|0 en ambos, E2E local 17/17. Sin preflight externo|
|python -m compileall -q -x 'node_modules&#124;\.git' . y node --check whatsapp/wa.mjs|0 en ambos|
|python docs/refactor/evidence/check.py, m0_check.py y pilot.py por separado|11 fuentes rechazadas, localidad detectada, pérdida de respuesta 3→1 POST simulado, corrección de caption, FB apagado 1→0 intentos y tres escenarios sintéticos|
|remotion, npx --no-install tsc --noEmit y npx --no-install eslint src|0 errores, 2 advertencias previas de objectFit en Main.tsx|
|npm run lint, npm run typecheck, npm test y node docs/refactor/evidence/check.mjs|Sin errores, 69/69 y seis controles más proyección, semana y piloto|
|npx --no-install prisma validate y LVR_MYSQL_QA=isolated con node tests/editorial-qa.mjs|MySQL 8.4.13 local con DDL de QA. Roles, doble ingreso, dos revisores, replay y redirecciones OK. Colisión de slug y exceso de longitud inducidos para comprobar rollback. Instancia temporal cerrada|
|npx --no-install next build con DATABASE_URL de QA|En MEDIUM 34/34 páginas dos veces. Avisos de Browserslist y edge. Sin ejecutar el script npm de migraciones|

El fixture contract.json coincide en ambos árboles, SHA-256 79db799e62f5caeb19c2eeface322ca787fc4258cf8a9600fb1419968038895c. Enlaces Markdown relativos de evidence comprobados localmente. git diff --check desde M0 limpio. El rango anterior contra main incluye espacios heredados. Revisamos altas de texto con patrones de claves, Bearer y correos. Una coincidencia web corresponde al rechazo de user@example.org en check.mjs. Sin cambios de estado operativo ni .env. El barrido por patrones no certifica ausencia absoluta de información sensible.

[Comparación a 360 px](low-360.png). python docs/refactor/evidence/low_visual.py RUTA_CHROME genera papel con deckRequired y compara con localidad y bloque archivados. Las tres conservan el título hasta «sierra» y la localidad. Solo papel conserva la bajada hasta «ficticia.». No hubo primer corte de título. Bajada pequeña en papel, validar legibilidad con más textos. [Ejemplo semanal](week.synthetic.md) rotulado como simulación, ND por supresión o ausencia. No usar el saldo ficticio del test como cifra de la semana. MORNING_BRIEF_ENABLED sigue false en línea 85 por inspección.

## Cierre · Matriz de 34 hallazgos y dictamen de entrega

[Revisión final](FINAL-REVIEW.md) · [Web](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/FINAL-WEB-REVIEW.md) · [Archivos](03-FILES.md). Los controles LOW no autorizan instalación.
