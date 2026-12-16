# Problemas conocidos

Última actualización: 2026-08-02. Los problemas resueltos no se borran.

## 1. Fallos de Facebook sin detalle

- Estado anterior: abierto; el backlog crecía y los clientes no escribían archivo.
- Corrección 2026-07-23: log rotativo para runner, cliente y token manager, redacción
  de secretos y resultados tipados para credencial, rate limit, servidor y red.
- Evidencia: `tests.test_meta_contracts.FacebookContractTests`,
  `tests.test_logging_security`.
- Estado actual: **mitigado**. La observabilidad quedó corregida; la causa histórica
  externa sigue bloqueada por falta de logs originales y acceso a cuenta de prueba.

## 2. `psutil` ausente de requirements

- Corrección 2026-07-23: agregado a `requirements.txt`; instalación limpia y
  `pip check`.
- Evidencia: suite de supervisor/CLI e instalación registrada en la auditoría.
- Estado actual: **resuelto**.

## 3. Sin evidencia de actividad del supervisor

- Corrección 2026-07-23: heartbeat atómico con antigüedad, ciclo, PID, etapas y colas;
  stale configurado y `status` de sólo lectura.
- Evidencia: `tests.test_supervisor_cli.HeartbeatTests` y `CliStatusTests`.
- Estado actual: **resuelto en código**. El estado del host productivo sigue
  desconocido porque no se inició ni modificó producción.

## 4. Repositorio git roto/mezclado

- Corrección 2026-07-20: repositorio dedicado y remote propio.
- Verificación 2026-07-23: GitHub App confirmó
  `NahimMora/news-auto-publisher-lavozriojana`; branch principal `main`.
- Estado actual: **resuelto**.

## 5. Cobertura automatizada limitada

- Corrección 2026-07-23: suite ampliada de 35 a 147 pruebas, con persistencia,
  reanudación, concurrencia, configuración, scrapers, imágenes, contratos externos,
  seguridad, supervisor/CLI y 17 escenarios E2E.
- Evidencia: `python -m unittest discover tests -v`.
- Estado actual: **resuelto para la línea de base**. Video visual completo y smoke
  externo continúan requiriendo QA controlada.

## 6. Backups manuales y restauración no probada

- Corrección 2026-07-23: backup configurable integrado a escrituras, retención,
  comandos CLI y restore validado con backup previo.
- Evidencia: `SafeJsonTests.test_backup_can_be_restored`.
- Estado actual: **resuelto en código**; falta validar política/capacidad en el host.

## 7. Sin aprobación editorial humana obligatoria

- Tratamiento 2026-07-23: política de fallback explícita; contenidos sensibles no
  publican fallback por defecto y cada decisión queda trazada.
- Evidencia: `tests.test_editorial_policy` y
  `RewriteRecoveryTests.test_disallowed_fallback_goes_to_dead_letter_not_output`.
- Estado actual: **riesgo aceptado/documentado**. No se agregó aprobación obligatoria
  porque no existe una decisión editorial que la requiera.

## 8. Pérdida de staging por interrupción

- Corrección 2026-07-23: cola durable y transferencia output-before-clear.
- Evidencia: diez noticias, corte después de la tercera, reinicio y diez completadas
  exactamente una vez en `test_rewrite_recovery`.
- Estado actual: **resuelto**.

## 9. JSON corrupto interpretado como vacío

- Corrección 2026-07-23: error explícito, preservación en origen, cuarentena y bloqueo
  de sobrescritura.
- Evidencia: `SafeJsonTests.test_truncated_json_is_quarantined_and_never_becomes_empty`.
- Estado actual: **resuelto**.

## 10. Escrituras concurrentes perdidas

- Corrección 2026-07-23: locks, temporales únicos, fsync, replace, `update_json` y
  `update_json_files`.
- Evidencia: 100 updates concurrentes y claims únicos en `test_reliability_core`.
- Estado actual: **resuelto para filesystem local**. Un share de red no fue validado.

## 11. Falsos positivos de salud

- Corrección 2026-07-23: contrato estructurado, códigos de salida y runner que exige
  resultado funcional.
- Evidencia: tests de `StageResult`, social stages y `ProcessResultTests`.
- Estado actual: **resuelto**.

## 12. Scraper caído confundido con fuente vacía

- Corrección 2026-07-23: `ArticleScrapeResult`/`LinkScrapeResult`; HTTP, timeout y
  selector mismatch son fallos.
- Evidencia: fixtures de las diez secciones y pruebas negativas.
- Estado actual: **resuelto en contrato local**; el HTML vivo sigue siendo externo.

## 13. Expiraciones/descartes sin trazabilidad

- Corrección 2026-07-23: estados terminales y `queue_events.json`.
- Evidencia: tests de expiración social, fallback bloqueado y escenario E2E expirado.
- Estado actual: **resuelto**.

## 14. Publicación confirmada sin evidencia

- Corrección 2026-07-23: CMS/Meta requieren ID, URL o slug verificable; 409 sólo es
  idempotente con evidencia.
- Evidencia: `tests.test_external_contracts`.
- Estado actual: **resuelto**.

## 15. SSRF, exposición manual y uploads débiles

- Corrección 2026-07-23: validación DNS/IP y redirects, loopback-only, paths propios,
  límites y firmas de contenido.
- Evidencia: `tests.test_security_controls`.
- Estado actual: **resuelto para vectores reproducidos**.

## 16. Estado de reanudación aparente pero no usado

- Corrección 2026-07-23: eliminado `utils/pipeline_resume.py`; reemplazado por la cola
  durable realmente integrada.
- Evidencia: recuperación real del pipeline en `test_rewrite_recovery`.
- Estado actual: **resuelto**. Un archivo legacy existente no se borra automáticamente.

## 17. Configuración declarada sin efecto

- Corrección 2026-07-23: inventario obligatorio/opcional/desarrollo/obsoleto,
  `.env.example` alineado, variables visuales activas conectadas y `doctor`.
- Evidencia: `tests.test_config_validation`.
- Estado actual: **resuelto**. `IG_CHROME_PROFILE_DIR` y variables visuales legacy se
  documentan como obsoletas, no se simula soporte.

## 18. Riesgos residuales abiertos

- Smoke externo de CMS, Meta, R2 y OpenAI: **bloqueado por entorno**.
- Causa del backlog histórico de Facebook: **no reproducida**.
- Lock/reemplazo sobre filesystem de red: **desconocido**.
- Staging externo/CI: **mejora operativa**, pendiente.
- Publicación social ambigua requiere conciliación manual: **mitigada por
  dead-letter**, no automatizada.

## 19. Contención de locks en Windows

- Reproducción 2026-07-23: bajo ocho writers, Windows devolvió `PermissionError` para
  un archivo de lock contendiente.
- Corrección: se espera/reintenta sólo si el lock existe; un permiso real sigue
  fallando explícitamente.
- Evidencia: test de 100 updates repetido cinco veces y suite limpia.
- Estado actual: **resuelto**.

## 20. Fallback original de Instagram sin opt-in

- Reproducción 2026-07-23: con R2 ausente, Instagram usaba la URL original aunque el
  flag estuviera en false.
- Corrección: fallo explícito y `doctor` exige R2; la imagen original requiere opt-in.
- Evidencia: contrato Instagram y tests de configuración.
- Estado actual: **resuelto**.

## 21. Lock válido podía considerarse stale sólo por antigüedad

- Reproducción 2026-07-23: un lock de un proceso vivo con mtime antiguo era removible.
- Corrección: el owner PID y su fecha de creación se verifican antes de retirar un
  lock; un PID reutilizado se distingue del owner original.
- Evidencia: tests de lock viejo con proceso vivo y proceso muerto.
- Estado actual: **resuelto**.

## 22. Adquisición multiarchivo parcial podía dejar un lock tomado

- Reproducción 2026-07-23: timeout en el segundo path de `MultiFileLock`.
- Corrección: cerrar el `ExitStack` si `__enter__` falla.
- Evidencia: `test_multifile_partial_acquire_releases_previous_locks`.
- Estado actual: **resuelto**.

## 23. Fallo al escribir metadata del lock dejaba un huérfano

- Reproducción 2026-07-23: mock de escritura fallida inmediatamente después de crear
  el archivo exclusivo.
- Corrección: cerrar el descriptor y retirar el lock antes de propagar el error.
- Evidencia: `test_lock_metadata_write_failure_does_not_leave_orphan`.
- Estado actual: **resuelto**.

## 24. Texto persistido se interpolaba como HTML en la UI manual

- Reproducción 2026-07-23: título/URL con markup en listas de cola o borradores.
- Corrección: construcción DOM y `textContent` en Reel Manager y diseñador; no se usa
  `innerHTML` con datos.
- Evidencia: `test_manual_ui_renders_persisted_text_with_text_content`.
- Estado actual: **resuelto**.

## 25. UI loopback aceptaba Host/Origin externos

- Reproducción 2026-07-23: request a loopback con `Host`/`Origin` atacante.
- Corrección: validación loopback de ambos headers, CSP, frame denial y nombres de
  upload estrictos.
- Evidencia: `test_dns_rebinding_and_cross_origin_requests_are_rejected`.
- Estado actual: **resuelto**.

## 26. Cleanup R2 informaba eliminado sin verificar resultado

- Reproducción 2026-07-23: `delete_object` falla después de dos publicaciones fallidas.
- Corrección: `delete` devuelve resultado tipado y el job conserva `cleanup_error`.
- Evidencia: `test_delete_failure_is_visible_and_retryable`.
- Estado actual: **resuelto**.

## 27. Publicación manual parcial se mostraba como OK

- Reproducción 2026-07-23: web/Instagram exitosos y Facebook fallido.
- Corrección: clientes detallados, status `degraded` y UI verde sólo en `success`.
- Evidencia: `test_manual_partial_publication_is_degraded`.
- Estado actual: **resuelto**.

## 28. Web sin post ID no podía rastrear flags editoriales

- Reproducción 2026-07-23: CMS devuelve URL pero no ID para un nuevo featured.
- Corrección: publicación preservada pero `degraded`, evento de conciliación y
  propagación al flujo manual.
- Evidencia:
  `test_public_url_without_post_id_is_degraded_when_flags_need_tracking`.
- Estado actual: **mitigado**; requiere que el CMS entregue ID para conciliación
  automática.

## 29. Imágenes declaradas por scrapers podían apuntar a redes privadas

- Reproducción 2026-07-23: un `og:image` con destino link-local llegaba al cliente
  HTTP directo de ambos scrapers base.
- Corrección: descarga mediante el cliente seguro con validación DNS/IP y
  revalidación de redirects antes de abrir la conexión.
- Evidencia: `test_scrapers_do_not_fetch_private_image_urls`.
- Estado actual: **resuelto para los vectores reproducidos**.

## 30. Un test de aislamiento del dry-run dependía de un atributo inexistente

- Reproducción 2026-07-23: suite limpia de 147 casos; 146 pasaron y
  `test_run_once_dry_run_executes_only_local_e2e_suite` terminó con
  `AttributeError`.
- Corrección: la aserción usa el directorio temporal propio de `CliStatusTests`.
- Evidencia: segunda ejecución completa, 147 pruebas OK.
- Estado actual: **resuelto**.

## 31. API de Pillow deprecada en el render de íconos

- Reproducción 2026-07-23: la suite emitió `DeprecationWarning` porque
  `Image.Image.getdata` será removido en Pillow 14.
- Corrección: lectura del mínimo alfa mediante `getextrema`, API vigente.
- Evidencia: tests de layout ejecutados con `DeprecationWarning` tratado como error.
- Estado actual: **resuelto**.

## 32. CI y checks obligatorios ausentes

- Reproducción 2026-07-26: PR #1 sin `statusCheckRollup`; `main` sin protección.
- Corrección: `.github/workflows/reliability.yml` y gate local de seguridad.
- Evidencia: `tests.test_ci_safety`, Actions run `30210229086` y protección strict
  de `main`.
- Estado actual: **resuelto**.

## 33. Facebook e Instagram habilitados por default efectivo

- Reproducción: sin la variable, ambos runners usaban default `"true"`, distinto de
  `utils/config.py` y `.env.example`.
- Corrección: sólo publican ante un valor booleano verdadero explícito.
- Evidencia: `DeploymentModeTests.test_runners_are_disabled_when_switch_is_missing`.
- Estado actual: **resuelto**.

## 34. `.env` se cargaba después de fijar rutas del CLI

- Reproducción: `cli.py` importaba `utils.paths` antes de `load_dotenv()`.
- Corrección: carga del entorno antes de cualquier módulo operativo.
- Evidencia: orden de imports, CI con `PYTHON_DOTENV_DISABLED=1` y pruebas aisladas.
- Estado actual: **resuelto**.

## 35. Suite no era hermética con cuarentena global

- Reproducción: 146/147 tests; el test de JSON truncado asumía cuarentena vecina aun
  con `LVR_QUARANTINE_DIR` configurado.
- Corrección: el test declara su cuarentena temporal.
- Evidencia: suite completa aislada.
- Estado actual: **resuelto**.

## 36. No existía preflight real seguro

- Corrección: scopes sources/OpenAI/R2/CMS/Facebook/Instagram/filesystem/supervisor y
  estado `blocked`.
- Evidencia: `tests.test_preflight`; fuentes 10/10, filesystem y supervisor reales
  pasaron en modo seguro.
- Estado actual: **parcialmente resuelto**. OpenAI, R2, CMS y Meta siguen bloqueados
  por autorización, credenciales o endpoint.

## 37. No había arranque progresivo

- Corrección original: modos explícitos, contradicciones fatales, límites
  conservadores y kill switches autoritativos. El límite de uno fue reemplazado por
  la capacidad documentada en `LVR-074`.
