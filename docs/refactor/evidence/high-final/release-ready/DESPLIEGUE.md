# Liberación progresiva pendiente de autorización

**Estado actual · detenido antes de producción.** El operador debe autorizar el alcance, las versiones, el destino y la ventana antes de intervenir. No se habilitó ningún canal. Se propone este orden sin automatizar cambios de modo. El [runbook operativo](../../../../RUNBOOK.md) y la [matriz de bloqueos](../FINAL-HIGH-REVIEW.md) conservan vigencia.

## Etapas y criterio de avance

|Fase|Alcance propuesto tras autorización|Condición para avanzar|
|---|---|---|
|0 · Aislamiento|Reproducir las pruebas de este corte. Congelar las puntas aprobadas, respaldo y restauración ensayada. Inventariar reservas y revisiones antes de tocar perfiles.|Identidad inequívoca de padre, hijos y hosting, permisos de operador comprobados, sin escrituras ambiguas ni bloqueos P0 del destino.|
|1 · Receptor|Validar en un entorno de prueba autorizado la web antes del emisor. Probar autenticación, cambios de revisión, lectura, salida privada y rollback. No importar los JSON de esta carpeta.|Documentar soporte de runtime, proxy, backups, historial de importaciones, revocación, aislamiento de datos y 409 ante huella distinta. Un preflight bloqueado detiene el paso.|
|2 · Emisor en observación|Versión aprobada con modo observe y los tres destinos apagados. Revisar flags por proceso y comparar con la versión anterior sin despachar. Validar primero la ficha y la redacción, luego la selección visual.|Propuesta de 20 piezas de prueba revisadas por un editor, incluidas judicial, corrección, servicio y fuente extensa. Ningún dato inventado, pérdida de condición, corte de texto ni activo sin licencia. Comprobar uso y factura antes de asignar cuota.|
|3 · Web acotada|Solo después de autorización específica de escritura y con alcance limitable. Una nota no sensible revisada, después cinco y luego un ciclo supervisado. Mantener redes apagadas.|Cada alta tiene una sola identidad, revisión y digest válidos. La lectura confirma ID, URL, aprobación, fecha, privacidad y cuerpo completo. No avanzar si el CMS sigue sin preflight de lectura o si no se puede aislar el lote.|
|4 · Instagram|Revisar permisos y versión, licencias de imagen y voz, colas y deduplicación por destino. Empezar por una placa autorizada, luego cinco y finalmente un reel aprobado.|Cotejar cada resultado en el destino y el journal. Cero duplicados, estados inciertos, cortes o alertas factuales. Ante señal incierta, frenar y conciliar.|
|5 · Otros canales|Facebook requiere reconcile-facebook --report-only, decisiones explícitas, permisos y verificación de enlace y OG. WhatsApp requiere consentimiento y revisión separada. No reactivar X.|Aprobación independiente por destino y monitoreo de un ciclo antes de ampliar. Mantener topes y backoff. Nunca probar envíos para obtener un permiso.|

Los tamaños son propuestas para el operador. Cada cambio de perfil debe respetar la correspondencia entre PIPELINE_DEPLOYMENT_MODE, WEB_PUBLISH_TARGET, FB_PUBLISH_ENABLED e IG_PUBLISH_ENABLED. No usar el inicio 24/7 como atajo de QA. Los flags candidatos son EDITORIAL_INTENT_V2, REWRITE_SINGLE_CALL_ENABLED, IG_CAPTION_FROM_WEB_ENABLED, EDITORIAL_DESIGN_V3, IMPORT_V2_ENABLED y EDITORIAL_BLOCKS_ENABLED donde corresponda. No modificar el override global de render ni alterar premium. Comprobar el motor del workflow y el perfil real antes de activar cualquier variante. La ventana de Gemini de este ensayo está cerrada y no autoriza más consumo.

## Detención y reversión

1. Frenar altas ante discrepancia de versión o revisión, duplicación, evidencia insuficiente, exposición de datos, rechazo del proveedor, desvío de gasto o falla de atribución. Registrar canal, hora, ID de pieza, revisión, digest y estado sin secretos.
2. Con autorización operativa volver a observe y apagar destinos según el runbook. Deshabilitar la variante afectada y bloquear el reenvío de material pendiente. Conservar filas, journal, votos, reservas, caché y evidencias de destino. No borrar colas ni reemplazar trabajo local.
3. Conciliar por lectura y recibos, nunca por coincidencia de título. Si la escritura es ambigua, mantener la reserva y escalar. Revertir binarios por SHA aprobado solo al resolver compatibilidad de piezas pendientes. Nunca convertir un borrador o una investigación en entrega legacy.
4. Volver a validar el flujo afectado y solicitar nueva autorización antes de reanudar. La liberación no incluye cambios de main, cron, cuotas, revisión de AdSense ni actividades de canary implícitas.

## Reproducción local sin nuevas llamadas pagas

Usar clones de QA sin .env. El control del emisor es 05b7681b49016cb8d18844111610301d419362d2 y el código probado es 446a18ba8d860557eb2a49a41b20b27edd513bc3. La evidencia se añadió después del código. Instalar las dependencias del proyecto solo en el entorno de QA. El script check.py no toma credenciales. Los scripts de replay usan mocks. Ejecutar en una copia descartable porque se regeneran archivos.

~~~powershell
$d = (Resolve-Path docs/refactor/evidence/high-final/release-ready).Path
$tempQA = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $tempQA
foreach ($key in @("DATA","LOGS","OUTPUT","FOTOS")) {
  Set-Item ("env:LVR_"+$key+"_DIR") (Join-Path $tempQA $key)
}
$env:PIPELINE_DEPLOYMENT_MODE="observe"
$env:WEB_PUBLISH_TARGET="off"
$env:FB_PUBLISH_ENABLED="false"
$env:IG_PUBLISH_ENABLED="false"
python "$d/check.py"
Push-Location RUTA_CLON_CONTROL
python "$d/score.py" AE
python "$d/cards.py" A
Pop-Location
python "$d/score.py" BCDFG
python "$d/revision.py"
python "$d/contract.py"
python "$d/cards.py" B
python "$d/../editorial-close/journey.py"
python -W error::DeprecationWarning -m unittest discover tests -v
python -m compileall -q .
python cli.py doctor --scope core --json
python cli.py run-once --dry-run --json | Out-File -Encoding utf8 "$tempQA/dry.json"
python scripts/verify_ci_safety.py --dry-run-json "$tempQA/dry.json"
node --check whatsapp/wa.mjs
git diff --check
~~~

Para los renders se usaron Remotion instalado en el proyecto, Chrome, Playwright, FFmpeg, FFprobe y Microsoft Helena Desktop. El corpus y los videos son ejemplos sintéticos. La hora local y el entorno de codificación pueden cambiar las huellas al regenerarlos. Validar los originales con media.sha256.

~~~powershell
python "$d/cards.py" render
powershell.exe -NoProfile -File "$d/../voice.ps1" -OutDir $tempQA
python "$d/motion.py" $tempQA
python "$d/sheet.py"
~~~

Ver [reproducción de la web](https://github.com/NahimMora/lavozriojana-news-app/blob/1ca343f59ccbc6a017c1b8673bcdfe4ea31e7358/docs/refactor/evidence/high-final/release-ready/README.md). Ningún script de este procedimiento necesita publicar ni escribir en el CMS.
