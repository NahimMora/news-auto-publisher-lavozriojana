# Bitácora técnica HIGH · Windows, 12/12/2026

## Reproducción segura

git fetch origin, git switch docs/refactor-editorial-2026-12, git pull --ff-only (ya actualizada). Al verificar tareas del host se restauró fix/meta-page-token y se creó worktree separado para HIGH. No se invocó inicio ni reinicio. Web clon independiente de la rama y fetch de origin/main. No hay evidencia de qué procesos leyeron el checkout durante el cambio inicial. Python de venv, Node 22, sin .env en las copias. Rutas LVR_DATA_DIR, LVR_OUTPUT_DIR, LVR_LOGS_DIR y LVR_FOTOS_DIR apuntaron a carpetas temporales, clave de modelo vacía. Sin publicar, enviar, correr preflight de escritura ni alterar colas. La suite usa mocks y fixtures. Comandos desde la raíz de cada copia, usando el Python del entorno.

|Comando o control|Resultado|
|---|---|
|python -m unittest discover tests -v|1363 en 42,074 s, 8 omisiones por dependencias de render ausentes|
|npm ci --ignore-scripts --no-audit --no-fund dentro de remotion|Instalación local desde lockfile, sin cambiar dependencias versionadas|
|python -W error::DeprecationWarning -m unittest discover tests -v|1363 en 55,204 s, OK sin omisiones, incluye render real|
|python cli.py doctor --scope core --json|exit 0 success en aislamiento, no habilita CMS ni valida credenciales externas|
|python cli.py run-once --dry-run|local_e2e success 17/17|
|python -m compileall -q -x 'node_modules\|\.git' .|exit 0, excluir dependencias y metadatos Git|
|npx --no-install tsc --noEmit y npx --no-install eslint src/v2/newscast5 en remotion|ambos exit 0|
|npx --no-install remotion still src/index.ts AutomaticInstagramCardV2 ../card.jpg --scale=0.33|Control estático inspeccionado en privado|
|npx --no-install remotion render src/index.ts NightlyNewscastV5 fixture.mp4 --frames=0-59 --scale=0.333333 --concurrency=1|Falló altura fraccionaria 639,99936, repetición con --scale=0.5 y destino temporal nuevo OK. ffprobe 60 frames 540×960 2 s. Default sin historias, solo prueba técnica del cierre|
|python scripts/newscast_inspect.py <mp4_privado_del_11_dic> --out <temporal>|Operación de lectura sobre archivo existente. Cuatro hojas y métricas en VISUAL. Sin render de nueva edición ni locución|
|python docs/refactor/evidence/measure.py <directorio_privado_de_datos>|JSON por stdout para revisión local. Nunca apuntar stdout automáticamente a Git. Esquema y fuentes en informe. Los índices de ejecutadas y planes cambian con el tiempo|
|python docs/refactor/evidence/check.py|3 POST simulados tras timeout, 11 fuentes sin advertencia, Chepes no detectado. Reproducción de defectos, no aceptación|
|python docs/refactor/evidence/pilot.py|3 escenarios OK. Duplicados, faltantes, estación ajena, conflicto y promedio completo|
|mock de meta.run_social_formats._morning_brief(True,True) con flag false, brief_due=True y build_morning_brief espiado|not_due, constructor sin invocar. Diff de perfil exactamente una línea. Weekly y servicios conservados|
|git diff --check origin/main|En autopublicador 3 blancos finales heredados de 01-CODEX-HIGH.md:39,43 y 02-CODEX-MEDIUM.md:16. No modificar consignas. Verificar contra 8e826cd para rango propio. Web sin marcas|

La suite completa y doctor se ejecutaron antes del cambio aislado de perfil y la documentación. La comprobación específica del brief y compileall se efectuaron después. Lecturas externas limitadas a páginas públicas sin JS, referencias y una consulta RSS según SOURCES y W. Las hojas de inspección, HTML de terceros, registros de sesión y salidas de prueba permanecen fuera de Git. No se probaron datos comerciales, pagos, cuentas externas, permisos, paneles privados, despliegues automáticos fuera de repositorio ni la producción con este cambio. No se garantizan ausencia de cambios concurrentes del supervisor ni calidad editorial futura.