- Evidencia: `tests.test_deployment_modes`.
- Estado actual: **resuelto en código**; los ciclos de observación no se ejecutaron.

## 38. No existía canary aislado

- Corrección: gate doble, categorías seguras, un elemento, idempotencia, evidencia y
  cleanup separado.
- Evidencia: `tests.test_canary`.
- Estado actual: **resuelto en código, bloqueado externamente** hasta una ventana
  autorizada.

## 39. Backlog Facebook sin clasificación reproducible

- Corrección: reporte read-only y aplicación por decisiones.
- Evidencia: tests y reporte sobre copia: 23 total, 1 publicada, 3 pendientes válidas,
  19 sin URL web, cero ambiguas/inválidas; cola original intacta.
- Estado actual: **mitigado**. Facebook sigue bloqueado hasta resolver las 19 URLs y
  aprobar decisiones.

## 40. Sin alertas operativas mínimas

- Corrección: detector, dedupe, recovery, outbox y webhook público opcional.
- Evidencia: `tests.test_alerts` y `alert-test` local.
- Estado actual: **resuelto en código**. Falta proveedor real y watchdog externo.

## 41. Tiempo Popular cambió variante de host/slash

- Reproducción: preflight vivo devolvió cero enlaces para las cuatro secciones al
  encontrar URLs sin `www` y sin slash final.
- Corrección: validación por host normalizado y slash opcional en el scraper
  compartido.
- Evidencia: test específico y segundo preflight 4/4 `success`; total fuentes 10/10.
- Estado actual: **resuelto**.

## 42. Documentación contradecía una ejecución productiva previa

- Reproducción: supervisor real activo y heartbeat con publicaciones, mientras
  `CURRENT_STATE.md` decía que producción no se había iniciado.
- Tratamiento: supervisor detenido antes de cambios, hecho documentado y defaults
  seguros de `observe`.
- Estado actual: **mitigado**. La ejecución previa no es evidencia de canary ni de
  readiness.

## 43. CMS sin endpoint read-only confirmado

- El código exige `WEBAPP_PREFLIGHT_PATH` y capacidad declarada.
- Estado actual: **bloqueado por entorno/repositorio externo**. No se simula éxito ni
  se crea una publicación durante el preflight general.

## 44. Release pendiente y branch protection resuelta

- Propuesta: `v1.0.0-reliability-baseline` después de merge aprobado.
- Branch protection: **resuelta**; `main` exige `reliability-windows` strict y
  resolución de conversaciones, también para administradores.
- Estado actual: el release sigue **bloqueado por proceso externo**. No se creó tag,
  no se hizo merge y no se declaró producción lista.

## 45. El primer workflow remoto fue rechazado antes de crear jobs

- Reproducción: Actions run `30209150539` finalizó en `failure` con `jobs=[]`.
- Causa raíz: `runner.temp` se había usado en `jobs.<job>.env`, donde el contexto
  todavía no está disponible.
- Corrección: las rutas aisladas se exportan a `$GITHUB_ENV` desde un step PowerShell
  ejecutado después de asignar `windows-latest`.
- Evidencia: `tests.test_ci_safety.CiSafetyTests.
  test_workflow_contains_required_windows_gates`.
- Estado actual: **resuelto**. Actions run `30209610342` creó y ejecutó el job
  Windows; ese run detectó el problema independiente #46.
- Riesgo residual: ninguno específico a la disponibilidad de `runner.temp`.

## 46. `doctor core` degradaba por binarios multimedia opcionales

- Reproducción: Actions run `30209610342`; configuración y dependencias Python
  correctas, pero `ffmpeg`/`ffprobe` ausentes produjeron exit no cero.
- Causa raíz: `diagnose_environment` no separaba el scope Python core de
  dependencias de sistema.
- Corrección: `core` ya no exige binarios multimedia; `all` conserva el diagnóstico.
- Evidencia: `DoctorScopeTests.
  test_core_does_not_require_optional_system_binaries`.
- Estado actual: **resuelto**; Actions run `30210229086` pasó `doctor core`.
- Riesgo residual: ejecutar `doctor all` en el host antes de usar imagen/video.

## 47. El mínimo de python-dotenv no garantizaba aislamiento de `.env`

- Reproducción: `python-dotenv 1.0.0`, permitido por el requirements anterior, no
  respetó `PYTHON_DOTENV_DISABLED=1`; el diagnóstico sólo mostró valores sensibles
  como `[CONFIGURADO]`.
- Corrección: `requirements.txt` exige `python-dotenv>=1.2.2`.
- Evidencia: `test_requirements_support_explicit_dotenv_isolation` y entorno limpio
  con 1.2.2.
- Estado actual: **resuelto en código**; los entornos existentes deben reinstalar
  requirements.
- Riesgo residual: una instalación no actualizada podría seguir cargando `.env`.

## 48. Carrera de lock Windows podía parecer un permiso permanente

- Reproducción: Actions run `30209866700`; el test de 100 actualizaciones
  concurrentes recibió `PermissionError` sobre un lock que otro thread estaba
  liberando.
- Causa raíz: la comprobación `exists()` corría después de la liberación y convertía
  una sharing violation transitoria en `JsonWriteError`.
- Corrección: dos reintentos acotados para esa carrera; un permiso persistente sigue
  siendo error explícito.
- Evidencia: test determinista y 25 repeticiones/2.500 actualizaciones sin pérdida.
- Estado actual: **resuelto**; Actions run `30210229086` pasó la suite Windows.
- Riesgo residual: repetir `preflight filesystem` en el volumen del despliegue.

## 49. Reels desde Instagram/TikTok/X sólo mostraban una imagen animada

- Reproducción 2026-07-26: al pegar `https://www.instagram.com/p/Daj2ZQFsRik/` en la
  UI manual de reels, el resultado era el fallback de imagen + Ken Burns en vez del
  video real, sin ningún aviso al operador.
- Causa raíz: `yt-dlp` era un binario "opcional" no declarado en `requirements.txt`;
  si el venv del proyecto no lo tenía en el `PATH`, `check_ytdlp()` fallaba en
  silencio y `render_video()` caía al fallback por diseño, pero sin exponer el
  motivo. Se verificó en vivo que `yt-dlp` (versión `2026.07.04`) descarga
  correctamente ese link sin cookies — el extractor en sí funcionaba.
- Corrección: `yt-dlp>=2026.7.4` pasa a ser dependencia declarada en
  `requirements.txt`; `_download_ytdlp`/`_download_direct_video` devuelven
  `OperationResult` con `error_type` (`not_installed`, `extractor_error`,
  `auth_required`, `network_error`, `rate_limit`, `unsupported_url`,
  `file_too_large`); `render_video()` propaga `source_used`/`fallback_reason` y
  `/api/render-video` los expone en el JSON y en la UI. `doctor --scope all` reporta
  ausencia/version de `yt-dlp` como `degraded` (ya lo hacía para ffmpeg/ffprobe, ver
  #46). Se agregó soporte opcional de cookies (`YTDLP_COOKIES_FILE`) para contenido
  que requiera sesión, y `detect_platform` ahora reconoce `tiktok.com` (antes caía a
  `"web"`).
- Evidencia: `tests/test_video_source.py` (14 casos, mocks de `subprocess.run`, sin
  red real).
- Estado actual: **resuelto**; verificado manualmente contra el link real de
  ejemplo en esta sesión.
- Riesgo residual: yt-dlp es scraping no oficial de cada plataforma — sigue
  requiriendo actualizarse (`pip install -U yt-dlp`) cuando una plataforma cambie su
  reproductor y rompa el extractor correspondiente.

## 50. `/api/preview` y `/api/publish-reel` rechazaban todo `video_id` generado

- Reproducción 2026-07-28: usuario reportó que un reel armado desde
  `https://www.facebook.com/reel/2834912173534528` "no descarga" y el navegador
  mostraba el error nativo "No video with supported format and MIME type found".
  La descarga y el render (verificados con ffprobe: h264 1080×1920 + aac) eran
  válidos — el problema aparecía recién al pedir `/api/preview/{video_id}.mp4` por
  HTTP, algo que las pruebas anteriores de esta sesión no habían ejercitado porque
  llamaban a `render_video()` directo en Python, sin pasar por el servidor.
- Causa raíz: `render_video()` generaba `video_id = uuid.uuid4().hex[:12]` (12
  caracteres hex), pero `video_reel_manager._safe_object_id` exige `[a-f0-9]{16,64}`
  al validar el `video_id` de vuelta en `/api/preview` y `/api/publish-reel`. Todo
  `video_id` generado fallaba esa validación → 400 `{"error": "video_id inválido"}`
  en vez del video → el `<video>` del navegador interpretaba el JSON de error como
  intento de video y mostraba el error de formato/MIME no soportado. Bug
  preexistente, independiente de yt-dlp y de la plataforma de origen (afectaba a
  cualquier video renderizado, no sólo Facebook); no detectado antes porque el flujo
  de video nunca tuvo QA automatizada contra el servidor HTTP real (ver #5).
- Corrección: `video_id` ya no se trunca (`utils/video_renderer.py::new_render_id()`,
  32 caracteres hex, dentro del rango que exige `_safe_object_id`).
- Evidencia: `RenderIdContractTests.test_new_render_id_passes_safe_object_id`
  (`tests/test_video_source.py`) ata ambos contratos entre módulos; verificado además
  con una llamada HTTP real de punta a punta (`render-video` → `preview`) contra el
  link de Facebook reportado.
- Estado actual: **resuelto**.
- Riesgo residual: ningún otro generador de ID truncado en el repo viola el rango de
  `_safe_object_id` (se revisó `grep uuid4().hex\[:` completo), pero un futuro cambio
  que trunque un ID nuevo por debajo de 16 chars reproduciría la misma clase de bug
  si no se agrega un test de contrato equivalente.

## 50. El backlog anterior al 27/07 podía publicarse durante el arranque

- Reproducción 2026-07-27: Web tenía 60 entradas anteriores al corte, Meta 425 y la
  cola social 23 estados históricos.
- Causa raíz: no existía una operación durable de corte por fecha; vaciar archivos
  habría destruido trazabilidad.
- Corrección: `queue-cutover` separa payloads completos en
  `queue_cutover_archive.json`, registra eventos, conserva backup y rechaza fechas
  desconocidas. `ARTICLE_NOT_BEFORE_DATE` evita volver a ingerir artículos previos.
- Evidencia: `tests.test_queue_cutover`; reporte posterior con 0 entradas anteriores
  al corte y 0 fechas desconocidas.
- Estado actual: **resuelto**.
- Riesgo residual: el archivo de archivo supera 1 MB y debe conservarse según la
  política de backups.

## 51. Preflight Facebook pedía el campo Graph obsoleto `tasks`

- Reproducción 2026-07-27: `/{page_id}?fields=id,name,tasks` devolvió HTTP 400
  código 100, aunque identidad y permisos eran válidos.
- Causa raíz: Meta eliminó ese campo del contrato consultado.
- Corrección: identidad con `id,name`; capacidad mediante `/me/permissions`,
  exigiendo `pages_manage_posts`.
- Test: caso de contrato en `tests.test_preflight`.
- Evidencia: preflight real `success` y consulta posterior del post HTTP 200.
- Estado actual: **resuelto**.

## 52. Bootstrap social podía encolar una noticia antes de tener URL Web

- Reproducción: Meta contenía noticias sin `web_url`; los runners podían recrear un
  backlog que no tenía preview ni evidencia de publicación Web.
- Causa raíz: bootstrap desde `noticias_meta.json` no exigía la transición durable
  `web publicada → URL sincronizada`.
- Corrección: Facebook y el flujo automático normal de Instagram sólo incorporan
  entradas con URL Web verificable; el resto queda diferido y contabilizado como
  `blocked_missing_web_url`. Desde 2026-08-03 existe una excepción acotada para una
  promoción manual `candidate→automatic` de Instagram (ver #83).
- Tests: `tests.test_social_stage_results`.
- Estado actual: **resuelto**.

## 53. Canary Instagram consultaba el campo de Facebook `permalink_url`

- Reproducción 2026-07-27: Instagram publicó el canary y devolvió ID, pero la
  verificación posterior quedó `degraded` al consultar `permalink_url`.
- Causa raíz: el verificador compartía el mismo nombre de campo para ambas APIs.
- Corrección: Instagram usa `permalink`; Facebook usa `permalink_url`.
- Test: `tests.test_canary`.
- Evidencia: permalink de Instagram verificado y cleanup confirmado exactamente una
  vez.
- Estado actual: **resuelto**.

## 54. CMS sin endpoint read-only de capacidad

- Reproducción 2026-07-27: `preflight --scope all` terminó `blocked` sólo en CMS por
  ausencia de `WEBAPP_PREFLIGHT_PATH`.
- Tratamiento: el bloqueo no se convierte en éxito. La escritura se verificó con
  tres publicaciones autorizadas, ID/URL y HTTP público 200.
- Revalidación 2026-08-02: fuentes, OpenAI, R2, Meta y filesystem pasaron; CMS siguió
  `blocked`. La reactivación explícitamente autorizada produjo 17 URLs Web y mantuvo
  esta excepción operativa visible; no cambia el estado del preflight.
- Estado actual: **bloqueado por entorno/repositorio externo**.
- Riesgo residual: autenticación y capacidad no pueden comprobarse sin crear contenido
  antes de cada reinicio.

## 55. El arranque dependía de una consola y no tenía watchdog del host

- Reproducción: supervisor y UI podían quedar detenidos después de un crash o cierre
  de la consola.
- Corrección: scripts idempotentes con preflight/localhost y tareas programadas
  `LaVozRiojana-24x7` y `LaVozRiojana-ManualUI` cada cinco minutos.
- Evidencia: ejecución manual de ambas tareas, `LastTaskResult=0`, mismo PID del
  supervisor y UI HTTP 200.
- Estado actual: **mitigado**.
- Riesgo residual: falta ensayar un reboot completo y un proveedor externo que alerte
  si el propio host queda apagado.

## 56. Una noticia sin fecha podía eludir el corte operativo

- Reproducción 2026-07-27: `_is_too_old` devolvía falso para fecha ausente o inválida,
  aun con `ARTICLE_NOT_BEFORE_DATE` configurada.
- Causa raíz: el comportamiento legacy toleraba fuentes sin fecha, pero no distinguía
  cuándo había un cutoff estricto.
- Corrección: con cutoff activo, una fecha no verificable se expira con motivo
  `article_date_unverifiable_for_cutoff:<fecha>`.
- Test: `test_not_before_date_excludes_previous_articles`.
- Estado actual: **resuelto**.
- Riesgo residual: una noticia legítima sin fecha no se publica automáticamente; queda
  trazable para revisión, que es el comportamiento conservador.

## 57. Test de permalink Instagram dependía del `.env` local

- Reproducción 2026-07-27: Actions run `30306212406` falló sólo en
  `test_instagram_permalink_uses_instagram_media_field`; local pasaba porque heredaba
  `IG_ACCESS_TOKEN`.
- Causa raíz: el test mockeaba HTTP pero no declaraba la credencial ficticia necesaria
  para entrar a esa rama.
- Corrección: `patch.dict` con token de prueba; nunca se lee una credencial real.
- Evidencia: reproducción completa con `PYTHON_DOTENV_DISABLED=1`, 217 tests OK.
- Estado actual: **resuelto**; Actions run `30308227631` quedó verde.
- Riesgo residual: ninguno conocido; el workflow mantiene aislamiento explícito.

## 58. Un rechazo social terminal no conservaba diagnóstico externo

- Reproducción 2026-07-27: el ciclo #5 terminó `degraded`; Instagram devolvió
  `request_rejected` para una nota, pero el evento dead-letter sólo conservó el
  motivo y `run_ig.log` no registró HTTP/código/subcódigo.
- Causa raíz: los runners usaban `OperationResult` para decidir el estado, pero
  descartaban su diagnóstico antes de llamar a `mark_dead_letter`.
- Corrección: `OperationResult.failure_metadata()` limita la evidencia a campos
  seguros; los runners Facebook/Instagram escriben el fallo en sus logs rotativos y
  el journal terminal recibe esos metadatos. No se copia el mensaje ni el cuerpo
  externo arbitrario.
- Evidencia: tests
  `test_request_rejection_is_logged_and_dead_letter_keeps_safe_diagnostics` y
  `test_dead_letter_persists_safe_external_diagnostics`; suite aislada 219/219.
- Estado actual: **corregido para fallos futuros**. El rechazo histórico no puede
  enriquecerse retroactivamente sin inventar evidencia; queda `no reproducido` porque
  el ciclo #6 publicó correctamente en Instagram.
- Riesgo residual: un error externo puede requerir consultar Meta read-only para
  interpretar códigos; una respuesta sin JSON sólo conserva HTTP/tipo interno.

## 59. El gate de dry-run no aceptaba JSON UTF-8 con BOM de PowerShell 5.1

- Reproducción 2026-07-27: `Out-File -Encoding utf8` desde Windows PowerShell 5.1
  creó `dry-run.json` con BOM y `verify_ci_safety.py` terminó con
  `JSONDecodeError`.
- Causa raíz: el lector usaba `encoding="utf-8"` aunque el runbook es Windows-first.
- Corrección: lectura `utf-8-sig`, compatible tanto con archivos con BOM como sin él.
  Las validaciones de `status=success` y `production_calls=false` no cambian.
- Evidencia: test
  `test_dry_run_gate_accepts_windows_powershell_utf8_bom` rojo antes de corregir y
  ejecución real del gate local verde después.
- Estado actual: **resuelto**.
- Riesgo residual: ninguno conocido para UTF-8; otros encodings continúan rechazados.

## 60. La fecha editorial no era una base confiable para elegir el backlog inicial

- ID: `LVR-071`; severidad alta.
- Reproducción 2026-07-27: el cutoff por fecha debía rechazar cualquier entrada sin
  fecha, aunque su timestamp de cola fuera reciente.
- Causa raíz: se usaba metadata externa incompleta para una decisión operativa
  interna.
- Corrección: `queue-cutover --keep-latest 20` usa timestamps durables, exige orden
  conocido, hace update multiarchivo y archiva payloads completos. Aplicación real:
  Web 33→20, Meta 37→20, Social 0; `unknown_order=0`.
- Tests: `tests.test_queue_cutover` (reporte inmutable, aplicación, trazabilidad y
  timestamp ausente).
- Estado actual: **resuelto**.
- Riesgo residual: empates del mismo segundo se resuelven por orden durable de lista;
  no se afirma una hora editorial que la fuente no publicó.

## 61. El feedback editorial podía repetir respuestas y descartaba el sexto intento

- ID: `LVR-072`; severidad alta.
- Reproducción: el feedback sólo llevaba una frase genérica y warnings; no incluía el
  intento anterior. Al agotar revisiones, siempre se reconstruía el fallback original.
- Corrección: payload anterior completo, instrucciones por todos los warnings,
  detección de campos materiales, historial por intento y publicación degradada del
  sexto resultado únicamente si no hay bloqueos duros.
- Tests: `EditorialTests` cubre payload real a OpenAI mockeado, múltiples motivos,
  ausencia de cambio material, score aislado y sexto intento.
- Estado actual: **resuelto**.
- Riesgo residual: la calidad lingüística sigue dependiendo del modelo; los cambios y
  rechazos ahora son observables.

## 62. Facebook no verificaba el preview ni usaba el mensaje solicitado

- ID: `LVR-073`; severidad media.
- Reproducción: `_build_message` podía omitir el título cuando existía
  `texto_instagram`; el cliente enviaba el link sin comprobar el HTML/`og:image`.
- Corrección: caption compartido, mensaje título+caption+URL y prewarm SSRF-safe con
  timeout, Content-Type y límite de bytes.
- Tests: `FacebookClientTests` verifica mensaje, dos GET, OG ausente y ausencia de
  llamada Graph ante fallo.
- Estado actual: **resuelto**.
- Riesgo residual: Meta conserva su propia caché; el prewarm demuestra disponibilidad,
  no controla el momento exacto en que Meta refresca un preview previo.

## 63. El límite de una publicación por ciclo hacía crecer el backlog

- ID: `LVR-074`; severidad alta operativa.
- Reproducción: Web creció 24→26→29→33 y emitió `backlog_growing`.
- Corrección: deployment mode inyecta Web ilimitada, sin cupo por categoría, y 8 por
  cada plataforma Meta/ciclo. Los backoffs y kill switches no cambiaron.
- Tests: `test_operational_limits_are_unlimited_web_and_eight_per_meta_channel`.
- Estado actual: **corregido; pendiente de observar ciclos reales con el nuevo cupo**.
- Riesgo residual: OpenAI, R2, CMS o Meta pueden reducir throughput; las colas y alertas
  siguen siendo el criterio operativo.

## 64. Sustantivos editoriales genéricos generaban revisiones innecesarias

- ID: `LVR-075`; severidad media.
- Reproducción real ciclo #8: “Fallecimiento”, “Trágico”, “Avanza” y “Están” fueron
  reportados como `invented_proper_noun`; antes también ocurrió con conectores como
  “En Capital”.
- Causa raíz: el detector confundía una mayúscula de inicio con una entidad.
- Corrección: una palabra capitalizada aislada al comienzo de una oración no se trata
  como entidad; nombres de varias palabras, acrónimos y entidades dentro de la oración
  siguen validados. También se eliminan conectores iniciales antes de comparar y se
  usa mayor temperatura sólo en revisiones para promover cambios estructurales.
- Tests: `test_generic_editorial_nouns_and_leading_connectors_are_not_proper_names`,
  `test_validation_still_rejects_single_invented_name_inside_sentence`,
  `test_validation_rejects_invented_facts` y verificación de temperatura de revisión.
- Estado actual: **resuelto para ciclos posteriores al reinicio del commit**.
- Riesgo residual: el reconocimiento heurístico no reemplaza NER; un nombre inventado
  de una sola palabra usado exclusivamente al comienzo de una oración puede no ser
  detectado, mientras los nombres internos y de varias palabras siguen cubiertos.

## 65. Números escritos con palabras se trataban como cifras inventadas

- ID: `LVR-076`; severidad media.
- Reproducción real ciclo #8: una fuente decía “tres automóviles” y “dos unidades”,
  mientras la revisión usó `3` y `2`; el validador emitió
  `invented_number:2`/`invented_number:3` durante seis intentos.
- Causa raíz: `_extract_numbers` sólo reconocía dígitos y no equivalencias numéricas
  básicas en español.
- Corrección: la extracción normaliza números cardinales explícitos escritos con
  palabras y dígitos al mismo valor antes de comparar. Los artículos `un`/`una` no
  equivalen automáticamente a `1`, y una cifra verdaderamente ausente (`99`)
  continúa fallando.
- Tests:
  `test_validation_accepts_numeric_digits_when_source_uses_spanish_words` y
  `test_validation_does_not_treat_articles_as_numeric_one`, además de
  `test_validation_rejects_invented_facts`.
- Estado actual: **resuelto para ciclos posteriores al reinicio del commit**.
- Riesgo residual: la comparación sigue siendo una defensa heurística por presencia,
  no una validación semántica de la relación entre cada cifra y el hecho descrito.

## 66. El prewarm exitoso de Facebook no dejaba evidencia explícita

- ID: `LVR-077`; severidad baja.
- Reproducción: un fallo de prewarm quedaba registrado y bloqueaba Graph, pero el caso
  exitoso sólo podía inferirse porque la publicación posterior había ocurrido.
- Causa raíz: faltaba un log estructurado en la rama `success`.
- Corrección: el cliente registra HTTP de página, HTTP de imagen y bytes leídos, sin
  copiar URLs firmadas, tokens ni contenido.
- Test: `test_link_preview_prewarm_requires_public_og_image` exige la evidencia en el
  logger rotativo.
- Estado actual: **resuelto para ciclos posteriores al reinicio del commit**.
- Riesgo residual: la disponibilidad verificada no controla cuándo Meta refresca su
  caché interna.

## 67. Una página Web recién publicada puede tardar en estar disponible para Meta

- ID: `LVR-078`; severidad media operativa.
- Reproducción real ciclo #10: Web publicó 6/6, pero tres de ocho URLs seleccionadas
  por Facebook devolvieron HTTP no válido durante el prewarm. Facebook terminó
  `degraded` 5/8.
- Causa raíz: propagación pública transitoria entre la confirmación del CMS y la
  lectura posterior desde el host; no se reprodujo como fallo permanente.
- Mitigación: el prewarm evita llamar a Graph, devuelve `degraded` y conserva el
  elemento pendiente. El ciclo #11 publicó 8/8 y terminó `success` 4/4.
- Evidencia: `fb_client.log` conserva los fallos
  `link_preview_page_http_error` y los prewarms posteriores con HTTP 200, tipo imagen
  y bytes leídos. Los tests confirman que un prewarm fallido no llama a Graph.
- Estado actual: **mitigado y recuperado automáticamente en el ciclo siguiente**.
- Riesgo residual: una propagación prolongada retrasa Facebook; se mantiene visible y
  durable, sin publicación parcial ni outcome ambiguo.

## 68. El topic_key del router editorial puede no agrupar el mismo hecho

- ID: Fase 1 router editorial premium; severidad media, aceptada.
- Descripción: `utils/editorial_router.py::compute_topic_key` es un fingerprint
  determinístico (entidades capitalizadas que no son inicio de oración + localidad +
  categoría + fecha), sin embeddings ni clustering externo por decisión explícita del
  producto. Dos títulos sobre el mismo acontecimiento que no comparten ninguna entidad
  capitalizada (por ejemplo, uno omite el nombre propio que el otro sí incluye) pueden
  recibir `topic_key` distintos y no contar como el mismo tema para el cap de 12h/2
  publicaciones de Instagram.
- Causa raíz: restricción explícita de producto (sin IA adicional ni costo de
  embeddings para esta clasificación).
- Mitigación actual: ninguna automática; es una limitación aceptada de un enfoque
  determinístico y económico. El motivo de cada decisión queda trazado en
  `data/editorial_routing_events.json` para auditoría manual.
- Estado actual: **aceptado por diseño**, documentado en `docs/DECISIONS.md`
  (2026-07-30).
- Riesgo residual: en el peor caso, más de dos publicaciones automáticas de Instagram
  sobre el mismo hecho si sus títulos no comparten entidades — el gate de vínculo
  riojano y el resto de límites operativos existentes siguen vigentes de todos modos.

## 69. Cada render estático de Remotion re-bundlea desde cero (medido) — RESUELTO 2026-07-31

- ID: Fase 4 sistema visual Remotion; severidad media, aceptada para el volumen actual.
- Descripción: `utils/remotion_renderer.py::render_still` invoca
  `npx remotion still` una vez por slide; cada invocación re-bundlea el proyecto
  (no hay bundle cacheado ni servidor persistente). El benchmark medido
  (`scripts/benchmark_static_render.py`, ver `docs/METRICS.md`) dio ~19s promedio
  por paquete premium con Remotion vs ~0.03s con el fallback Pillow.
- Causa raíz: decisión de implementación simple para la primera entrega (reutiliza
  el mismo patrón de subprocess que ya usaba `utils/video_renderer.py` para Reels).
- Mitigación aplicada (rediseño "Editorial Cinemática Riojana", ver
  `docs/DECISIONS.md`): `remotion/render_server.mjs` bundlea una sola vez por proceso
  y reusa un browser Chromium entre renders vía `@remotion/bundler`/`@remotion/renderer`
  embebidos, expuesto por HTTP local. `render_still()` lo intenta primero y cae al
  `subprocess` viejo si no puede levantar — mismo contrato de retorno, ningún caller
  cambió. Benchmark re-medido con los mismos 10 fixtures: **19.119s → 2.881s promedio
  por paquete (~6.6x)**, ~1.0-1.25s por slide individual.
- Estado actual: **resuelto** para el mecanismo de render en sí. Con esa mejora,
  `AUTOMATIC_STATIC_RENDER_ENGINE` pasó de `pillow` a `auto` por defecto (intenta
  Remotion, cae a Pillow sin bloquear una publicación real) — ver `docs/RUNBOOK.md`.
- Riesgo residual (nuevo, menor): el servidor persistente cachea el bundle en
  memoria/disco (`remotion/.render-cache/`) mientras el proceso vive — si el código de
  `remotion/src/` cambia con el servidor corriendo, hay que reiniciarlo manualmente
  para que sirva la versión nueva (se detectó exactamente este comportamiento durante
  el desarrollo: un render devolvió bytes idénticos a un fix recién aplicado hasta
  matar el proceso viejo). No hay invalidación automática todavía.

## 70. El render Remotion de slides premium no detecta overflow de título — RESUELTO 2026-07-31

- ID: Fase 4 sistema visual Remotion; severidad baja.
- Descripción: el renderer Pillow (`utils/premium_renderer.py::render_slide`)
  mide el alto real del texto envuelto y emite `titulo_desborda` cuando excede el
  espacio disponible; el path Remotion (`PremiumSlide.tsx`) no realiza esa medición
  y no genera la advertencia equivalente. Confirmado en el benchmark: el único
  fixture con título largo (~190 caracteres) produjo `titulo_desborda` sólo en la
  fila Pillow.
- Causa raíz: medir overflow de texto renderizado por React requiere una técnica
  distinta (por ejemplo, `useLayoutEffect` + `getBoundingClientRect` dentro de la
  composición, o post-procesar el PNG) que no se implementó en esta entrega.
- Mitigación aplicada (rediseño "Editorial Cinemática Riojana"):
  `remotion/src/shared/fitText.ts` mide con Canvas 2D real (Remotion renderiza en
  Chromium headless de verdad) y hace auto-fit + wrap por palabra completa con
  búsqueda binaria de tamaño de fuente, devolviendo `overflow: true` cuando ni el
  tamaño mínimo evita que el bloque exceda el alto disponible — mismo contrato
  conceptual que `_fit_title`/`_wrap_text` en Python. Un título con una palabra sin
  espacios más ancha que el lienzo (identificador, URL) se corta a nivel de carácter
  como último recurso, para que nunca se desborde visualmente pase lo que pase con el
  contenido.
- Estado actual: **resuelto visualmente** — ningún texto se corta o sale del área
  segura en las composiciones nuevas (`PremiumSlide`, `AutomaticInstagramCard`),
  verificado con fixtures de título muy largo. La propagación de `overflow` como
  warning estructurado hacia Python (equivalente a `titulo_desborda`) **no** se
  implementó — requeriría un canal de metadata fuera del PNG que no se justificaba
  para esta entrega; queda como mejora futura.

## 71. La biblioteca premium exponía una ruta de filesystem como miniatura

- ID: rediseño Estudio Premium (`feature/premium-studio-ux`); severidad media.
- Reproducción 2026-07-30: `utils.media_library._asset_row()` devolvía
  `thumb_path` (ruta absoluta local) en el campo `thumbnail`. El navegador no puede
  servir esa ruta y los resultados del buscador eran sólo texto, por lo que el
  operador no podía reconocer visualmente qué imagen estaba eligiendo.
- Corrección: `_asset_row()` devuelve
  `/api/media-library/thumb/{asset_id}`; el GET nuevo valida el ID, resuelve sólo
  archivos dentro de `output/media_library/thumbs/`, rechaza assets purgados o paths
  fuera del directorio controlado y responde JPEG. La UI crea cada `<img>` mediante
  DOM seguro y oculta sólo la miniatura que falla, sin romper el resto de resultados.
- Evidencia: `tests.test_media_library` cubre URL HTTP y path confinado;
  `tests.test_premium_studio_http` cubre JPEG válido, ID inválido y asset purgado
  contra el servidor HTTP real.
- Estado actual: **resuelto en la rama**, pendiente de review/merge.
- Riesgo residual: las filas agregadas de noticias pueden referir una imagen remota
  que ya no exista; ese fallo se muestra como miniatura ausente y la ingesta por link
  se niega si la descarga o el contenido no son válidos.

## 72. La imagen recién asignada podía no aparecer en el preview premium — RESUELTO 2026-07-31

- ID: UX Estudio Premium; severidad media.
- Reproducción: la UI modificaba `slide.asset_id` sólo en memoria, mientras
  `/api/premium/preview` renderizaba el paquete guardado. Si el operador asignaba una
  foto y previsualizaba sin guardar manualmente, el renderer recibía la versión
  anterior. La biblioteca además exigía seleccionar globalmente una imagen y luego
  elegir en otra card dónde usarla, con formularios de link/subida duplicados por
  cada slide.
- Corrección: la galería modal se abre desde el slide de destino y cada miniatura se
  asigna y persiste en un solo paso. Preview y publicación sincronizan el editor
  antes de continuar. Sólo `cover`, `image_text` y `full_image` aceptan imágenes;
  UI, persistencia, importador y ambos renderers ignoran o limpian `asset_id` en los
  tipos exclusivamente textuales.
- Evidencia: `tests.test_premium_studio` cubre cambio de tipo, importación,
  persistencia y renderer; `tests.test_premium_studio_http` verifica el contrato
  HTML/HTTP de la galería y miniaturas. El JavaScript embebido pasa `node --check`.
- Estado actual: **resuelto en la rama**, pendiente de review/merge.

## 73. Instagram podía rechazar el padre Premium si los hijos aún estaban procesándose — RESUELTO 2026-07-31

- ID: publicación parcial Estudio Premium; severidad alta.
- Reproducción: un paquete de cuatro placas quedó `degraded`: Facebook confirmó ID
  externo, mientras Instagram devolvió `request_rejected`. R2 confirmó la creación y
  descarga de los cuatro assets; el cliente creaba inmediatamente el padre después
  de recibir IDs de hijos, sin consultar `status_code`, y descartaba del resultado el
  HTTP/código/subcódigo devuelto por Meta. El detalle exacto de ese intento no puede
  recuperarse retroactivamente porque nunca se persistió.
- Corrección: `meta/ig_client.py` espera `FINISHED` por cada hijo y por el padre antes
  de avanzar. Timeout/error ocurre antes de `media_publish`, se clasifica como
  `not_published` y conserva etapa e índice. `utils/premium_publisher.py` persiste
  `failure_metadata` seguro; la UI muestra etapa y códigos sin copiar cuerpos externos.
- Evidencia: fixtures cubren orden hijo→FINISHED→padre→FINISHED→publish, error de
  procesamiento que detiene el carrusel y persistencia de códigos sin mensaje externo.
- Estado actual: **resuelto en la rama**. El paquete afectado conserva Facebook OK;
  no se reintentó Instagram durante la corrección.

## 74. La UI manual seguía mostrando el diseño viejo pese al rediseño — RESUELTO 2026-07-31

- ID: Editorial Cinemática Riojana, pieza de una sola imagen; severidad alta (el
  rediseño de `AutomaticInstagramCard`/`FacebookOgCard` era efectivamente invisible
  en producción).
- Reproducción: el `.env` local tenía `AUTOMATIC_STATIC_RENDER_ENGINE=pillow` y
  `OG_STATIC_RENDER_ENGINE=pillow` fijados explícitamente (de antes de que el default
  de código pasara de `pillow` a `auto`, ver docs/DECISIONS.md). Una variable
  específica de workflow gana siempre sobre el default seguro (`resolve_engine`), así
  que `generate_instagram_with_engine`/`generate_facebook_with_engine` caían siempre
  al Pillow viejo (badge, logo watermark, iconos FB/IG) sin importar los cambios en
  `remotion/src/`. La vista previa de "Publicaciones" en `http://127.0.0.1:8765/`
  confirmó el síntoma en vivo.
- Corrección: `.env` pasa esas dos variables a `auto` (mismo valor ya recomendado en
  `.env.example`) — Remotion primero, Pillow sólo si falla, nunca bloquea una
  publicación real. Se reinició el servidor de render persistente y la UI manual para
  que tomaran el bundle/entorno nuevos.
- Evidencia: `resolve_engine("automatic")`/`resolve_engine("og")` devuelven
  `"remotion"` con el `.env` corregido; la vista previa de "Publicaciones" en vivo
  muestra el diseño nuevo (masthead de marca, foto + panel de tinta, sin logo
  watermark ni iconos FB/IG del sistema viejo).
- Estado actual: **resuelto**. Queda como recordatorio: un `.env` local con una
  variable de workflow fijada explícitamente sigue mandando aunque el código cambie
  su default — revisar `.env` (no sólo `.env.example`) ante cualquier cambio de motor
  de render que "no se vea".

## 75. Publicaciones truncaba títulos y no generaba un resaltado relevante — RESUELTO 2026-08-02

- Reproducción: `AutomaticInstagramCard` limitaba el panel con foto a tres líneas.
  Cuando el título no entraba al piso tipográfico, `fitText` agregaba una elipsis;
  con localidad y bajada el presupuesto vertical era todavía menor. La sección del
  modo Editorial se mostraba como texto suelto y el flujo manual no poblaba
  `highlight_terms`, por lo que ninguna frase salía azul o roja.
- Corrección: la UI y el backend limitan el título manual a 120 caracteres; el estilo
  explícito `manual_publication` mide con la fuente real y ajusta el panel degradado
  entre 260 y 554 px según título, localidad y bajada. El padding vertical es el 7,5%
  del panel, limitado a 36–48 px por lado; admite cinco líneas y un piso de 32 px. El
  masthead fuerza la bandera Premium; para Editorial usa el
  azul noche `#0B2F4F`, separado del azul más luminoso del destaque. La
  llamada existente de localidad/bajada, con `include_highlight=True` sólo para
  `manual_custom_post`, devuelve una frase de 2 a 4 palabras. Prompt y backend
  priorizan acción + objeto, sujeto + decisión o resultado principal; rechazan
  artículos/preposiciones en los bordes, lugares/fechas aislados y cierres genéricos.
  Una frase final sólo se admite si contiene una acción o resultado concreto. Si
  OpenAI falta o propone texto ajeno, el selector local aplica las mismas reglas.
- Evidencia: tests de `tests.test_domain_units`,
  `tests.test_security_controls.ManualInterfaceSecurityTests` y
  `tests.test_remotion_visual.PremiumSlideSchemaTests`; `npx tsc --noEmit` y ESLint
  sin errores. Renders Remotion azul y rojo con 119 caracteres, localidad y bajada
  mostraron el texto completo y el footer sin superposición; una palabra única de
  120 caracteres también entró en cinco líneas sin elipsis. Renders adicionales de
  título corto, medio con contexto y extremo confirmaron que el degradado acompaña el
  contenido sin franjas vacías excesivas. El default `automatic`
  quedó cubierto como regresión y conserva el comportamiento anterior.
- Estado actual: **resuelto en código y render controlado**. No se publicó en cuentas
  externas durante la validación.

## 76. La card manual se pixelaba al ampliarla en escritorio — RESUELTO 2026-08-02

- Reproducción: la vista previa de Publicaciones entregaba un JPEG de 1080×1350 con
  calidad 90 y el submuestreo cromático por defecto. Esa salida es suficiente a
  tamaño de feed, pero al ampliar en un monitor de PC se hacían visibles los píxeles
  y la compresión alrededor del título y de las palabras destacadas.
- Corrección: sólo para `source=manual_custom_post`, Remotion recibe `scale=2` y
  produce un PNG 2160×2700 sin alterar la geometría 4:5. La conversión final usa JPEG
  calidad 95 y 4:4:4 (`subsampling=0`). `render_still` valida una escala de 0.1–4 y la
  propaga tanto al servidor persistente como al CLI de respaldo. Si durante una
  actualización hay un servidor viejo que no confirma `X-Render-Scale`, su PNG se
  descarta y se usa el CLI compatible.
- Alcance: el flujo automático continúa en 1080×1350/calidad 90; Premium y OG usan
  su escala previa. El fallback Pillow manual genera el mismo 2160×2700/4:4:4, de
  modo que una degradación de Remotion no reduce la resolución. No cambian el
  contrato durable ni los publicadores.
- Evidencia: tests mockeados verifican escala manual 2×, automática 1×, dimensiones,
  4:4:4 y rechazo de escalas inseguras; el test Remotion en vivo valida 2160×2700.
- Estado actual: **resuelto en código y render real controlado**. No se ejecutó
  ninguna publicación externa.

## 77. Manual y automático no compartían el paquete visual completo — RESUELTO 2026-08-02

- Reproducción: ambos flujos renderizaban `AutomaticInstagramCard`, pero el caller
  enviaba `publicationStyle=manual_publication` sólo para
  `source=manual_custom_post`. El automático conservaba sección sin recuadro, panel
  de tres líneas, 1080×1350/calidad 90 y normalmente no traía `highlight_terms`.
- Corrección: `AUTOMATIC_MANUAL_VISUAL_STYLE_ENABLED` es un flag específico, validado
  y apagado por default. Al activarlo, el automático usa el mismo recuadro azul noche
  o rojo, panel/título adaptable de hasta cinco líneas, frase relevante verificable,
  render 2160×2700 y JPEG calidad 95/4:4:4. `FacebookOgCard` recibe el mismo
  `publicationStyle` para recuadro/highlight dentro de su proporción 1200×630.
- Compatibilidad: el flag apagado conserva pixel y contratos previos. Las noticias
  nuevas generan `highlight_terms` en la llamada existente de contexto visual, sin
  una llamada extra a OpenAI. Las ya encoladas derivan la frase con el selector local
  a partir del título; nunca inventa palabras. El campo nuevo en la cola Meta es
  opcional y aditivo, sin migración de JSON.
- Rollout local: el host tiene `AUTOMATIC_MANUAL_VISUAL_STYLE_ENABLED=true`; la tarea
  24/7 continúa deshabilitada y no se ejecutó ningún publicador durante el cambio.
- Evidencia: 35/35 pruebas dirigidas, 413/413 en la suite completa y un render
  Remotion automático real confirmaron 2160×2700, JPEG 4:4:4, recuadro azul noche y
  destaque derivado del título. TypeScript y ESLint no registran errores nuevos.
- Estado actual: **resuelto en código y activado en la configuración local**.

## 78. Reels conservaba el lenguaje visual anterior a las publicaciones — RESUELTO 2026-08-02

- Reproducción: las cards manuales, automáticas y Premium ya compartían tipografías,
  color por sección, textura y destaque relevante, pero `Main.tsx` seguía en Arial,
  con una única transición grande→compacta y un outro separado cacheado. El video se
  percibía correcto pero menos editorial y profesional que las publicaciones.
- Corrección: se agregó `EditorialReel.tsx` como composición aditiva 9:16. Reusa el
  esquema de `Main`, las fuentes locales y los tokens de "Editorial Cinemática
  Riojana"; anima reveal del medio, Ken Burns/parallax, masthead, badge de sección,
  titular escalonado, destaque de frase, reflejos, textura, progreso, compactación y
  un cierre de marca propio. Las animaciones dependen sólo del frame de Remotion.
- Seguridad y compatibilidad: `REEL_CINEMATIC_VISUAL_STYLE_ENABLED` está apagado por
  default y sólo lo consulta `utils/video_renderer.py`, llamado por la UI manual. El
  host lo activa por pedido explícito. `Main`, el outro legacy y ffmpeg permanecen
  como fallbacks; no cambian autopublicadores, colas ni contratos de Meta/CMS. El
  destaque se deriva con las reglas locales existentes y no suma una llamada de IA.
- Evidencia: tests de flag, selección de composición, props/highlight y compatibilidad;
  `tsc`/ESLint sin errores; renders reales con foto, sin foto, rojo y azul; MP4 H.264
  1080×1920 a 30 fps de 11,05 s validado con `ffprobe` y plancha temporal.
- Estado actual: **resuelto en código y listo para la UI manual; sin publicación
  externa durante el QA**.

## 79. Cabecera, sección y footer del Reel perdían presencia al reducirse — RESUELTO 2026-08-02

- Reproducción: sobre el lienzo 1080×1920, el masthead usaba logo de 54 px, la sección
  tipografía de 24 px y el footer texto de 25 px con íconos de 28 px. En una vista
  reducida de teléfono esos componentes existían, pero no se apreciaban claramente.
- Corrección: se centralizaron reservas explícitas en `EditorialReel.tsx`:
  `REEL_HEADER_H=164`, `REEL_SECTION_H=78` y `REEL_FOOTER_H=104`. Logo/nombre de la
  cabecera suben a 74/35 px; logo/texto de sección a 42/31 px; footer a texto de 33 px
  e íconos de 38 px. `REEL_MEDIA_TOP`, `REEL_PANEL_BOTTOM`, progreso y presupuesto del
  título se recalcularon para conservar safe areas reales.
- Evidencia: TypeScript/ESLint sin errores, contrato automatizado de escala y renders
  reales del frame principal y del cierre con título largo y modo Editorial azul.
- Estado actual: **resuelto y activo en la composición cinemática manual**.

## 80. El titular compacto dejaba una franja negra antes del footer — RESUELTO 2026-08-02

- Reproducción: `EditorialReel` reducía el titular a 0,78× manteniendo el ancla
  superior. El alto liberado se acumulaba debajo del texto y formaba una franja negra
  visible antes de la firma inferior.
- Corrección: la compactación obtiene un segundo layout medido y calcula desde su alto
  la posición final del panel completo. Sección y titular mantienen 18 px
  estructurales y el último renglón queda dentro de la safe area del footer. Una
  reserva horizontal y `white-space: nowrap` impiden particiones secundarias.
- Evidencia: contrato automatizado y renders Remotion reales en lectura, transición y
  compacto con título largo; sección y título quedan agrupados, y el último renglón
  queda completo, próximo al footer y dentro de la safe area.
- Estado actual: **resuelto en la composición cinemática manual; sin publicación
  externa durante el QA**.

## 81. El titular reducido desaprovechaba el ancho derecho — RESUELTO 2026-08-02

- Reproducción: escalar uniformemente a 0,78× conservaba los cortes de línea grandes,
  por lo que también encogía el ancho visual y dejaba palabras que podían entrar en
  el mismo renglón repartidas hacia abajo, con demasiado vacío a la derecha.
- Corrección: `fitCompactHeadline` genera un layout independiente de hasta 72 px,
  vuelve a envolver por palabras completas sobre 800 px seguros y hace crossfade con
  el layout grande mediante `compactProgress`. El panel toma el alto real del nuevo
  bloque, de modo que el mejor uso horizontal no reintroduce huecos verticales.
- Evidencia: renders reales en frames 140, 150 y 165 con una frase destacada partida
  entre spans; el compacto usa tres líneas equilibradas, llega cerca del margen
  derecho y conserva todo el texto sin superposición durante el cruce.
- Estado actual: **resuelto en `EditorialReel`; sin publicación externa durante el
  QA**.

## 82. Candidatas quedaba confinada a la columna lateral — RESUELTO 2026-08-03

- Reproducción: la pestaña `Candidatas` reutilizaba `.app`, cuya grilla está pensada
  para Videos (`370px 1fr 300px`), pero sólo contenía un `main`. El navegador ubicaba
  ese único hijo en la primera columna: formularios, botones y cards quedaban en 370
  px mientras más de dos tercios de la pantalla permanecían vacíos.
- Corrección: `#app_candidates` usa una única columna y un shell propio de ancho
  completo. La gestión por identidad queda en un panel lateral y la bandeja pendiente
  en el panel principal; bajo 900 px la bandeja pasa primero y, bajo 640 px, las cards
  usan una sola columna. La carga distingue espera, vacío, error HTTP y resultado;
  conserva `textContent` para todos los datos persistidos.
- Evidencia: contrato unitario del HTML/DOM, JavaScript embebido validado por Node y
  smoke visual Playwright en 1440×1000 y 620×1000 con tres candidatas simuladas; ancho
  de `main` igual al viewport, layout responsivo y cero errores de consola.
- Estado actual: **resuelto en código y QA local aislado**. No se modificaron rutas,
  colas ni estados productivos y no se ejecutó ningún publicador.

## 83. “Enviar a automática” no superaba filtros previos de Instagram — RESUELTO 2026-08-03

- Reproducción: dos candidatas de `policiales` pasaron correctamente a
  `status=automatic` y sincronizaron `route_by_channel.instagram=automatic`, pero el
  ciclo #87 terminó Instagram `no_work`: `included=0`, `omitted_by_policy=5`. El
  bootstrap aplicaba primero `IG_ALLOWED_CATEGORIES`; como los títulos tampoco
  activaban `breaking`, la decisión manual desaparecía de la bandeja sin entrar a la
  cola social.
- Corrección: `manual_automatic_identities()` reconoce exclusivamente transiciones
  durables `candidate→automatic` y `run_ig` las considera un override del filtro
  editorial de categoría. Exige que la ruta real siga en `automatic`, permite que
  esa decisión explícita avance en Instagram aunque no exista URL Web y excluye
  `published_reuse`. Si el ítem ya rotó fuera de `noticias_meta.json`, recupera el
  payload guardado en la candidata y conserva su identidad. `enqueue` reactiva un estado
  `excluded` a `pending`, pero mantiene las protecciones de `completed`, `processing`
  y `dead_letter`.
- Evidencia: tests de categoría fuera de política, ruta candidata, promoción sin URL,
  publicación reutilizada, recuperación sin Meta activo y reactivación real
  `excluded→pending` sobre disco temporal;
  sintaxis del JavaScript y contrato de confirmación/feedback de la UI.
- Estado actual: **resuelto en código**. Las promociones manuales existentes quedan
  reconocidas sin migrar ni cambiar la forma del JSON.

## 84. Instancias duplicadas del servicio en dev y en producción — RESUELTO 2026-08-21

- ID: separación dev/producción; severidad alta (riesgo real de publicar contenido
  duplicado en Facebook/Instagram con credenciales reales).
- Reproducción, dos causas independientes que se dieron en la misma migración:
  1. **Dev (esta PC)**: el host de desarrollo conservaba, desde el arranque
     productivo original del 2026-07-27, dos tareas programadas
     (`LaVozRiojana-24x7`, `LaVozRiojana-ManualUI`) apuntando a este mismo repo.
     Al migrar el servicio a una PC de producción dedicada se mataron los procesos
     activos en dev, pero no se borraron esas tareas — Task Scheduler los volvió a
     levantar solo, cada 5 minutos, con `.env` productivo real
     (`PIPELINE_DEPLOYMENT_MODE=all`, `FB_PUBLISH_ENABLED=true`,
     `IG_PUBLISH_ENABLED=true`). Un ciclo relanzado llegó hasta
     `meta/run_fb.py` antes de detectarse.
  2. **Producción (`C:\LVR`)**: el PID del supervisor vive en
     `data/.supervisor.pid`. Al migrar el historial de colas/dedup (`data/`
     completo) desde dev hacia la PC de producción, reemplazar la carpeta pisó ese
     archivo de PID con uno obsoleto. `cli.py start` dejó de detectar la instancia
     ya corriendo y arrancó una segunda generación completa del supervisor en
     paralelo sobre el mismo `data/`, ambas avanzando de forma independiente hacia
     las etapas de Facebook/Instagram (detenidas antes de que ninguna llegara a
     publicar, confirmado por `logs/run_24x7.log`).
  3. Adicionalmente quedó un servidor de render Remotion (`render_server.mjs`) con
     su árbol completo de `chrome-headless-shell.exe` (GPU, network service,
     renderer) huérfano en dev, invisible a una búsqueda de procesos por nombre
     exacto `python.exe`/`node.exe` porque hay que buscarlo por *contenido* del
     `CommandLine`/ruta del ejecutable, no por nombre de imagen.
- Causa raíz común: no existía una regla operativa explícita de "un solo host
  ejecuta el servicio" ni un procedimiento de migración que pausara/verificara el
  supervisor de origen antes de tocar `data/`.
- Corrección:
  - Se borraron (no sólo deshabilitaron) las tareas programadas en dev y se
    verificó ausencia de cualquier autoarranque relacionado (tareas por contenido
    de acción, registro `Run`/`RunOnce`, carpetas Startup) en dev y en producción.
  - Se estableció la regla dura: el servicio corre **exclusivamente** en la PC de
    producción dedicada; dev nunca ejecuta `cli.py start`/`run_24x7.py`/
    `video_reel_manager.py` ni registra las tareas programadas. Ver
    `docs/RUNBOOK.md` ("Entorno: desarrollo vs. producción") y
    `docs/DECISIONS.md` (2026-08-21).
  - Se documentó que cualquier operación que reemplace `data/` completo debe
    detener el supervisor de destino primero y verificar `data/.supervisor.pid`
    después — no asumir que `cli.py start` va a detectar solo una instancia previa
    si el archivo de PID pudo haberse pisado.
- Evidencia: `Get-CimInstance Win32_Process` filtrado por contenido de `CommandLine`
  (no por nombre de imagen) en ambos hosts, `logs/run_24x7.log` de producción
  mostrando las dos generaciones y sus timestamps, verificación final de una sola
  cadena de procesos y cero tareas/registro/Startup referenciando el repo en dev.
- Estado actual: **resuelto**. Riesgo residual: si en el futuro se vuelve a mover
  `data/` entre hosts, repetir el chequeo de PID antes de reiniciar cualquier lado.

## 85. `meta/run_fb.py` se cuelga y termina en `step_timeout` (10 min) de forma intermitente — CORREGIDO 2026-10-01 (ver resolución)

- ID: observado durante el despliegue del Editorial Context Engine/Story Engine
  (commit `414d281`, 2026-09-13); severidad media, preexistente.
- Reproducción: en el ciclo #447 (post-deploy, 21:03) `run_fb.py` publicó varias
  notas reales (`logs/fb_client.log` con posts exitosos hasta las 21:17) y después
  quedó colgado en alguna, cortando por el `step_timeout` de 10 minutos con
  `status=failed exit=1 0/0`. El mismo patrón ya había aparecido en los ciclos #445
  (18:03) y #446 (19:37), **ambos antes** del deploy de esa tarde — descarta que lo
  haya introducido el Editorial Context Engine. `logs/run_fb.log` muestra además una
  racha larga de HTTP 429 de Facebook (rate limit / preview rechazado) desde el
  2026-09-01.
- Causa raíz: no identificada todavía. Hipótesis abiertas sin confirmar: (a) algún
  post puntual dispara un colgado real en el cliente/SDK de Facebook (llamada que
  nunca vuelve, no un simple rate limit), o (b) el rate limit 429 deja al proceso
  reintentando/esperando sin backoff suficiente y sin cortar antes del timeout de
  la etapa.
- Mitigación actual: ninguna nueva; el `step_timeout` existente corta el proceso
  colgado igual, así que no bloquea el ciclo siguiente ni deja el supervisor
  colgado — Facebook queda `degraded` (publica parcialmente) en vez de bloqueado
  con kill switch caído.
- Estado previo: **abierto, no reproducido en aislamiento**. Pendiente: diagnosticar
  qué post puntual cuelga el script (revisar `logs/fb_client.log` alrededor de cada
  corte para identificar un patrón común) y evaluar subir `step_timeout` de esa
  etapa específica o agregar timeout/backoff explícito dentro de `run_fb.py` en vez
  de depender sólo del corte externo de 10 minutos.
- Riesgo residual: mientras no se diagnostique, cada corte por timeout deja
  publicaciones de Facebook pendientes de ese ciclo para el siguiente (o para
  reconciliación manual), sin pérdida de datos pero con demora.

### Resolución 2026-10-01: bucle de reactivación de la cola social (`LVR-085`)

- ID: `LVR-085`; severidad alta operativa.
- Síntoma: desde el 14–20/09 cada ciclo terminaba `degraded 3/6`; `run_fb` cortaba
  por `step_timeout` (600 s) y `run_ig` fallaba con `Timeout esperando lock` o por
  timeout (1200 s). Último FB completado 20/09, último IG 24/09. ~15.000 líneas
  `reactivated` por día en `social_queue.log` y 133 `.tmp` huérfanos (630 MB) en
  `data/`.
- Causa raíz:
  1. `social_queue.enqueue` reactivaba ítems `expired`; `_expire_pending` los volvía a
     vencer por TTL y el bootstrap los reactivaba en la corrida siguiente.
  2. El bootstrap de FB/IG llamaba a `enqueue` por cada noticia de
     `noticias_meta.json` (1.744 seleccionadas, hasta 30 días) y cada llamada
     reescribía la cola completa (8,7 MB): más de 600 s antes de publicar.
  3. El supervisor mataba `run_fb` con el lock tomado; `run_ig` arrancaba enseguida,
     esperaba 10 s (el lock recién se considera viejo a los 120 s) y fallaba. Cada
     corte a mitad de escritura dejaba un `.tmp` huérfano.
  4. `compact_queue` retira ítems terminales y el bootstrap podía volver a encolarlos
     como nuevos (con `social_queued_at` fresco) aunque la noticia fuera vieja.
- Corrección:
  - `enqueue_many`: una sola escritura por lote; sólo reactiva `excluded` editorial
    (nunca `expired`, `completed`, `dead_letter`, `processing` ni exclusiones
    `operator_*`); `pending` queda intacto.
  - El bootstrap omite noticias con `queued_at` fuera del TTL social o anteriores a
    `SOCIAL_BOOTSTRAP_NOT_BEFORE_TS`; las promociones manuales de IG anteriores al
    corte no se drenan.
  - `record_queue_events` registra eventos de TTL/recuperación en una escritura.
  - `cli.py queue-cutover --social-reset` deja la cola social sin pendientes sin
    tocar Web ni `noticias_meta.json`.
- Operación 2026-10-01: supervisor detenido, backup, `--social-reset --apply`
  (2.577 estados a `excluded`, `cutoff_ts=1790829319`, fijado en
  `scripts/start_24x7_production.ps1`), `.tmp` huérfanos eliminados.
- Tests: `tests/test_social_queue_bootstrap_loop.py`.
- Riesgo residual: el 429 del prewarm de Facebook (ver `LVR-086`).

## 86. Prewarm de Facebook recibe HTTP 429 tras 3–5 posts por ciclo — MITIGADO 2026-10-01

- ID: `LVR-086`; severidad media operativa.
- Síntoma: desde el 20/08, en cada ciclo los primeros 3–5 posts pasan y el resto
  falla en el prewarm con `link_preview_page_http_error` 429, a 1 s entre sí. Las
  URLs que se repiten son las que quedan al final del lote, no URLs defectuosas: las
  mismas responden 200 fuera de la ráfaga.
- Evidencia 2026-10-01: Cloudflare delante (`cf-cache-status: DYNAMIC`,
  `no-store`), `og:image` en `media.lavozriojana.com`; 15 GET seguidos con UA
  `facebookexternalhit` desde el host dieron 200. La app Next del CMS no emite 429
  en notas (sólo en contacto). El 429 coincide con la ráfaga combinada del prewarm
  y del crawler de Meta (re-scrape + post) por cada nota. El re-scrape forzado
  devuelve siempre `scrape_rejected`.
- Mitigación (rama `fix/social-queue-bootstrap-loop`):
  - El prewarm usa UA propio (`FB_LINK_PREWARM_USER_AGENT`, default
    `LaVozRiojana-LinkCheck/1.0`) en vez de suplantar `facebookexternalhit`.
  - Un 429 de página u `og:image` devuelve `link_preview_rate_limited` con
    `next_retry_at` según `Retry-After` (default 600 s), corta el resto del lote, no
    toca el backoff de Meta y loguea `Server`/`CF-RAY`/`cf-mitigated`/`Retry-After`.
  - `FB_INTER_POST_DELAY_SECONDS` (default 0; producción 30) espacia los posts.
- Pendiente: con los headers logueados, atribuir el 429 a Cloudflare o Hostinger y,
  si es Cloudflare, excluir bots verificados del rate limit y cachear `/noticias/*`.

## 87. Contexto oficial en casi todas las notas (LVR-BUG-0001) — CORREGIDO 2026-10-01

- Síntoma: notas de cualquier origen mencionaban organismos provinciales.
- Causa: `editorial_context/bundle.py::_gather_official_snippets` daba por
  relevante una fuente oficial con un solo término compartido ("gobierno",
  "provincia", "acusado") y ofrecía fuentes provinciales también a notas
  nacionales. `bundle_events`: 548 de 1.008 notas con contexto oficial (economía
  64/64, educación 36/37, política 129/144, policiales 162/179).
- Corrección: fuentes `scope=provincial` sólo con señal riojana (localidad en el
  texto o sección local de origen, `RIOJAN_SOURCE_SECTIONS`); relevancia por
  entidad específica, localidad específica o ≥2 términos, excluyendo entidades,
  gentilicios, vocabulario judicial/policial, meses y conectores genéricos. El
  prompt prohíbe agregar organismos que no estén en la noticia original.
- Evidencia: replay sólo lectura sobre 600 notas reales: 12 con contexto (2 %).

## 88. Re-scrape forzado de Facebook rechazado siempre (code 100 / 1611016) — ABIERTO

- Síntoma: `force_facebook_rescrape` devolvía `scrape_rejected` en todos los posts.
- Diagnóstico 2026-10-01 (4 llamadas, sin publicar): Graph responde
  `400 OAuthException code=100 subcode=1611016 "Invalid parameter"` también con una
  URL ajena (wikipedia.org), con token de página y de app, en body y en query, en
  v19 y v23. No depende del sitio ni del formato: es configuración/permiso de la app
  de Meta.
- Mitigación: se loguea código/subcódigo/mensaje y, ante code 100, se omite el
  re-scrape por el resto de la corrida (antes: hasta 8 llamadas fallidas por ciclo).
- Pendiente: revisar la app en Meta for Developers (permisos y acceso a la
  funcionalidad de URL scraping). El Sharing Debugger manual sigue disponible.
- 2026-10-22: sigue igual en todas las corridas (06:33, 07:36, 08:46); registrado
  como `LVR-BUG-0007`.

## 89. Caption de IG/FB desde la web con chips como viñetas y lead cortado — CORREGIDO 2026-10-04

- ID: observado tras activar `IG_CAPTION_FROM_WEB_ENABLED=true` (LVR-IMPROVEMENT-0001);
  severidad media (calidad visible en todas las publicaciones).
- Reproducción: los 93 captions publicados entre el 02/10 y el 04/10 listaban como
  "▪️" los `key_points` de la web, que son chips de ≤32 caracteres ("▪️ Policiales",
  "▪️ La Rioja", "▪️ Convenio de cooperación ambient..."); el lead llegaba cortado por
  `clean_text` ("…la presencia te..."); `#LaRioja` se repetía; en notas con fallback
  editorial el caption mostraba el primer párrafo crudo de la fuente, ajeno al
  título (China Suárez → "El desempleo lo persigue…"). Diagnóstico extra:
  `ig_posted.json` guarda el `texto_instagram` previo, no el caption final.
- Corrección: `utils/social_caption.py` lista sólo puntos de ≥4 palabras que no
  repiten el lead y sólo si hay dos o más; lead recortado a oraciones completas;
  pregunta normalizada con "¿"; cierre "📲 Nota completa en lavozriojana.com";
  hashtags sin duplicados. `web_editorial.source_fallback` (campo opcional nuevo)
  marca el fallback con texto original y redes vuelven al caption propio. El prompt
  del caption pide voseo y una pregunta específica.
- Tests: `tests.test_caption_from_web`. Replay sobre los 105 registros reales con
  `web_editorial`: 0 viñetas basura, 0 cortes, 0 hashtags repetidos.
- Estado actual: **corregido; activo en el host desde el ciclo siguiente al 04/10 01:40 (working tree de `main`, sin commit todavía)**.

## 90. Bajada (`deck`) de la card de Instagram toda en minúsculas — CORREGIDO 2026-10-04

- ID: severidad media (visible en la pieza). 196 de las últimas 200 bajadas de
  Gemini llegaban en minúscula, nombres propios incluidos ("la periodista fue
  invitada al programa de juana viale").
- Corrección: el prompt pide mayúscula inicial y nombres propios;
  `openIA/caption_generator.py::restore_deck_casing` restaura, sólo en bajadas sin
  ninguna mayúscula, los nombres propios tal como la fuente los escribe a mitad de
  oración (ignora títulos en MAYÚSCULAS, artículos y palabras que la fuente también
  escribe en minúscula). Se aplica al generar y al renderizar
  (`layout/image_generator.py::_deck_for_render`), así cubre lo ya encolado. No
  agrega ni cambia palabras.
- Tests: `tests.test_ig_quality_fixes.DeckCasingTests`; replay de 12 bajadas reales
  correctas.
- Estado actual: **corregido; activo en el host desde el ciclo siguiente al 04/10 01:40 (working tree de `main`, sin commit todavía)**.

## 91. Tope diario de publicaciones de Instagram mandaba ítems a dead-letter — CORREGIDO 2026-10-04

- ID: severidad alta operativa. Ciclos #771 y #772: 8 rechazos
  `OAuthException code 9 / subcode 2207042` (tope de posts por 24 h de la cuenta)
  en `media_publish`, clasificados como `request_rejected` con outcome `unknown`:
  cada ítem fue a dead-letter y el ciclo siguiente volvió a chocar con el tope.
- Corrección: `meta/ig_client.py::_is_rate_limit_error` incluye code 9 y subcode
  2207042: backoff compartido (`IG_RATE_LIMIT_BACKOFF_SECONDS`), el ítem vuelve a
  pendiente y la etapa corta el lote. Meta rechaza la publicación antes de
  publicar, por eso no es un outcome ambiguo.
- Tests: `tests.test_ig_quality_fixes.InstagramDailyLimitTests`.
- Riesgo residual: los 8 ítems ya en dead-letter no se recuperan solos; requieren
  decisión del operador.
- Estado actual: **corregido; activo en el host desde el ciclo siguiente al 04/10 01:40 (working tree de `main`, sin commit todavía)**.

## 92. Sesión de Meta invalidada y page token cacheado sin invalidar — CORREGIDO 2026-10-15

- ID: severidad alta operativa. Desde 2026-10-14 01:16 todo Graph respondió
  `OAuthException 190 / subcode 460` (sesión invalidada por cambio de contraseña):
  ni Facebook ni Instagram publicaron por ~44 h y la cola social acumuló 110/118
  pendientes.
- Causas que impedían recuperarse con sólo rotar el `.env`:
  1. `meta/facebook_token_manager.py` reutilizaba `fb_token_cache.json` (del 29/06)
     sin verificar de qué token se derivó, y nada lo invalidaba ante un 190.
  2. Con un Page Token en `FB_PAGE_ACCESS_TOKEN`, `/me/accounts` falla: sólo
     funcionaban user tokens.
  3. `preflight --scope facebook|instagram` consultaba `/me/permissions`, que no
     existe para Page Tokens: falso `failed (400)` con un token válido.
  4. El supervisor carga `.env` al arrancar y los hijos heredan esas variables
     (`load_dotenv()` no las pisa): rotar un token exige reiniciar el supervisor.
- Corrección: la cache guarda `source_fingerprint` (SHA-256 del token de origen) y
  se ignora si no coincide; si `/me` del token configurado es `FB_PAGE_ID` se usa
  directo; `fb_client._api_result` invalida la cache ante 190/401; el preflight cae
  a `debug_token` (scopes del propio token) cuando `/me/permissions` no existe.
- Tests: `tests.test_facebook_token_manager`,
  `tests.test_preflight...test_page_token_permissions_fall_back_to_debug_token`,
  `tests.test_meta_contracts` (invalidación ante 190).
- Riesgo residual: el Page Token nuevo vence el **2026-12-14** (derivado de un user
  token de 60 días). Renovarlo antes y reiniciar el supervisor. El punto 4 sigue
  vigente por diseño.
- Estado actual: **corregido en `fix/meta-page-token`; activo en el host desde el
  reinicio del supervisor del 2026-10-15**.

## 93. Reels automáticos publicados con la plantilla clásica de ffmpeg — CORREGIDO 2026-10-15

- ID: severidad media (marca). Entre 1 y 3 reels por día (`logs/video_renderer.log`,
  09/10–15/10) salían con el overlay clásico PIL+ffmpeg en vez de `EditorialReel`:
  `render_video` caía al fallback cuando Remotion fallaba y `render_reel_item` sólo
  exigía `source_used == "video"`, no el motor.
- Causas de la falla de Remotion: `Timeout while extracting frame` / `delayRender ...
  not cleared after 28000ms` sobre videos fuente de X/paparazzi (HEVC, VFR, GOP
  largo) y `Timed out after 30000ms while setting up the headless browser`.
- Corrección (flags apagados por defecto, activos en el script de producción):
  `REEL_SOURCE_NORMALIZE_ENABLED` re-encodea la fuente a H.264 CFR 30 fps, ≤1080 px,
  GOP 15; `REMOTION_REEL_TIMEOUT_MS` (120000) se pasa como `--timeout`;
  `REMOTION_REEL_ATTEMPTS` (2) reintenta; `REEL_REQUIRE_REMOTION` hace que los reels
  automáticos nunca usen el fallback (`ReelTemplateUnavailable`): el job de X vuelve
  a pendiente (3 intentos) y la nota de paparazzi sale como imagen. La UI manual
  (`video_reel_manager.py`) conserva el fallback.
- QA: render real de un HEVC 1920×1080 GOP 240 generado con `testsrc2`: normalizado,
  `EditorialReel` en 32 s, H.264 1080×1920 30 fps.
- Tests: `tests.test_reel_quality_gates`.
- Estado actual: **corregido en `fix/meta-page-token`; activo desde el reinicio del
  supervisor posterior al 2026-10-15 21:30**.

## 94. El lote publicaba casi todo: el puntaje de paparazzi no filtraba — CORREGIDO 2026-10-16

- ID: severidad media (editorial). Últimos 7 días al 15/10 (`noticias_meta.json`):
  entraron 440 notas y se seleccionaron 345; sin deportes, el 99%. Paparazzi:
  111/119 publicadas, 25 con relevancia ≤ 4 (p. ej. recomendaciones de miniseries
  de Netflix con 1/10). El puntaje sólo ordenaba: lo no elegido en un ciclo volvía
  a competir en el siguiente.
- Además: `nuevarioja_internacionales` competía como "local" (21/22 publicadas,
  p. ej. un candidato peruano llamado Hitler Mussolini); una falla de IA en la
  relevancia de paparazzi asignaba 10 y mandaba la nota primera; Instagram
  publicaba todas las locales (alcance mediano 38–120 cuentas, contra 1.240 de
  espectáculos, `ig_media_insights.json`, 632 posts en 14 días).
- Corrección (flags apagados por defecto, activados en el script de producción):
  `PAPARAZZI_VIDEO_ONLY_ENABLED`, `PUBLISH_PAPARAZZI_MIN_SCORE=6`,
  `PUBLISH_INTERNATIONAL_BUCKET_ENABLED` (umbral 8, 1 por ciclo),
  `IG_LOCAL_CATEGORIES=policiales,sociedad` + `IG_LOCAL_DAILY_MAX=12`; una falla de
  IA deja la nota sin puntaje (pasa al final de la fila; internacional sin puntaje
  no entra). Ver `DECISIONS` 2026-10-16.
- Tests: `tests.test_editorial_criteria`.
- Estado actual: **corregido en `fix/meta-page-token`; activo desde el próximo
  arranque del supervisor**.

## 95. Fuente Infobae Policiales nunca llegó a la reescritura — CORREGIDO 2026-10-16

- ID: severidad media. `main_infobae_policiales.py` corre desde `71a80ad` y deja
  sus notas en `data/noticias_norewrite_infobae_policiales.json`, pero
  `openIA/rewrite_news.py::INPUT_FILES` nunca incluyó ese archivo: 408 notas
  acumuladas (26/08–15/10), ninguna procesada ni publicada.
- 406 de 408 traen video propio de Infobae (`cdn.jwplayer.com`, hasta ~4 min). Si
  se conecta tal cual, `post_to_instagram_detailed` publicaría ese MP4 crudo como
  Reel (sin plantilla EditorialReel, material de Infobae) y Facebook un link.
- Al conectarlo, `ARTICLE_MAX_AGE_DAYS=1` expira las 408 viejas antes de la IA
  (sin publicar).
- Corrección: el archivo se agregó a `INPUT_FILES`; por decisión del operador
  (`DECISIONS` 2026-10-16), la nota con video sale sólo como Reel EditorialReel
  (`INFOBAE_VIDEO_ONLY_ENABLED`, etapa `meta/run_paparazzi_videos.py`), nunca el
  MP4 crudo, más artículo Web; sin video, nota normal. Simulación al 16/10: de las
  408, sólo 5 (del 15/10, todas con video) pasan la antigüedad.
- Verificado en producción el 16/10 (ciclos #1009-#1010): 9 notas reescritas;
  Reels publicados en IG y FB (acoso digital, cambista de Pehuajó, inhibidores en
  Mar del Plata). Un video de jwplayer devolvió 404: reintenta y, si sigue sin
  video, queda en dead-letter sin publicarse en redes como imagen.
- Estado actual: **corregido y verificado**.

## 96. Estado JSON sobredimensionado: cada evento reescribía ~75 MB — CORREGIDO 2026-10-17

- ID: severidad media (rendimiento). `data/queue_events.json` (41,5 MB, 10.000
  eventos) y `data/rewrite_queue_state.json` (34 MB, 7.018 `completed` nunca
  podados) guardaban el texto completo de cada nota (`parrafos`,
  `texto_instagram`, etc.). Cada transición de la reescritura reescribía ambos.
- Evidencia: ciclo #1008 (16/10 20:47–21:17) gastó los 1.800 s de la reescritura
  expirando las ~400 notas viejas de Infobae a ~7 s cada una, sin reescribir nada.
- Corrección: `utils/queue_events.py::compact_item` saca el texto pesado de cada
  evento (conserva identidad, estado y motivos) y `DurableQueue` compacta el
  payload de `completed`/`expired` (el `id` sigue deduplicando; `failed` y
  `dead_letter` conservan el payload completo para revisión). Lo existente se
  compacta en la siguiente escritura (idempotente). Sobre copia de los datos
  reales: 41,5 → 18,8 MB y 33,9 → 12,5 MB. Backups previos en `data/backups/`
  (`*.20261017T0438*`). Tests: `tests/test_state_compaction.py`.
- Incidente durante el despliegue: el supervisor ejecuta el working copy de
  `C:\LVR`; el ciclo #1011 (17/10 01:36) tomó `durable_queue.py` editado a medias
  (`NameError: HEAVY_ITEM_FIELDS`) y la reescritura falló tras reescribir 1 nota,
  que quedó en `processing` y `recover_processing` la devuelve a `pending`. No
  editar archivos del repo con el supervisor activo: preparar en otra rama o
  worktree y aplicar entre ciclos.
- Verificado en producción (ciclo #1012, 17/10 02:54): `queue_events.json`
  18,8 MB y `rewrite_queue_state.json` 12,5 MB, sin `parrafos`; la reescritura
  tardó ~1 min y recuperó la nota que había quedado en `processing`.
- Estado actual: **corregido y verificado**.

## 97. Videos de Infobae con enlace a una versión inexistente (404) — CORREGIDO 2026-10-17

- ID: severidad media. Infobae publica en su JSON-LD un `contentUrl` de JWPlayer
  (`cdn.jwplayer.com/videos/{MEDIA_ID}-{VERSION}.mp4`); con la versión `a9NdgpIU`
  el archivo no existe aunque el video sí. El 16-17/10, 2 de 9 notas de Infobae
  (Tucumán, cine de Entre Ríos) quedaron sin Reel y sin video en la Web.
- Corrección: `utils/jwplayer.py::alternative_mp4` consulta la API pública de
  JWPlayer (`v2/media/{MEDIA_ID}`, la misma que usa paparazzi) y elige otra
  versión MP4 (540p primero). La usan la descarga del Reel
  (`utils/video_renderer.get_source_video`) y la del video Web
  (`pipeline/node_webapp/media._download_remote_video`) cuando el enlace original
  falla. Verificado con los dos videos reales: ambos resuelven a una versión
  existente. Tests: `tests/test_jwplayer.py`.
- El job de Tucumán ya había quedado en dead-letter antes del arreglo y no se
  reintenta.
- Verificado en producción (ciclo #1012, 17/10 03:06): el video de Entre Ríos dio
  404, se reintentó con la versión 540p y el Reel salió en IG y FB.
- Estado actual: **corregido y verificado**.


## 98. Falsos positivos del validador editorial al comienzo de línea y con "uno" — CORREGIDO 2026-10-22

- ID: `LVR-BUG-0005`; severidad media. Entre el 19 y el 21/10 los fallbacks editoriales
  pasaron de 1 a 3 por día (ciclos #1100, #1103 y #1104 `degraded`). En 7 días hubo
  7 bloqueos duros por `invented_number` y 5 por `invented_proper_noun`, y la nota
  salió con el texto casi crudo de la fuente.
- Causa raíz (a): `_match_starts_sentence` hacía `rstrip()` antes de comparar con
  `\n`, así que la excepción de #64 nunca se aplicaba a la primera palabra de una
  línea (tras un título sin punto, la bajada o una viñeta). Tampoco contemplaba
  `¿ ¡ « "`. Casos reales: `Buscar`, `Posible`, `Retomar` (Icardi) y `Versiones`,
  `Informes`, `Reportes` (Bellingham).
- Causa raíz (b): `uno` se traducía a `1` también en el texto generado, donde casi
  siempre es pronombre ("uno de los conductores", "cada uno"). Caso real: choques
  de Famatina/Anguinán y de La Llama (`invented_number:1` durante seis intentos).
- Corrección: el salto de línea y los signos de apertura después de un límite de
  oración cuentan como comienzo de oración. `uno` sigue contando en el original
  (permite `1` en la salida) pero no en el texto generado. Los nombres dentro de la
  oración, incluso entre paréntesis ("(Kremlin)"), siguen validándose.
- Tests: `test_first_word_of_a_line_or_after_opening_marks_is_not_a_proper_name`,
  `test_opening_marks_inside_a_sentence_still_validate_names`,
  `test_validation_does_not_treat_pronoun_uno_as_numeric_one`,
  `test_source_uno_still_allows_digit_one`.
- Riesgo residual: igual que en #64, un nombre inventado de una sola palabra usado
  sólo al comienzo de una línea u oración puede no detectarse.

## 99. Dedup de Instagram contra todo el historial, sin ventana de tiempo — CORREGIDO 2026-10-22

- ID: `LVR-BUG-0006`; severidad media. `_posted_duplicate_reason` comparaba el
  título (Jaccard >= 0.5) contra los 3457 posts de `ig_posted.json`. El 22/10 se
  omitieron, entre otras, un corte de luz en Famatina (0.67 contra un post de hace
  ~61 días), Rugby Chelcos-CRAR (0.50, ~70 días) y una fecha del básquet de
  Chilecito (0.60). Esas notas quedan `SUCCESS deduplicated` y no se reintentan.
  El log no decía qué nota ni contra cuál.
- Corrección: `IG_POSTED_DEDUP_WINDOW_HOURS` (default `0` = comportamiento
  histórico) limita sólo la comparación por título a los posts con `posted_at` dentro
  de la ventana. La coincidencia exacta por clave/URL no tiene ventana, y los
  registros sin `posted_at` se siguen comparando. Se loguean ambos títulos.
  Producción: `72` en `scripts/start_24x7_production.ps1`.
- Tests: `InstagramPostedDedupWindowTests`,
  `test_similarity_filter_skips_title_match_but_keeps_exact_key`.
- Rollback: `IG_POSTED_DEDUP_WINDOW_HOURS=0`.

## 100. Mismo hecho: historias distintas de un evento grande pueden juntarse — ABIERTO 2026-10-23

- Síntoma: en la evaluación sobre notas reales, "García Cuerva destacó la
  Peregrinación a Luján…" (Nueva Rioja) quedó como duplicado de "Miles de
  fieles caminan a Luján…": comparten el ancla "Luján" aunque son dos notas
  distintas del mismo evento.
- Impacto: se pierde una nota (no se publica); no se edita ningún post, porque
  no se marcó como actualización.
- Mitigación: las fuentes no locales no se evalúan y el prompt excluye "otra
  historia dentro de un evento grande". Revisar `same_event_duplicate` en
  `queue_events.json` si aparecen faltantes.
- Límite conocido: la cola Meta casi no guarda bajadas, así que las candidatas
  se comparan sobre todo por título; "Confirmaron muerte cerebral…" no se
  relacionó con el primer vuelco ("puente Virgen India"), porque ningún texto
  dice que el puente está en Sanagasta.

## 101. Cronologías de la web con hechos distintos — CORREGIDO 2026-10-23

- Síntoma: el Story Engine asignaba la misma `storyKey` a notas que sólo
  compartían una localidad y una palabra ("Chilecito" + "joven", "Córdoba" +
  "trasladar"), y la web las mostraba como una cronología. 1103 de 6262 posts
  tenían historia, en 403 historias; 201 con dos o más notas en la web. Ej.:
  `story:bd3731a2cfe7` juntaba un femicidio en Saldán, un bebé trasladado a
  Córdoba, hurtos en Chamical y droga en Chumbicha.
- Corrección: `STORY_ENGINE_AUTO_ENABLED=false` (el agrupamiento automático no
  asigna más historias). Las historias salen sólo de actualizaciones del mismo
  hecho verificadas (`utils/same_event.py`, con ancla), con clave `event:`; la
  nota anterior se pasa a esa historia en el CMS con `PATCH storyKey`.
- Limpieza: `scripts/clear_auto_story_keys.py --apply` quita las claves
  automáticas del CMS (`PATCH storyKey=null`) y del archivo local, con respaldo
  en `output/story_keys_backup_*.json` (`--restore` las vuelve a poner).
- Sin historia, la nota vuelve a mostrar "En contexto" cuando hay antecedentes.

## 102. Carrusel de la mañana rechazado en Instagram sin motivo — CORREGIDO 2026-10-28

- Síntoma: el 28/10 (08:28 y 09:55) el carrusel de la mañana dio
  `instagram=request_rejected` (Facebook salió). El log no decía en qué paso
  ni por qué: `post_image_carousel` devolvía el error de Graph sin registrarlo.
  No fue el tope diario (74/100 en `content_publishing_limit`, y ese caso se
  clasifica `rate_limit`) ni un cambio de código (sin commits desde el 26/10).
- Causa probable: el padre `CAROUSEL` se armaba tras una espera fija de 5 s,
  sin confirmar que las 7 láminas estuvieran `FINISHED`.
- Corrección: cada lámina y el padre esperan `FINISHED` (misma espera que el
  carrusel premium, `PREMIUM_IG_CONTAINER_PROCESSING_*`); `ERROR`/`EXPIRED`
  falla y el timeout queda `degraded`, ambos `not_published`. Todo rechazo
  loguea `stage`, lámina, `code`/`subcode`, `message` y `fbtrace_id`
  ("Carrusel de la mañana de Instagram rechazado ..."). Si vuelve a fallar,
  ese renglón da el motivo.

## 103. OG con fotos compuestas recortadas por la costura — CORREGIDO detrás de flag 2026-10-30

- Síntoma: el OG V2 recorta al centro un hueco de 600×630; en montajes de dos
  paneles (Lali/Tini, carnet de conducir) la costura queda en el medio y corta
  caras o deja media persona; en grillas 2×2 muestra cuatro cuartos de foto.
  En una muestra de 400 fotos, el 22 % de las horizontales son montajes.
- Corrección (`GROWTH_IMAGE_RULES_ENABLED`): díptico con paneles enteros,
  primera columna de la grilla o foto sin barras laterales
  (`utils/growth_image_rules.py`).
- Límite: sin visión no se elige "el panel pertinente"; en montajes de tres
  paneles quedan los dos primeros.

## 104. Sin mediciones a 72 h ni 7 días — CORREGIDO detrás de flag 2026-10-30

- Síntoma: `ig_insights` lee sólo las 30 publicaciones más recientes y
  `ig_media_insights.json` guarda el último valor; en 14 días había 524
  lecturas < 24 h, 48 a 24 h y ninguna a 72 h ni 7 d. Los Reels de Paparazzi,
  premium y formatos sociales no se medían fuera de esa ventana.
- Corrección (`GROWTH_METRICS_ENABLED`): cohortes por edad real y hasta 6
  lecturas extra por ciclo para las piezas que cruzan 24 h / 72 h / 7 d.

## 105. Titulares largos del OG exceden el límite de 5 líneas — ABIERTO 2026-10-30

- Con un título de ~160 caracteres `fit` no encuentra tamaño ≥ 40 px en 5
  líneas y renderiza 7 líneas a 40 px (no se corta: hay alto). Con las reglas
  T02 el último recurso ajusta explícitamente por alto (46→40 px). Las reglas
  no acortan títulos: eso exige una versión editorial corta (P01, fuera de
  alcance).

## 106. Instagram repetía el mismo hecho y dejaba afuera locales — CORREGIDO 2026-10-30

- Síntoma: la licencia de conducir salió 4 veces en el feed (28–30/10), unas 105
  locales en 72 h salieron en Facebook y no en Instagram, de noche sólo salían
  Reels y 34 de 59 posts quedaron sin historia nativa en 48 h.
- Causa: `valid_anchor` rechaza el "mismo hecho" cuando el ancla es un sustantivo
  común; `IG_LOCAL_CATEGORIES` dejaba afuera política/economía/educación/salud;
  el tope de 30 se llenaba a media tarde; 2 historias nativas por ciclo.
- Corrección: `event_related` + `SAME_EVENT_SOCIAL_SKIP`, categorías ampliadas y
  relleno riojano, tope 40 repartido, freno de imágenes con el tope de Meta en
  88/100 e historias de a 4 (ver DECISIONS 2026-10-30).
- Pendiente: los Reels de Infobae, paparazzi y X no pasan por el control del
  mismo hecho (Nancy Godoy: 6 Reels y 5 posts en 3 días).

## 107. Un test de Instagram depende del `.env` real — ABIERTO 2026-10-30

- `test_node_webapp_publisher...test_instagram_skips_similar_without_fabricating_publication_record`
  falla en la suite completa dentro de `C:\LVR`: otro módulo importado antes
  llama a `load_dotenv()` y carga `IG_POSTED_DEDUP_WINDOW_HOURS=72`, con lo que
  la publicación anterior del test (posted_at=123) queda fuera de la ventana.
  En una copia sin `.env` la suite pasa completa. Corrección pendiente: fijar la
  variable en el test.


## 108. Noticiero de la Noche: voz sintética y control factual por coincidencia — ABIERTO 2026-10-30

- La locución es Gemini TTS: la tonada riojana sale por indicación de estilo y
  puede variar de una noche a otra; no hay voz es-AR nativa en Google.
- El control factual compara cifras, nombres propios y días contra el texto de
  nuestras notas: detecta datos agregados, no una paráfrasis que cambie el
  sentido. Por eso las primeras 3 noches el operador revisa antes de publicar.
- El modelo TTS es "preview": si Google lo retira, cambiar
  `NIGHTLY_NEWSCAST_TTS_MODEL`.

## 109. Noticiero V3: límites que no se automatizan — ABIERTO 2026-10-31

- Pertinencia imagen–hecho: la decide un control visual de Gemini con el
  título de la nota (en la edición del 30/10 atrapó el video de "allanamientos
  en zona norte" embebido en la nota del penal, el fichaje y dos paneles de
  estudio). Puede equivocarse en ambos sentidos: el operador revisa
  `visual_plan.json` → `rejected` y las hojas de inspección.
- Subtítulos: alineados sobre el audio real, pero sin anotación humana no hay
  medición de error en ms (mediana/p95). Cobertura medida en los fixtures:
  96–100 % con todas las cifras ancladas; las palabras `interpolated` quedan
  marcadas.
- Escucha: no hubo escucha humana de la mezcla V3 (voz, música −20 dB medido,
  limitador). Pendiente del operador antes de publicar.
- `freezedetect` marca como congeladas las placas tipográficas (`limited`,
  `data`, `service`) y el cierre: son quietas a propósito y cambian los
  subtítulos. No es error por sí solo.
- El timeout del navegador headless al arrancar el render (contención con el
  render server del supervisor) se reintenta una vez.

## 110. Noticiero V4: pendientes de revisión humana — ABIERTO 2026-10-31

- Escucha de la mezcla (voz con la dirección nueva, música a −13 dB, efectos):
  medida, no escuchada.
- El control visual de video puede devolver una lista por cuadro: se combina
  (`merge_frame_checks`). Si devuelve otra cosa, el video queda fuera
  ("sin control visual") y la historia usa foto.
- Los videos de Fénix traen zócalo y un *ticker* abajo: a pantalla completa caen
  en la zona de interfaz de Reels, debajo de los subtítulos.
- La biblioteca guarda notas por 72 h en `data/` y medios en `output/`; si no se
  programa `meta/run_newscast_library.py`, se actualiza recién al correr el
  noticiero (alcanza: el historial web cubre la ventana).


## 111. Noticiero V5: límites conocidos — ABIERTO 2026-11-01

- **Retención sin medir.** La V5 se validó con el material del 31/10, no con
  una edición publicada: no hay datos de que retenga más. Comparar con las
  métricas de `docs/NIGHTLY_NEWSCAST.md` § V5 → Métricas antes de concluir.
- **Voz no escuchada por una persona.** El ajuste de ritmo (≤ 1,08× con Rubber
  Band) y el acorte de pausas se midieron (154–168 ppm), no se escucharon.
- **Guion V5 sin corrida real del modelo.** El prompt nuevo no se probó contra
  Gemini (sin gasto en esta etapa): la demo usó la locución y los textos del
  31/10 con títulos reescritos a mano bajo las reglas nuevas. Si el modelo
  devuelve bloques de más de 36 palabras, el validador pide recortar (hasta 4
  intentos) y los bloques que sigan largos salen; con menos de 3 bloques
  limpios no hay noticiero ese día (`script_rejected`).
- **Video real sólo con prueba corta.** Las notas del 31/10 no tenían video:
  la rama de video (`full` vertical, `band` apaisado) se probó con un render
  corto de dos videos locales, no con una edición completa.
- **Portada y ubicación sólo en Instagram.** `post_reel_video_to_facebook` no
  manda miniatura ni lugar: Facebook elige el cuadro.
- **Tiempo de render.** Con el host ocupado (otros renders del supervisor) el
  video tarda 6–10 min y la portada 1–6 min (cada `npx remotion` bundlea). La
  tarea arranca 20:15 y espera a las 21: hay margen, pero no infinito.
- **Fotos chicas.** Con fotos de 700 px la tarjeta amplía 1,34× y el detalle
  hasta 2,35×: se ven blandas en pantallas grandes. Mejor material en origen
  es la única solución real.
- **Mapa.** Sólo localidades exactas del nomenclador (90). Barrios, parajes y
  calles no se ubican (decisión: nunca adivinar un punto).

## 112. Render server en frío y tope de Instagram consumido por descartadas — CORREGIDO 2026-11-13

- Síntoma: `render_server.mjs no respondió /health dentro de 90.0s` en casi todos
  los ciclos (20 veces el 13/11) e imágenes por el subprocess viejo (~5-7 min cada
  una); la etapa `meta/run_ig.py` terminó `failed` por timeout el 13/11 15:03.
  Además, Instagram nunca llenaba los 8 lugares del ciclo y el relleno local
  acumulaba pendientes de 20-45 h.
- Causa: el bundle tarda ~100 s y el timeout era de 90 s; el servidor se apagaba
  a los 20 min y los ciclos están a ~90 min; cada intento fallido lanzaba otro
  servidor. En Instagram, el tope se aplicaba antes de los filtros que descartan
  o postergan notas.
- Corrección: ver `docs/DECISIONS.md` (2026-11-13). Tests en
  `tests/test_ig_cycle_window.py`.

## 113. Fuente oficial de otro caso y día de la semana inventado en la web — CORREGIDO en rama 2026-11-14 (sin desplegar)

- Síntoma: la nota «Identificaron al motociclista que murió tras chocar contra un
  poste en Anguinán» (13/11/2026, fuente Nueva Rioja) decía «este domingo» (la
  fuente dice «este viernes») y su recuadro «Fuentes consultadas» citaba un
  comunicado del MPF del 06/11 sobre el juicio por otro homicidio.
- Causa 1 (reproducida): `_gather_official_snippets` aceptaba un ítem oficial
  con dos términos en común; los comunes eran «cuando», «primera» y «joven». En
  un replay de 718 notas reales, ese comunicado aparecía en una docena de notas
  ajenas (choques, robos, el juicio de Pity Álvarez).
- Causa 2 (reproducida): `scraping/base_nuevarioja.py` no guardaba la bajada
  (`section.bajada`), que era el único lugar con el día del hecho; la IA no
  recibía la fecha de la fuente y el validador sólo controlaba fechas absolutas.
- Corrección: ver `docs/DECISIONS.md` (2026-11-14). Tests en
  `tests/test_editorial_context_bundle.py::OfficialSameEventTests`,
  `tests/test_editorial_temporal.py` y `tests/test_scraper_fixtures.py`.
- Pendiente: la nota ya publicada sigue con el error (corregirla en el CMS es
  decisión del responsable). Tiempo Popular y Medios Rioja no se revisaron por
  bajadas omitidas. El caption de Instagram usa otro generador y no tiene el
  control temporal.


## 114. Token de Meta vencido sin aviso; etapas que insisten — CORREGIDO 2026-12-16 (renovar token: acción del responsable)

- Observado: desde el 14/12 20:51 todo Facebook/Instagram falla con `[190] Session
  has expired`; 1499 errores en `fb_client.log` en dos días (respuestas a comentarios
  pedían el token una vez por publicación), 19 Reels de paparazzi en dead-letter por
  `invalid_credential` después de renderizarse (~11 min por ciclo), historias nativas
  reintentando un login roto (TypeError de instagrapi 3.1.0) 26 veces.
- Corrección: aviso por correo (`utils/meta_token_watch.py`), renovación guiada
  (`scripts/renew_meta_token.py`), rechazo recordado en proceso, paparazzi sin gastar
  intentos y con chequeo previo, pausa de 6 h para login roto.
- Pendiente: el responsable debe generar el token de usuario y correr el script; las
  historias nativas necesitan `python cli.py native-stories login` interactivo.
  `ALERT_WEBHOOK_URL` no está configurado: las alertas del motor no salen de la outbox.

## 115. Noticiero con hechos repetidos y una sola foto por nota — CORREGIDO 2026-12-16

- Observado (15/12): "Cuatro heridos… San Martín" y "Auto chocó contra una vivienda en
  San Martín" con la misma foto; una foto en 4-7 tomas seguidas; zócalo de TV cortado
  ("…O VIAL DE GRAVEDAD"); pin del mapa bajo los botones de Instagram.
- Corrección y evidencia: `tests/test_newscast_media_variety.py`, render comparado
  antes/después del 15/12 (92,6 s → 82,7 s, sin duplicado ni zócalos).
- Pendiente: notas con una sola foto en origen siguen con pocas tomas distintas.
