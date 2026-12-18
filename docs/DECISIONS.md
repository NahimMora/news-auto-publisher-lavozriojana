# DECISIONS.md

Registro de decisiones importantes del proyecto. Formato por entrada:

```
### YYYY-MM-DD — Título corto de la decisión

**Decisión**: qué se decidió.
**Motivo**: por qué.
**Alternativas rechazadas**: qué otras opciones se consideraron y por qué no se
eligieron.
**Consecuencias**: qué implica esta decisión (positivo y negativo).
**Revisar nuevamente cuando**: condición o fecha que debería disparar una revisión.
```

Agregar una entrada nueva por decisión relevante (arquitectura, proveedor externo,
cambio de proceso editorial, etc.), no por cada commit.

---

### 2026-07-20 — Repositorio git dedicado para AutoPublicador_LaVozRiojana

**Decisión**: crear un repositorio git propio para esta carpeta
(`AutoPublicadores/AutoPublicador_LaVozRiojana`) con remote en GitHub
(`news-auto-publisher-lavozriojana`), en lugar de seguir usando el repo git existente a
nivel `C:\Users\pc10\Desktop`.

**Motivo**: el repo de Desktop tenía su raíz en una carpeta compartida con decenas de
proyectos y archivos personales no relacionados (PDFs personales, otros repos,
accesos directos), y su `.git` dentro de esta carpeta estaba corrupto/incompleto (sin
`HEAD` ni `objects`). Publicar el histórico completo de Desktop a GitHub habría
expuesto contenido sensible sin relación con este proyecto.

**Alternativas rechazadas**:
- Usar el repo de Desktop existente agregando solo estos archivos al commit: descartado
  porque los remotes configurados ahí (`duo-news-app`, `migration-wix-to-wordpress`) no
  corresponden a este proyecto, y el riesgo de arrastrar accidentalmente archivos no
  relacionados en commits futuros era alto.

**Consecuencias**: este proyecto ahora tiene control de versiones real y aislado;
requiere que futuras tareas de git se ejecuten dentro de esta carpeta específicamente
(no asumir que el repo "padre" de Desktop aplica acá).

**Revisar nuevamente cuando**: si se decide consolidar todos los proyectos del
operador en un monorepo, o si se detecta que sigue habiendo cruce accidental entre
repos.

---

### Decisiones de arquitectura inferidas del código existente (sin fecha ni motivo confirmado)

> Estas no son decisiones registradas formalmente — se infieren de la implementación
> actual. Se listan acá como punto de partida; conviene confirmarlas con quien las tomó
> y completar fecha/motivo/alternativas reales, o descartarlas si ya no aplican.

- **Persistencia en archivos JSON planos en vez de una base de datos**: todo el estado
  (colas, historial, dedup) vive en `data/*.json`. Simplifica el deploy (sin servidor de
  DB) a costa de integridad transaccional y backups automáticos. Revisar si el volumen
  de datos empieza a generar problemas de performance o corrupción.
- **Cloudflare R2 como storage de imágenes en vez de servir imágenes desde disco
  local**: necesario porque Instagram/Facebook requieren URLs públicas para las
  imágenes al publicar vía Graph API.
- **Un mismo app de Meta para Facebook e Instagram** (`FB_APP_ID`/`FB_APP_SECRET` =
  `IG_APP_ID`/`IG_APP_SECRET`): simplifica la gestión de credenciales; implica que un
  problema con la app de Meta afecta ambas plataformas a la vez.
- **Instagram restringido a categorías `interior, sociedad, politica` + breaking**
  (`IG_ALLOWED_CATEGORIES`), a diferencia de Facebook que aparentemente publica más
  categorías: sugiere una decisión editorial de mantener el feed de Instagram más
  curado. Confirmar el criterio real.

---

### 2026-07-23 — Mantener JSON y endurecer su integridad

**Decisión**: mantener los contratos JSON existentes e incorporar locks interproceso,
escritura atómica, cuarentena, backups y operaciones read-modify-write protegidas.

**Motivo**: las pruebas reprodujeron pérdida concurrente y corrupción silenciosa, pero
también demostraron que el almacenamiento por archivos puede cumplir la línea de base
sin una migración de infraestructura.

**Alternativas rechazadas**: migrar inmediatamente a SQLite o servicios de colas. No
había evidencia de volumen o rendimiento que justificara el cambio y habría aumentado
el riesgo de compatibilidad con datos productivos.

**Consecuencias**: se conserva el deploy simple y los nombres existentes. Todo
consumidor debe usar `file_manager`; el filesystem debe soportar locks y reemplazo
atómico.

**Revisar nuevamente cuando**: las pruebas de volumen, latencia o filesystem muestren
que estas garantías no alcanzan.

### 2026-07-23 — Resultado funcional estructurado

**Decisión**: todas las etapas supervisadas usan `success`, `no_work`, `degraded` o
`failed`, con contadores y códigos de salida 0/0/2/1.

**Motivo**: un exit 0 del proceso y textos como “publicadas” producían falsos
positivos aun para 0/N o credenciales inválidas.

**Alternativas rechazadas**: seguir parseando stdout o convertir todos los fallos en
warnings.

**Consecuencias**: los scripts hijos deben emitir `LVR_STAGE_RESULT`; salir 0 sin
contrato se considera fallo de integración.

**Revisar nuevamente cuando**: se incorpore un protocolo de observabilidad externo que
preserve la misma semántica.

### 2026-07-23 — Cola durable para reescritura y cuarentena social ambigua

**Decisión**: la reescritura transfiere staging a una cola durable antes de vaciarlo.
En redes, un claim interrumpido después de una llamada externa pasa a dead-letter para
conciliación y no se reintenta automáticamente.

**Motivo**: la primera medida evita pérdida; la segunda evita duplicar una publicación
que pudo haber sido aceptada sin que el cliente recibiera el ID.

**Alternativas rechazadas**: vaciar staging antes de procesar; reintentar a ciegas toda
entrada `processing`.

**Consecuencias**: existe recuperación automática cuando el outcome es localmente
conocido y recuperación manual cuando es externamente ambiguo.

**Revisar nuevamente cuando**: CMS/Meta ofrezcan una clave de idempotencia o consulta
confiable por clave propia.

### 2026-07-23 — Política explícita de fallbacks

**Decisión**: configurar `block`, `allow_non_sensitive` o `allow_all`; por defecto se
permite fallback sólo en contenido no sensible. Policiales, judiciales, menores y
breaking requieren resultado enriquecido sin fallback.

**Motivo**: conservar continuidad sin publicar silenciosamente contenido degradado de
alto riesgo.

**Alternativas rechazadas**: fallback implícito siempre permitido; aprobación humana
obligatoria, porque no existe una decisión editorial que la autorice.

**Consecuencias**: todo fallback se marca y registra; un fallback bloqueado termina en
dead-letter.

**Revisar nuevamente cuando**: el equipo editorial cambie explícitamente la política.

### 2026-07-23 — Dry-run exclusivamente local y UI manual sólo loopback

**Decisión**: `cli.py run-once --dry-run` ejecuta el E2E simulado y nunca el pipeline
real. La UI manual rechaza binds externos y entradas de URL/path no seguras.

**Motivo**: un dry-run no debe devolver éxito ficticio ni tocar cuentas, colas o
archivos reales.

**Alternativas rechazadas**: simular éxito dentro de los publicadores reales; exponer
la UI sin autenticación.

**Consecuencias**: para una prueba externa se necesita un entorno explícito y
credenciales de prueba. El acceso remoto a la UI no está soportado.

**Revisar nuevamente cuando**: se diseñe autenticación y despliegue seguro de esa
interfaz.

### 2026-07-26 — CI Windows-first sin despliegue automático

**Decisión**: ejecutar instalación, `pip check`, suite con deprecaciones como error,
`compileall`, `doctor core`, E2E dry-run y `git diff --check` en `windows-latest`.

**Motivo**: el host y los contratos de proceso son Windows-first.

**Alternativas rechazadas**: CI sólo Linux; usar secretos productivos; desplegar desde
el workflow.

**Consecuencias**: el mismo conjunto de comandos se reproduce localmente. La
protección de `main` debe exigir el check después de publicar el workflow.

### 2026-07-26 — Preflight externo no destructivo

**Decisión**: fuentes, OpenAI, CMS y Meta se verifican sin publicar. R2 usa únicamente
un objeto UUID bajo `healthchecks/` y exige cleanup confirmado.

**Motivo**: un mock no verifica autenticación, permisos, cuota, DNS ni HTML vivo.

**Alternativas rechazadas**: crear una noticia CMS en el preflight general; simular
salud cuando falta endpoint o credencial.

**Consecuencias**: lo no verificable es `blocked` con exit 3. Un cleanup R2 incierto
no puede ser `success`.

### 2026-07-26 — Canary explícito y outcomes ambiguos

**Decisión**: el canary requiere `CANARY_ENABLED=true` y confirmación por argumento,
queda fuera de colas y reserva idempotencia antes de llamar al tercero.

**Motivo**: validar escritura real con máximo impacto de una publicación por canal.

**Alternativas rechazadas**: consumir la cola general; reintentar timeouts a ciegas;
usar contenido sensible o breaking.

**Consecuencias**: una respuesta ambigua queda registrada y requiere conciliación.
El cleanup puede ser manual si no existe endpoint seguro.

### 2026-07-26 — Alertas por outbox y adaptador opcional

**Decisión**: separar detección, dedupe, persistencia y entrega. La fuente durable es
`alert_outbox.json`; el webhook es opcional y está apagado por defecto.

**Motivo**: la falta o caída del proveedor de avisos no debe bloquear el pipeline.

**Alternativas rechazadas**: dashboard nuevo; acoplar detección a un proveedor; enviar
secretos o URLs internas.

**Consecuencias**: un watchdog externo sigue siendo necesario para detectar la muerte
del proceso completo.

### 2026-07-26 — Arranque progresivo y kill switches autoritativos

**Decisión**: iniciar en `observe` y avanzar manualmente por `web_only`, un modo social
parcial y `all`. El modo nunca sobrepasa los switches de web, Facebook o Instagram.

**Motivo**: reducir radio de impacto y evitar que la presencia de una credencial
habilite publicaciones.

**Alternativas rechazadas**: encender todos los canales al iniciar; escalar modos
automáticamente; aumentar límites en el primer despliegue.

**Consecuencias**: las contradicciones fallan en `doctor`; el límite inicial es una
publicación por canal y ciclo.

### 2026-07-26 — Conciliación conservadora de Facebook

**Decisión**: reportar por identidad estable y evidencia; aplicar sólo decisiones
ligadas al `report_id` actual.

**Motivo**: el backlog histórico puede contener publicaciones realizadas, expiradas o
sin URL web y no debe reencolarse en masa.

**Alternativas rechazadas**: similitud de título como evidencia; vaciar la cola;
reintentar ambiguos; marcar publicado sin ID.

**Consecuencias**: los elementos no decididos permanecen intactos y trazables.

### 2026-07-26 — Condición para declarar 24/7

**Decisión**: no declarar 24/7 hasta completar gates A–I, merge aprobado, tag posterior
al merge y evidencia externa por canal.

**Motivo**: código verde y contratos mockeados no prueban el host ni los terceros.

**Consecuencias**: el tag propuesto `v1.0.0-reliability-baseline` no se crea durante
esta preparación; cualquier integración `blocked` impide habilitar su canal.

### 2026-07-26 — yt-dlp como única herramienta de descarga de video fuente

**Decisión**: usar `yt-dlp` (declarado en `requirements.txt`) como único mecanismo de
descarga de video fuente para el pipeline manual de reels, para Instagram, YouTube,
TikTok, X/Twitter, Facebook, Vimeo y cualquier otro sitio soportado por su extractor
genérico, en vez de agregar herramientas específicas por plataforma.

**Motivo**: investigación de esta sesión (julio 2026) confirmó que yt-dlp es la
herramienta open-source más activamente mantenida del ecosistema (releases casi
semanales, reacciona en horas/días cuando una plataforma rompe su reproductor) y ya
cubre las 4 redes pedidas con una sola herramienta. Se verificó en vivo contra un link
real de Instagram (`instagram.com/p/Daj2ZQFsRik/`) sin necesidad de cookies.

**Alternativas rechazadas**: `instaloader`/`gallery-dl` específicos de Instagram — sólo
aportarían valor para scraping masivo de perfiles/hashtags, fuera de alcance (acá se
ingesta un link individual por vez, pegado manualmente por un operador).

**Consecuencias**: sigue siendo scraping no oficial de cada plataforma (ninguna ofrece
API oficial para descargar contenido de terceros), sujeto a romperse sin aviso cuando
una plataforma cambia su reproductor; requiere `pip install -U yt-dlp` periódico. Se
agregó `error_type` estructurado (`OperationResult`) para distinguir "necesita
actualizarse" de "necesita cookies" de "error transitorio de red", en vez de un
fallback silencioso a imagen.

**Revisar nuevamente cuando**: yt-dlp deje de recibir mantenimiento activo, o el
volumen de uso justifique tercerizar en un proveedor SaaS (Apify, ScrapeCreators)
para no mantener la actualización del extractor in-house.

### 2026-07-26 — Riesgo legal aceptado: sin gate de derechos sobre video de terceros

**Decisión**: el pipeline sigue descargando y re-marcando con el layout LVR cualquier
video fuente (propio o de terceros) sin exigir que el operador confirme titularidad o
licencia antes de procesarlo. No se agrega ningún gate ni validación de derechos.

**Motivo**: decisión explícita del operador del sistema (2026-07-26), priorizando
simplicidad operativa sobre la mitigación de riesgo legal identificada en la
investigación de esta sesión.

**Alternativas rechazadas**: exigir marcar "contenido propio"/"con permiso" antes de
descargar contenido ajeno, usando embed oficial (oEmbed) con atribución como default
para todo lo no confirmado — es el estándar de la industria y la opción de menor
riesgo, pero el operador prefirió no agregar esa fricción por ahora.

**Consecuencias**: descargar y re-publicar contenido de terceros sin permiso expone a
riesgo real de reclamo por infracción de copyright — hay casos recientes (enero 2025)
de medios de noticias demandados específicamente por esto. El riesgo queda aceptado
conscientemente, no por desconocimiento.

**Revisar nuevamente cuando**: se reciba un reclamo real, o el volumen/perfil público
del medio aumente el riesgo percibido lo suficiente como para justificar el gate.

### 2026-07-27 — Corte durable por fecha, sin vaciar colas

**Decisión**: archivar todos los payloads anteriores al 27/07/2026 y conservar
eventos, estados terminales y backups; bloquear nuevas ingestas anteriores mediante
`ARTICLE_NOT_BEFORE_DATE`.

**Motivo**: el operador solicitó publicar sólo noticias de hoy en adelante y el
backlog histórico tenía riesgo de publicación tardía o duplicada.

**Alternativas rechazadas**: vaciar JSON; editar estados manualmente; marcar todo como
publicado; eliminar el historial.

**Consecuencias**: `queue_cutover_archive.json` pasa a ser evidencia durable y debe
entrar en la política de backup/retención.

### 2026-07-27 — Arranque autorizado con perfil externo al `.env`

**Decisión**: no modificar ni imprimir el `.env` histórico. El arranque usa
`scripts/start_24x7_production.ps1`, fija el modo y los kill switches explícitamente,
mantiene canary apagado y exige `doctor supervisor` verde.

**Motivo**: el `.env` conserva Web activa pero no declara un deployment mode; el
default seguro `observe` detecta correctamente esa contradicción.

**Alternativas rechazadas**: relajar `doctor`; convertir contradicciones en warnings;
sobrescribir secretos/configuración histórica.

**Consecuencias**: el script es la fuente operativa del perfil de este host. El
heartbeat registra fingerprint, fecha, operador y backup sin secretos.

### 2026-07-27 — Watchdog local idempotente

**Decisión**: Task Scheduler ejecuta cada cinco minutos los scripts de supervisor y
UI manual. La UI sólo acepta loopback y rechaza un servicio desconocido en el puerto.

**Motivo**: un proceso detached no cubre crashes ni cierres accidentales.

**Alternativas rechazadas**: plataforma de monitoreo nueva; exponer la UI; iniciar
instancias sin comprobar PID/puerto.

**Consecuencias**: la recuperación esperada es menor a cinco minutos mientras el host
y Task Scheduler estén activos. Sigue pendiente un watchdog externo y un reboot real.

### 2026-07-27 — Bloqueo CMS read-only no se falsea

**Decisión**: conservar `preflight_cms=blocked` mientras no exista un endpoint GET
autenticado con versión/capacidades.

**Motivo**: una publicación real valida escritura, pero no reemplaza un chequeo seguro
para cada arranque.

**Consecuencias**: el servicio fue activado por autorización explícita. El límite
inicial de uno por ciclo fue reemplazado luego por la decisión documentada “Web sin
cupo y Meta con ocho por ciclo”; no se declara release 24/7 listo ni se crea el tag.

### 2026-07-27 — Línea de base por orden durable, no por fecha editorial

**Decisión**: conservar las 20 noticias únicas más recientes según los timestamps
durables de Web/Meta. Archivar el resto con payload y evento; no marcarlo como
publicado sin evidencia externa.

**Motivo**: algunas fuentes omiten o degradan la fecha editorial. El timestamp de cola
se genera dentro del sistema, permite un orden reproducible y no depende del HTML.

**Consecuencias**: `ARTICLE_NOT_BEFORE_DATE` queda apagado en el perfil operativo. Un
item sin timestamp durable bloquea el corte completo. La selección inicial dejó
20/20 en Web y 20/20 en Meta.

### 2026-07-27 — Sexto intento editorial seguro y medible

**Decisión**: cada revisión recibe el intento anterior y todos los warnings. Si el
sexto intento sólo conserva problemas de calidad/similitud, se publica el último
resultado como `degraded`; warnings factuales, judiciales o HTML continúan bloqueando.

**Motivo**: el flujo anterior descartaba mejoras reales y volvía al texto original.
Además, feedback genérico sin el intento previo podía repetir la misma respuesta.

**Consecuencias**: queda `revision_history`, se detecta `revision_no_material_change`
y cambiar sólo el score no cuenta. La política editorial sensible no se relaja ante
datos inventados o afirmaciones inseguras.

### 2026-07-27 — Mensaje y preview verificable de Facebook

**Decisión**: Facebook usa título + caption exacto de Instagram + URL Web. Antes de
Graph, un prewarm SSRF-safe debe validar la página y descargar su `og:image`.

**Motivo**: pasar sólo el campo `link` no demuestra que Meta encontrará una imagen
pública en ese momento.

**Consecuencias**: un preview no verificable difiere la publicación sin outcome
ambiguo. El mismo constructor de caption evita divergencias entre plataformas.

### 2026-07-27 — Web sin cupo y Meta con ocho por ciclo

**Decisión**: el supervisor inyecta Web ilimitada y 8 publicaciones por ciclo para
Facebook y 8 para Instagram.

**Motivo**: el CMS administrado por el operador no aplica rate limit y el cupo anterior
de uno generó crecimiento comprobado de backlog. Meta conserva un límite explícito.

**Consecuencias**: los kill switches y backoffs continúan siendo autoritativos. Un
rate limit corta y conserva el resto pendiente; el límite no implica éxito forzado.

### 2026-07-30 — Router editorial premium: automatic/candidate/suppressed (Fase 1)

**Decisión**: incorporar `utils/editorial_router.py`, un router determinístico y sin
llamadas nuevas a IA que clasifica cada noticia reescrita en `automatic`, `candidate`
o `suppressed` por canal (`route_by_channel.web/facebook/instagram`). Sólo restringe
la selección automática de Instagram, y sólo cuando `EDITORIAL_ROUTER_ENABLED=true`
(por defecto `false`); Web y Facebook conservan exactamente su comportamiento actual.
El cómputo y la persistencia de metadata de ruteo (`data/topic_publication_state.json`,
`data/editorial_candidates.json`, `data/editorial_routing_events.json`) corren siempre
dentro de `openIA/rewrite_news.py::rewrite_noticia`, de forma aditiva, para que la
biblioteca de la Fase 2 tenga datos reales desde el primer día aunque el gate de
Instagram siga apagado.

Regla de tema: dentro de una ventana móvil de 12 horas por `topic_key`, la primera y
segunda publicación de Instagram son automáticas; la tercera y siguientes son
candidatas, salvo `breaking` (reutiliza `utils.editorial_priority.item_is_breaking`,
ya usado para "Último Momento") o `material_update` (detectado por palabras clave
determinísticas, y sólo relevante si ya hubo una publicación previa del tema). Antes
de aplicar esa regla, existe un gate independiente: una noticia sin vínculo riojano
comprobado (`hashtag_localidad`, categoría `interior`, o coincidencia con una lista
fija de localidades/"La Rioja") va directo a candidata para Instagram, incluso como
primera publicación del tema — este gate **no** tiene excepción por `breaking`, a
diferencia del cap de 12h, siguiendo el texto literal de la especificación aprobada.

**Motivo**: separar auditablemente "publicación automática" de "oportunidad editorial
premium" sin costo de IA adicional ni riesgo de alucinar un vínculo riojano
inexistente. La reutilización de `item_is_breaking` para el `breaking` del router es
intencional (consistencia con la cola social existente), aunque su lista de keywords
es amplia — en la práctica, buena parte de policiales/interior/sociedad ya califica
como "Último Momento" y por lo tanto puede superar el cap del tema; se acepta como
comportamiento conocido, no como bug.

**Alternativas rechazadas**: embeddings o clustering externo para `topic_key`
(prohibido explícitamente: costo y latencia); una segunda llamada a OpenAI para
detectar vínculo riojano o actualización material (prohibido: costo, y riesgo de
alucinación); aplicar el mismo gate a Web/Facebook en esta fase (no hay evidencia de
una política más restrictiva ya vigente ahí, y la instrucción explícita es limitar el
cambio a Instagram).

**Consecuencias**: el `topic_key` es un fingerprint determinístico (entidades
capitalizadas que no son inicio de oración + localidad + categoría + fecha) con una
limitación conocida: dos títulos sobre el mismo hecho que no comparten ninguna entidad
capitalizada pueden recibir `topic_key` distintos y no agruparse (ver
`docs/KNOWN_ISSUES.md`). Un fallo del router durante la reescritura nunca reintenta la
llamada a OpenAI (se captura y loguea; la noticia sigue su curso sin metadata de
ruteo, y `meta/run_ig.py` trata la ausencia de metadata como `automatic` para no
bloquear nada por accidente).

**Revisar nuevamente cuando**: se mida en producción cuánto backlog genera candidatas
de Instagram, o el equipo editorial pida ajustar el umbral de dos publicaciones/12h.

### 2026-07-30 — Override manual completo: automatic↔candidate, incluida la publicada

**Decisión**: completar las cuatro transiciones manuales de `docs/PRODUCT.md` (rule
16) en `utils/editorial_router.py`:

- `demote_automatic_to_candidate(identity, reason, operator)` — caso A: una noticia
  automática **todavía no publicada** en Instagram se saca de la selección
  automática (se excluye de `noticias_sociales_pendientes.json` con
  `instagram_state="excluded"`, se actualiza `route_by_channel.instagram="candidate"`
  en `noticias_meta.json`) y se conserva en `data/editorial_candidates.json` con
  `origin="operator_demotion"`. Se niega si ya hay evidencia de publicación
  (usar el caso B) o si hay un claim en curso (`instagram_state="processing"`).
- `add_published_to_candidates(identity, reason, operator)` — caso B: una noticia
  **ya publicada** se agrega a candidatas (`origin="published_reuse"`) para
  reutilizarla en un carrusel premium, sin tocar `ig_posted.json` ni
  `route_by_channel` — el histórico de publicación queda exactamente igual.
- `update_candidate_status(candidate_id, "automatic"|"candidate"|"discarded", ...)` —
  caso C: candidate↔automatic (sincroniza `route_by_channel.instagram` en la noticia
  real si todavía no fue publicada) y candidate↔discarded. Renombrado desde
  `"promoted"` a `"automatic"` para ser simétrico con `route_by_channel`.

Todas las mutaciones usan `update_json`/`update_json_files` (atómicas, con lock) y
son idempotentes: repetir la misma llamada no duplica candidata ni evento, y
devuelve `changed: False`. Cada transición registra un evento en
`data/editorial_routing_events.json` con `previous_route`, `new_route`,
`changed_at_ts`, `changed_by` y `reason` explícitos.

**Motivo**: era un criterio obligatorio de la Fase 1 (rule 16) que había quedado
parcialmente implementado (sólo candidate↔"promoted"/discarded, sin tocar la
noticia real ni cubrir el caso de una noticia ya automática/publicada).

**Alternativas rechazadas**: inferir "ya publicada" desde `route_by_channel` en vez
de evidencia externa real (`ig_posted.json`/`instagram_state=="completed"`) —
`route_by_channel` es una decisión de ruteo, no evidencia de publicación, y usarla
como tal podría demover silenciosamente algo que ya se publicó.

**Consecuencias**: `meta/run_ig.py` ve el nuevo `route_by_channel.instagram` en el
siguiente ciclo de bootstrap (lee `noticias_meta.json` de nuevo cada vez). Una
noticia demovida mientras ya estaba en `noticias_sociales_pendientes.json` con
`instagram_state="pending"` queda `excluded` inmediatamente — no espera al próximo
bootstrap para dejar de ser seleccionable. La pestaña `Candidatas` representa estas
mismas transiciones sin crear estados nuevos: lista sólo `status="candidate"`,
diferencia la publicación reutilizada de la candidata todavía promovible y mantiene
el formulario por identidad como operación secundaria.

**Revisar nuevamente cuando**: se agregue una UI de búsqueda/browse de noticias
automáticas (hoy el operador debe conocer la `identity` — `meta_queue_key`/
`dedup_key`/`canonical_url` — para operar sobre una noticia puntual desde la pestaña
Candidatas; no hay todavía una lista navegable de "automáticas" en la UI).

### 2026-07-30 — Biblioteca multimedia de diez días como agregación, no como copia (Fase 2)

**Decisión**: `utils/media_library.py` no duplica el estado existente. Combina en
memoria, en cada búsqueda: candidatas (`utils.editorial_router.list_candidates`),
noticias de `noticias_meta.json` con evidencia real de publicación (cruzando
`ig_posted.json`/`fb_posted.json`/`noticias_web_publicadas.json` por `dedup_key`),
publicaciones premium existentes (`utils.manual_post_queue`) y un registro propio de
assets de imagen (`data/media_library.json` + `output/media_library/{masters,thumbs}/`)
para contenido subido manualmente o reutilizado. Los assets se deduplican por hash
SHA-256 del contenido (nunca por nombre de archivo).

**Motivo**: evitar una segunda fuente de verdad para noticias/publicaciones que ya
existen en otros JSON; el único estado nuevo es el de imágenes optimizadas, que no
tenía dónde vivir.

**Alternativas rechazadas**: copiar cada noticia a `media_library.json` al momento de
rutear (duplicaría datos y crearía desincronización); usar una base de datos para la
búsqueda (sin evidencia de que JSON + filtrado en memoria sea insuficiente a este
volumen).

**Consecuencias**: la ventana visual de diez días se aplica sobre `created_at_ts` de
cada fila agregada (fecha editorial o `queued_at`/`routed_at_ts` según el origen), no
sobre un timestamp único. El cleanup de assets (`cleanup_expired_assets`) nunca borra
la entrada de metadata completa — sólo los archivos físicos (`files_purged=true`) — y
se niega a correr si el llamador indica una publicación activa (`active_publication=True`,
a cablear desde el orquestador de la Fase 3). Un asset referenciado por un borrador
sobrevive más allá de los diez días.

**Revisar nuevamente cuando**: el volumen de `noticias_meta.json` o `media_library.json`
haga que la agregación en memoria sea lenta en cada búsqueda.

### 2026-07-30 — Estudio de publicaciones premium: social-only y de flujo propio (Fase 3)

**Decisión**: las publicaciones premium (`utils/premium_contract.py`,
`utils/premium_post_queue.py`, `utils/premium_publisher.py`) nunca crean artículo web,
nunca llaman al publisher del CMS y nunca dependen de una publicación web exitosa.
Instagram siempre publica como carrusel (2-10 slides, contenedores hijos con
`is_carousel_item=true` + contenedor padre `media_type=CAROUSEL`, función nueva
`post_premium_carousel_to_instagram` en `meta/ig_client.py` — no se reutiliza el
camino de imagen individual existente). Facebook usa un camino directo nuevo
(`post_premium_direct_media_to_facebook` en `meta/fb_client.py`): una foto vía
`/{page}/photos` o varias fotos subidas como `published=false` seguidas de un único
post en `/{page}/feed` con `attached_media`, sin `link` en ningún caso. Ese camino se
activa únicamente si el paquete declara explícitamente
`{"publish_mode": "direct_media", "workflow": "manual_premium"}` — nunca se infiere
por ausencia de URL.

**Motivo**: mantener Reels, publicaciones premium y el lote automático como flujos
internos separados, sin tocar el contrato ni el comportamiento de las publicaciones
automáticas existentes (que sí requieren `web_url` y sí agregan link).

**Alternativas rechazadas**: reutilizar `post_to_instagram_detailed`/
`post_to_facebook_detailed` agregando parámetros condicionales (aumentaba el riesgo de
que un bug en premium afectara el flujo automático real); inferir `direct_media` por
ausencia de `web_url` (contradice la instrucción explícita del producto — un bug de
scraping que dejara `web_url` vacío habría activado sin querer el camino sin link).

**Consecuencias**: dedup y estado de publicación quedan en registros propios
(`data/premium_ig_posted.json`, `data/premium_fb_posted.json`, `data/premium_packages.json`),
pero el **backoff de rate limit se comparte** con el flujo automático
(`ig_rate_limit.json`, y el `page_backoff` dentro de `fb_posted.json`) porque es la
misma cuenta/página real de Meta — nunca se inventa un backoff independiente que
permita saltarse un bloqueo real del proveedor. Un canal exitoso y otro fallido deja
el paquete `degraded`, conserva el ID del canal exitoso y sólo permite reintentar el
canal fallido (`retry_channel`); un resultado ambiguo (`network_error` con outcome
desconocido) queda marcado `requires_reconciliation` y no se reintenta sin
confirmación explícita (`force=True`). Los slides tipo `video` están en el esquema
para el futuro pero `publish_package` los bloquea en esta versión (sólo carruseles de
imágenes). El renderer (`utils/premium_renderer.py`) es Pillow interino; la Fase 4 lo
reemplaza con Remotion sin cambiar su firma pública, así que preview y publicación
siguen usando exactamente la misma función.

Desde el incidente reproducido el 2026-07-31, Instagram no considera suficiente que
`POST /media` devuelva un ID: el flujo Premium consulta `status_code,status` y exige
`FINISHED` para cada hijo antes de crear el padre, y para el padre antes de llamar a
`media_publish`. Los límites de espera son exclusivos de este workflow
(`PREMIUM_IG_CONTAINER_PROCESSING_TIMEOUT_SECONDS` y
`PREMIUM_IG_CONTAINER_PROCESSING_POLL_SECONDS`). Un timeout ocurre antes de publicar,
queda como `not_published` reintentable y nunca habilita un reintento de Facebook.
Además, el resultado por canal persiste sólo diagnóstico seguro de Meta (HTTP,
código/subcódigo, tipo y etapa), no el cuerpo o mensaje externo arbitrario.

**Revisar nuevamente cuando**: se implemente el tipo de slide `video` end-to-end, o el
volumen de publicaciones premium justifique separar también el backoff del automático.

### 2026-07-30 — Remotion como sistema visual compartido, Pillow como fallback (Fase 4)

**Decisión**: agregar tres composiciones still de Remotion (`PremiumSlide`,
`AutomaticInstagramCard`, `FacebookOgCard`) y centralizar la paleta de marca en
`remotion/src/constants.ts` (`ROJO`, `BORDO`, `AZUL`, `NEGRO`, `WHITE` — **sin
dorado**; se reemplazó `GOLD` por `AZUL` en el handle `@lavozriojana` de `Main.tsx`,
el único uso real de dorado como color de marca encontrado). `utils/premium_renderer
.py::render_package_with_engine` es el único punto de entrada real para
preview/publicación: respeta `STATIC_RENDER_ENGINE` (`auto` intenta Remotion y cae a
Pillow; `remotion` exige Remotion y reporta fallo si no está disponible; `pillow`
fuerza el motor anterior sin cambios). `layout/image_generator.py` y
`utils/premium_renderer.py`'s funciones Pillow originales (`render_slide`,
`render_package`, `render_package_bytes`) **no se eliminan** — siguen siendo el
fallback garantizado y lo que usan los tests puramente unitarios.

Palabras clave destacadas: `remotion/src/shared/HighlightedTitle.tsx` implementa el
contrato `{title, highlight_terms}` (coincidencia de palabra completa,
case-insensitive, preserva tildes/mayúsculas) y lo comparten `Main` (Reels,
`highlightTerms` opcional con default `[]` — compatible con props anteriores),
`PremiumSlide`, `AutomaticInstagramCard` y `FacebookOgCard`. No se agregó una
segunda llamada de OpenAI: para contenido automático, `highlight_terms` se
extendería en la misma llamada de reescritura existente en una iteración futura (no
implementado en esta entrega — ver `docs/BACKLOG.md`); para contenido premium, el
operador los edita directamente en el Estudio Premium (Fase 3).

**Motivo**: reutilizar una sola paleta e identidad visual entre Reels, piezas
automáticas y premium, con Pillow como red de seguridad mientras el rendimiento de
Remotion (medido, ver `docs/METRICS.md`) no sea aceptable para el flujo automático de
alto volumen.

**Alternativas rechazadas**: eliminar `layout/image_generator.py` (instrucción
explícita de conservarlo); usar Remotion también para el flujo automático de alto
volumen sin medir antes su costo real (el benchmark mostró ~19s/paquete contra
~0.03s de Pillow — ver Known Issue #69); calcular `highlight_terms` con una llamada
de IA separada (prohibido explícitamente por costo).

**Consecuencias**: cada render Remotion actual re-bundlea desde cero (Known Issue
#69); el path Remotion no detecta overflow de título todavía (Known Issue #70). Un
fallback de `auto` a Pillow queda siempre registrado en `logs/premium_renderer.log` y
en el resultado estructurado (`engine_used`/`render_engine`), nunca en silencio.

**Revisar nuevamente cuando**: se agregue un servidor de render persistente de
Remotion, o se decida extender `highlight_terms` al flujo automático de reescritura.

### 2026-07-30 — Corrección: política de renderers separada por workflow

**Decisión**: la entrada anterior ("Remotion como sistema visual compartido...")
describía un único `STATIC_RENDER_ENGINE=auto` como default seguro para todo. Es
incorrecto presentarlo así: el benchmark midió Remotion ~560x más lento que Pillow
por render (19,1s vs 0,034s promedio), y un host con Node/Remotion instalado con
`STATIC_RENDER_ENGINE=auto` sin más contexto haría que **cualquier** workflow que
llegara a consultarlo intentara Remotion primero — un riesgo real si ese modo se
reutiliza para el flujo automático de alto volumen sin quererlo explícitamente. Se
reemplaza por tres variables independientes, cada una con su propio default y las
tres soportando `auto|remotion|pillow`:

```text
AUTOMATIC_STATIC_RENDER_ENGINE=pillow   (default; automático de Instagram)
PREMIUM_STATIC_RENDER_ENGINE=remotion   (default; Estudio Premium manual)
OG_STATIC_RENDER_ENGINE=pillow          (default; OG de Facebook/web)
```

`utils/remotion_renderer.py::resolve_engine(workflow)` reemplaza a la firma anterior
sin argumentos. Precedencia: 1) variable específica del workflow si está definida
explícitamente; 2) `STATIC_RENDER_ENGINE` (legacy) sólo si está definida
explícitamente; 3) default seguro del workflow. `.env.example` deja las cuatro
variables **comentadas**, precisamente para que copiar el archivo
(`Copy-Item .env.example .env`, el paso de instalación estándar) nunca active el
legacy override por accidente.

**Motivo**: el flujo premium es manual y de bajo volumen (2-10 slides, unas pocas
veces al día) — ahí Remotion por defecto es aceptable y deseable por calidad visual.
El flujo automático de Instagram es de alto volumen (hasta 8 publicaciones/ciclo) y
no está wireado a Remotion en esta entrega (`meta/ig_client.py::_prepare_image` sigue
usando Pillow directo, sin consultar `resolve_engine` todavía) — pero la variable de
configuración ya existe con el default correcto para cuando esa integración se haga.
Lo mismo aplica al OG de Facebook/web.

**Alternativas rechazadas**: mantener una sola variable global (el problema original:
no permite que premium use Remotion por defecto sin arriesgar que automático/OG
también lo hagan si alguien la enciende pensando en premium); hacer que `remotion`
sea silenciosamente equivalente a `auto` para reducir sorpresas (contradice
"remotion: usar Remotion y reportar fallo si no está disponible", que el operador de
premium sí quiere: prefiere un fallo visible a una degradación de calidad silenciosa).

**Consecuencias**: `render_package_with_engine(package, workflow="premium")` (default)
es la única función con wiring real a Remotion en esta entrega. `resolve_engine`
soporta `"automatic"` y `"og"` como workflows válidos y totalmente probados
(incluida la precedencia y el fallback), pero **no existe todavía** el llamador real
en `meta/ig_client.py`/`layout/image_generator.py` que los use — es deliberado, para
no introducir riesgo en el flujo automático de publicación real sin una decisión
aparte. Cada resolución de motor queda en el log rotativo de
`remotion_renderer.log` con `workflow`, `engine_requested`, `engine_used` y
`fallback_reason`.

**Revisar nuevamente cuando**: se decida wireear Remotion al flujo automático o al
OG de verdad (requiere su propia decisión y benchmark, dado el costo medido).

### 2026-07-30 — Generación asistida del paquete premium sin investigación externa

**Decisión**: el Estudio Premium puede transformar con OpenAI el texto completo que
pega el operador en el mismo JSON que acepta el importador manual. La llamada vive en
`openIA/premium_package_generator.py`, exige no inventar datos, personas, armas,
cifras ni hechos ajenos al original, y no hace búsquedas ni recibe URLs como fuente de
investigación. El endpoint `/api/premium/generate` pasa siempre la respuesta por
`utils.premium_importer.import_chatgpt_package` antes de guardar el borrador. Si
OpenAI o el JSON fallan, la acción manual muestra un error y no fabrica una plantilla
degradada ni un fallback silencioso.

**Motivo**: el operador ya aporta la noticia actualizada y necesita reducir el trabajo
mecánico de dividirla en título, caption y slides. Estructurar esa entrada no viola la
restricción vigente contra investigar noticias con IA: la fuente factual es el texto
pegado por el operador y el modelo sólo organiza ese material.

**Alternativas rechazadas**: generar una plantilla mecánica sin IA (el operador eligió
explícitamente OpenAI); permitir que el modelo complete contexto desde conocimiento
propio o búsquedas (podría inventar o mezclar hechos); construir el paquete directo
en el endpoint (duplicaría el contrato del importador); devolver un fallback
silencioso ante un error del proveedor (ocultaría al operador que la estructura no
fue generada por el modelo solicitado).

**Consecuencias**: el import JSON manual se conserva como camino secundario. La
generación usa las credenciales, timeout y reintentos OpenAI ya configurados, pero no
publica nada: crea un borrador que todavía debe revisarse, recibir imágenes, guardarse
y pasar por preview/publicación. Los links de imagen son un flujo aparte, con
validación SSRF-safe, límite de 20 MB e ingesta por contenido; las subidas propias
también terminan en la misma biblioteca deduplicada.

**Revisar nuevamente cuando**: se quiera incorporar investigación, fuentes externas o
verificación factual automática; cualquiera de esos cambios requiere una decisión
editorial y de seguridad nueva.

### 2026-07-31 — Contrato editorial verificable para la generación Premium

**Decisión**: hacer verificables las pautas de redacción del JSON generado por IA,
sin endurecer el contrato general de los borradores manuales. El prompt y el gate de
`openIA/premium_package_generator.py` exigen títulos de 60 a 80 caracteres,
informativos, naturales y prudentes en hechos policiales o judiciales; 3 o 4 slides
sustantivos que permiten entender qué pasó, dónde, por qué importa y qué sigue; y
captions con apertura periodística local, emojis pertinentes, fuente sólo si consta
en la entrada y de 3 a 6 hashtags relevantes, siempre con `#LaRioja`. La generación
automática no usa slides de cierre porque cada lugar del carrusel debe aportar hechos.

**Motivo**: una pauta escrita solamente en el prompt no garantiza consistencia. El
operador necesita que el resultado tenga cuerpo y funcione en redes, pero también que
las 3 o 4 placas sean autosuficientes y mantengan atribuciones, incertidumbre judicial
y vínculo riojano sin caer en clickbait ni morbo.

**Consecuencias**: cada respuesta se valida antes de aceptarse. Ante un título corto,
slides demasiado delgados, caption sin emojis/hashtags u otra infracción medible, el
siguiente intento conserva el texto original, recibe el JSON erróneo como respuesta
anterior del asistente y los errores como feedback separado. La corrección debe usar
exclusivamente el texto original. Si se agotan los intentos y existe al menos un JSON
parseable, el endpoint importa el último y muestra los incumplimientos como avisos para
revisión manual; no fabrica ni modifica esa respuesta. Si nunca hubo JSON parseable,
el fallo sigue siendo visible y bloqueante. Los borradores importados o editados
manualmente conservan el contrato compatible existente.

**Revisar nuevamente cuando**: cambie la estrategia editorial de redes, se quiera
validar automáticamente nombres propios o se incorporen fuentes verificadas externas.

### 2026-07-31 — Tipos únicos y escala móvil del carrusel Premium

**Decisión**: cada carrusel Premium puede usar una sola vez cada tipo de slide. La
restricción vive en el selector de la UI, los helpers de edición, la validación del
contrato y el gate de generación por IA. `duplicate_slide` queda rechazado porque su
resultado violaría necesariamente la regla. Los imports con repeticiones se conservan
como borrador inválido para permitir recuperar y reasignar el contenido, pero
`publish_package` no los publica.

Se incorpora el tipo aditivo `impact`, textual y sin imagen, para separar antecedentes
(`context`) de impacto local, aplicación práctica o próximos pasos. En la generación
automática únicamente, un segundo `context` se normaliza a `impact` preservando todo
su contenido y vaciando sólo `asset_hint`; otras repeticiones siguen siendo errores.
Los imports manuales no se corrigen de forma implícita. La extensión es compatible con
paquetes existentes y no requiere migración del `schema_version` 1.

La legibilidad móvil se mejora con una escala exclusiva de `PremiumSlide`: titulares
aproximadamente 6% mayores y cuerpos/módulos entre 10% y 14% mayores, incluyendo
puntos clave, citas, cifras, chips y firma. La cabecera y el footer Premium reservan
además más alto real y escalan 18% el logo, la sección, la señal de deslizamiento y
la numeración; la tarjeta modular de contexto usa 82% del ancho útil. `StillLayout`
y `HeadlineBlock` aceptan escalas opcionales con default 1;
`AutomaticInstagramCard` no las activa y conserva su salida actual.

**Motivo**: dos placas `context` (o de cualquier otro tipo) producen un carrusel
repetitivo y dificultan asignar una función narrativa clara a cada pantalla. A la vez,
los pisos tipográficos anteriores perdían presencia al reducir la pieza 1080x1350 al
ancho habitual de un teléfono.

**Consecuencias**: un borrador viejo o un import manual con tipos duplicados exige
corrección antes de publicar. La salida automática ya no queda en estado fallido por
dos `context`: conserva uno como contexto y presenta el otro como impacto local. No
hay migración ni pérdida automática de contenido. La ampliación visual no altera el
renderer automático, las colas, el CMS ni los contratos de Meta.

**Revisar nuevamente cuando**: se agregue un tipo nuevo, vuelva una acción de
duplicación con conversión explícita a otro tipo o cambie el formato del lienzo.

### 2026-07-31 — Editorial Cinemática Riojana: sistema visual compartido + servidor de render persistente

**Decisión**: rediseñar el sistema visual de las dos piezas estáticas (carrusel premium y
card automática de Instagram) bajo una dirección de arte única, "Editorial Cinemática
Riojana", con tokens compartidos (`remotion/src/shared/designSystem.ts`): tres modos de
composición (`cronica`/`editorial`/`datos`, derivados de `template` en premium y de
`seccion` en automático), tipografía Archivo + Source Serif 4 (variables, SIL OFL,
cargadas localmente sin red — `remotion/src/shared/fonts.ts`), gradientes por capas
(scrim + wash de marca + luz radial + viñeta), textura de grano vía filtro SVG
(`Grain.tsx`), y auto-fit de texto medido con Canvas 2D real (`fitText.ts`) que cierra
`docs/KNOWN_ISSUES.md` #70 (el path Remotion no detectaba overflow de título).

Para conectar Remotion de verdad al flujo automático (antes sólo Pillow, ver la entrada
2026-07-30 "Corrección: política de renderers separada por workflow") sin pagar el costo
medido de ~19s/paquete (Known Issue #69), se agregó un servidor de render persistente
(`remotion/render_server.mjs`): bundlea el proyecto **una sola vez** por proceso con
`@remotion/bundler` y abre un browser Chromium reusado entre renders vía
`@remotion/renderer`, expuesto por HTTP en `127.0.0.1` (sólo loopback, sin auth — mismo
criterio que la UI manual del proyecto). `utils/remotion_renderer.py::render_still()`
mantiene firma y contrato de retorno idénticos: intenta el servidor primero
(`ensure_render_server()`, lo levanta bajo demanda si no está corriendo) y cae al
`subprocess` de `npx remotion still` si el servidor no puede levantar por cualquier
motivo — ningún caller (tests incluidos) tuvo que cambiar.

Benchmark real (`scripts/benchmark_static_render.py`, mismos 10 fixtures que el
benchmark original, medido 2026-07-31): **19.119s → 2.881s promedio por paquete**
(≈6.6x más rápido; ≈1.0-1.25s por slide individual, primer render de la corrida incluido
con el costo de bundle+browser en frío). Ver `docs/METRICS.md` para la tabla completa.

Con esa mejora de performance, `layout/image_generator.py` gana una función aditiva
nueva, `generate_instagram_with_engine(article, preloaded_img=None)`, que resuelve
`resolve_engine("automatic")` e intenta Remotion antes de caer a `generate_post`
(Pillow, sin tocar esa función) — mismo patrón que
`utils.premium_renderer.render_package_with_engine`. Se actualizaron los call sites
reales (`meta/ig_client.py::_prepare_image`, `pipeline/custom_post.py::render_preview_image`,
`preview_pipeline.py`) para usarla. El default de `AUTOMATIC_STATIC_RENDER_ENGINE` pasa
de `pillow` a **`auto`** (intenta Remotion, cae a Pillow sin bloquear una publicación
real si el servidor tiene un problema puntual) — deliberadamente no `remotion` estricto,
que haría fallar la publicación completa ante cualquier hiccup de Node en el host 24/7.
`OG_STATIC_RENDER_ENGINE` (Facebook/web) no se tocó — fuera de alcance de este rediseño,
igual que `FacebookOgCard.tsx` (se aisló en `remotion/src/shared/LegacyStillLayout.tsx`
para que no dependiera del contrato nuevo de `StillLayout.tsx`, pensado sólo para
`PremiumSlide`/`AutomaticInstagramCard`).

Cards automáticas sin foto ya no caen a un fondo negro liso: usan un fondo de marca con
textura y gradiente (fallback profesional). El recorte también varía según orientación
de la imagen (`assetOrientation`, prop opcional en ambos schemas — Python ya tenía el
width/height barato disponible vía `media_library.py`/PIL, no hace falta reabrir el
archivo). El fallback Pillow de emergencia (`layout/image_generator.py::_font`) también
prioriza el `.ttf` de Archivo (con `set_variation_by_axes` para el peso, si el build de
FreeType lo soporta) antes de Arial — cambio mínimo, no se rediseñó el resto del layout
Pillow por instrucción explícita del pedido original.

**Motivo**: el operador pidió explícitamente subir la calidad de edición, componentes y
distribución de ambas piezas usando Remotion — no sólo el carrusel premium, también las
cards automáticas scrapeadas, que hasta esta entrega no tenían wiring real
(`AutomaticInstagramCard.tsx` existía sólo para tests). Eso exigía resolver primero el
cuello de botella de re-bundling, documentado como riesgo residual en el propio Known
Issue #69 ("si se decide usar Remotion para el flujo automático de alto volumen, hace
falta un servidor de render persistente").

**Alternativas rechazadas**: fijar `AUTOMATIC_STATIC_RENDER_ENGINE=remotion` estricto en
vez de `auto` (se rechaza: un fallo puntual de Node bloquearía publicaciones reales de
Instagram sin necesidad, cuando Pillow sigue siendo un fallback perfectamente
funcional); rediseñar también `layout/image_generator.py` (Pillow) a fondo para que
compita visualmente con Remotion (se rechaza: el brief pide explícitamente mantenerlo
como fallback de emergencia simple, no una segunda implementación completa del sistema
de diseño); tocar `FacebookOgCard.tsx`/workflow `og` en esta entrega (fuera del alcance
explícito pedido); usar `@remotion/fonts` para cargar las tipografías locales (se
rechaza: la documentación oficial no confirma soporte de rango de peso variable
`font-weight: 100 900` sobre un único archivo de fuente variable, que es justamente lo
que permite pedir 400/700/900 desde el mismo `.ttf` de Archivo — se usa la API
`FontFace` nativa del navegador en su lugar, con `delayRender`/`continueRender`
integrado a un hook de React (`useFontsReady`) para forzar un re-render real después de
que la fuente cargue, no sólo bloquear la captura — un bug real detectado en pruebas
manuales mostró que medir con Canvas 2D *antes* de que la fuente terminara de cargar
producía wraps de texto incorrectos con la métrica de la fuente de fallback).

**Consecuencias**: `remotion/render_server.mjs` es un proceso Node adicional que puede
quedar corriendo en el host (se apaga solo por inactividad, default 20 minutos —
`RENDER_SERVER_IDLE_MS`) — no es un servicio nuevo que haya que registrar en el
supervisor ni en las tareas programadas, se levanta bajo demanda la primera vez que se
necesita. `.render-cache/` (bundle) y `.render-server.json` (metadata del proceso) son
artefactos locales, gitignorados, nunca se commitean. En Windows, `SIGTERM`/`SIGINT` no
garantizan que el proceso corra su handler de apagado prolijo (limitación conocida del
sistema operativo, no de esta implementación) — el archivo de metadata puede quedar
obsoleto tras un `taskkill` externo, por eso `ensure_render_server()` siempre valida
con un healthcheck HTTP real antes de confiar en él, nunca sólo en el archivo. El
resaltado de términos en las composiciones nuevas (`FittedTitle.tsx`) resalta la
**palabra completa** (con puntuación pegada, p.ej. "end-to-end:") si el término aparece
en cualquier parte de ella, no sólo la subcadena exacta — necesario para que el mismo
tokenizado por espacios sirva tanto para el wrap como para el resaltado sin desincronizarse
(bug real encontrado y corregido durante esta entrega: un término que hacía match en
medio de una palabra con puntuación pegada generaba un token de más y desplazaba el
resto de las palabras a la línea equivocada). Un título con una palabra sin espacios más
ancha que el lienzo (identificador técnico, URL) se corta a nivel de carácter
(`breakLongWord` en `fitText.ts`) para garantizar que nunca se desborde — en ese caso
puntual se pierde el color de resaltado como degradación segura, no la legibilidad.

**Revisar nuevamente cuando**: se acumule evidencia real de producción sobre el
comportamiento de `auto` para el flujo automático (tasa de fallback a Pillow, tiempos
reales bajo carga de 8/ciclo) que justifique subir a `remotion` estricto o bajar de
nuevo a `pillow`; se decida extender el sistema visual nuevo a `FacebookOgCard.tsx` o a
los Reels (`Main.tsx`/`Outro.tsx`); o se agregue algún mecanismo de invalidación
automática del bundle cacheado si el código de `remotion/src/` cambia mientras el
servidor sigue corriendo (hoy requiere reiniciar el proceso manualmente, documentado en
`remotion/README.md`).

### 2026-07-31 — Las piezas de una sola imagen adoptan la escala premium

**Decisión**: se revierte la exclusividad decidida en "Tipos únicos y escala móvil del
carrusel Premium" (más arriba, mismo día). `AutomaticInstagramCard.tsx` — que renderiza
tanto las publicaciones automáticas del scraper (`meta/ig_client.py`,
`preview_pipeline.py`) como las publicaciones personalizadas manuales
(`pipeline/custom_post.py`, mismo componente, ver comentario "reusando el mismo
pipeline del autopublicador" en ese archivo) — ahora importa y usa exactamente las
mismas constantes que `PremiumSlide.tsx`: `PREMIUM_MASTHEAD_H` (108), `PREMIUM_FOOTER_H`
(96), `PREMIUM_CHROME_SCALE` (1.18) y `PREMIUM_HEADLINE_SCALE` (1.06, vía un wrapper
`AutoHeadlineBlock` local). Estas constantes pasan a exportarse desde `PremiumSlide.tsx`
en vez de vivir sólo ahí. La pieza sigue sin `showSwipeCue`/`total`: es una sola imagen,
no un carrusel, así que nunca hubo ni hay señal de deslizamiento ni numeración.

**Motivo**: pedido explícito — las publicaciones (manuales) y autopublicaciones de una
sola imagen deben verse con el mismo peso editorial que una placa del carrusel premium,
no con el masthead/footer/tipografía más chicos heredados de la v1.

**Consecuencias**: `CONTENT_H`, `PHOTO_H`→`panelTop` y todo el resto de la geometría de
`AutomaticInstagramCard.tsx` se recalculan automáticamente contra el masthead/footer más
altos (mismo patrón que ya usa `CoverSlide` en `PremiumSlide.tsx`). No cambia
`FacebookOgCard.tsx` (sigue en `LegacyStillLayout`, workflow `og`, fuera de alcance) ni
ningún contrato de datos/props públicos de `AutomaticInstagramCardSchema`. El test
`tests/test_remotion_visual.py::PremiumSlideSchemaTests` se actualizó para verificar la
paridad en vez de la exclusividad anterior.

**Revisar nuevamente cuando**: se quiera volver a diferenciar visualmente la pieza
automática/manual de la premium, o se decida extender esta misma escala a
`FacebookOgCard.tsx`.

### 2026-07-31 — FacebookOgCard adopta el sistema visual nuevo y se wirea a Remotion

**Decisión**: se revierte también el "fuera de alcance" repetido de `FacebookOgCard.tsx`
(tarjeta Open Graph que Facebook/WhatsApp/etc. muestran al compartir el link del
artículo web, generada por
`pipeline/node_webapp/media.py::generate_og_image`). `FacebookOgCard.tsx` deja de usar
`shared/LegacyStillLayout.tsx` (Arial, `AZUL`/`WHITE` fijos, `HighlightedTitle` con wrap
del navegador) y pasa al mismo sistema de `AutomaticInstagramCard.tsx`/`PremiumSlide.tsx`:
`StillLayout` con `EditorialMasthead`, `HeroMedia` (full_bleed) y `HeadlineBlock`
(auto-fit real), modo por sección (`modeFromSection`). El lienzo (1200x630) es mucho más
bajo que el de las otras dos piezas (1080x1350), así que usa constantes propias
`OG_MASTHEAD_H`/`OG_FOOTER_H`/`OG_CHROME_SCALE` (76/64/0.82) en vez de las `PREMIUM_*` —
reusar esas literalmente habría dejado casi sin aire la foto y el panel. El titular se
acota a 2 líneas (con imagen) o 3 (sin imagen, panel más alto disponible), sin activar
`fontScale`. Sigue sin `showSwipeCue`/`total`.

Además, `resolve_engine("og")` pasa de default `"pillow"` a `"auto"` (mismo criterio que
`"automatic"` en la entrada anterior de este mismo día): se agregan
`layout/image_generator.py::_generate_facebook_remotion`/`generate_facebook_with_engine`
(mismo patrón que sus pares de Instagram) y `generate_og_image` los usa en vez de llamar
`generate_post` directo. `preview_pipeline.py` también se actualizó para generar el FB de
preview con el motor real, igual que ya hacía con el IG.

**Motivo**: pedido explícito de aplicar el mismo rediseño a la pieza de Facebook/OG.
Dejar sólo la composición Remotion redibujada sin wirearla habría sido un cambio
invisible: la imagen OG real seguía saliendo de `generate_post` (Pillow, diseño viejo).

**Consecuencias**: la tarjeta OG de cada artículo publicado en la web pasa a Remotion
cuando está disponible, con la misma red de seguridad que "automatic" — si el servidor
de render tiene un problema puntual, cae a Pillow en silencio (logueado) y la
publicación web nunca se bloquea por esto. No cambia el contrato de
`FacebookOgCardSchema` ni el de `generate_og_image`/`upload_og_image`. Facebook/Instagram
en sí no reciben esta imagen directo (`post_to_facebook_detailed` comparte un link y usa
el OG de la página web, ver comentario en `pipeline/custom_post.py`), así que el cambio
sólo se ve al visitar o compartir la URL pública del artículo, no en un botón de vista
previa dentro de la UI de `video_reel_manager.py`.

**Revisar nuevamente cuando**: se acumule evidencia real de volumen/latencia del
workflow `og` bajo Remotion (hoy es 1 render por artículo publicado, no un flujo de alto
volumen); o se quiera compartir constantes de masthead/footer entre los tres lienzos en
vez de mantener `OG_*` separadas de `PREMIUM_*`.

### 2026-07-31 — Ajuste fino de AutomaticInstagramCard: ancho/posición del título, chip de lugar, bajada y footer social

**Decisión**: feedback puntual sobre la card de una sola imagen ya rediseñada
(`AutomaticInstagramCard.tsx`), verificado con renders reales y en vivo contra la UI de
`http://127.0.0.1:8765/`:

1. **Ancho/alineación del título**: el modo Editorial (`mode.grid === "column"`, la
   mayoría de las secciones) reducía el título a 80% del ancho y lo alineaba a la
   derecha — sin motivo real, ya que `CoverSlide` en `PremiumSlide.tsx` (la referencia
   de este rediseño) siempre usa el ancho completo y alineación a la izquierda, en
   cualquier modo. `FullBleedBody`/`NoImageBody` ahora hacen lo mismo.
2. **Posición del título**: `maxHeight` restaba un valor fijo (`panelH - 60`) menor que
   el padding real del panel (`pad`, 64 o 80 según el modo). Con títulos largos, el
   bloque de texto podía desbordar el margen superior del panel y quedar pegado contra
   el borde de la foto ("el título está muy arriba"). Ahora resta el padding real de
   ambos lados (`panelH - pad * 2`), y el modo Editorial además centra verticalmente
   (mismo criterio que `CoverSlide`) en vez de anclar arriba.
3. **Localidad y bajada completadas por IA**: nueva función
   `openIA/caption_generator.py::generate_locality_and_deck` (esquema/prompt propio,
   no toca `generate_caption`) — `locality` (chip de lugar, p.ej. "Chilecito") vacío si
   el texto no nombra una localidad riojana concreta, y `deck` (bajada corta ANTES del
   título, nunca repite el título) igual de vacío si no hay contexto claro. Fallback
   silencioso si OpenAI no está disponible o falla: ambos quedan vacíos, la imagen se
   genera igual sin chip ni bajada — nunca bloquea una publicación. Se llama desde
   `openIA/rewrite_news.py::rewrite_noticia` (automático, junto a `generate_caption`) y
   desde `pipeline/custom_post.py::build_custom_noticia` (manual, nuevo). Ambos campos
   viajan por `AutomaticInstagramCardSchema` (`locality`/`deck`, default `""`) y se
   renderizan con `ContextChip`/`HeadlineBlock.deck` — mismos componentes que ya usa
   `CoverSlide`.
4. **Footer con firma social**: `StillLayout` gana un prop opcional
   `showSocialFooter` que, cuando está activo, reemplaza el crédito de fuente por
   íconos FB/IG + `lavozriojana.com` (`shared/editorial/SocialFooter.tsx`, reusa
   `SocialMark` — extraído de `BrandSignature.tsx` para no duplicar el ícono
   enmascarado). `AutomaticInstagramCard`/`FacebookOgCard` lo activan;
   `PremiumSlide` nunca lo activa (su footer sigue siendo crédito + deslizamiento +
   numeración).

**Motivo**: feedback directo sobre el resultado ya en producción — el ancho/posición
del título eran regresiones respecto de la referencia real de Premium (no un cambio de
diseño nuevo), y localidad/bajada/footer social son piezas que sí tiene el sistema
Premium (chip de `CoverSlide`, marca de `BrandSignature`) y que la card automática
todavía no había adoptado.

**Consecuencias**: `pipeline/custom_post.py::build_custom_noticia` ahora hace una
llamada a OpenAI adicional (además de la que ya hacía `openIA/rewrite_news.py` para el
flujo automático); dado que "Vista previa" y "Publicar" llaman a
`build_custom_noticia` por separado, un mismo posteo manual puede disparar la llamada
dos veces — aceptado por simplicidad (mismo orden de magnitud que ya acepta el Estudio
Premium al generar contenido con IA de forma interactiva). `FacebookOgCard` no recibe
`locality`/`deck` (fuera de este pedido); sólo gana el footer social. No cambia
ningún contrato público existente: `locality`/`deck` tienen default `""` y son
compatibles hacia atrás con cualquier caller que no los envíe.

**Revisar nuevamente cuando**: el volumen de publicaciones manuales justifique cachear
`generate_locality_and_deck` entre preview y publish en vez de llamarlo dos veces; o se
decida extender `locality`/`deck` a `FacebookOgCard.tsx`.

### 2026-08-01 — Corrige título superpuesto al footer y sube el chrome de FacebookOgCard

**Decisión**: feedback directo, verificado con renders reales:

1. **Título superpuesto al footer**: `FacebookOgCard.tsx` reusaba el padding de marca
   (`mode.pad`, 64/80px, pensado para el lienzo 1080x1350 de Premium/Automatic) y un
   `maxHeight` fijo (`panelH - 36`) muy por encima del alto real disponible en su
   panel — mucho más bajo al ser un lienzo 1200x630. El título podía necesitar hasta
   ~140px cuando el panel con padding real sólo tenía ~15-45px, desbordando la foto
   arriba y el footer abajo. Corrección: escala tipográfica propia
   (`OG_HEADLINE_SCALE = 0.62` sobre `TYPE.titleBody`, en vez de heredar la de
   Premium/Automatic, que no entra en un panel tan bajo), padding comprimido al 75%
   de `mode.pad`, `maxHeight` recalculado contra ese padding real, y `overflow:
   hidden` como red de seguridad final. También afectaba a `AutomaticInstagramCard`
   en un caso más acotado: cuando había chip de localidad, su alto + el `gap` no se
   restaban del presupuesto del título (`CHIP_H` + `chipReserve`, ahora sí), y el modo
   Editorial centraba el título en un contenedor sin padding vertical real (ahora
   tiene, y su `maxHeight` lo descuenta). `maxLines` de `FullBleedBody` baja de 4 a 3
   como margen adicional.
2. **Chrome de FacebookOgCard "que se vea como las de Estudio Premium"**: subir
   `OG_CHROME_SCALE` de 0.82 a 1.05 y `OG_MASTHEAD_H`/`OG_FOOTER_H` de 76/64 a 92/78 —
   el logo, la sección y el footer social se ven notoriamente más grandes y en línea
   con el resto del sistema, sin llegar a los valores de Premium (108/96/1.18), que en
   un lienzo de 630px de alto dejarían casi sin panel disponible.
3. **Componentes del footer social un poco más grandes**: `SocialFooter.tsx` sube sus
   tamaños base (íconos 24→28px, texto 22→25px, gap 12→14px) — afecta tanto a
   `AutomaticInstagramCard` como a `FacebookOgCard` (ambos usan el mismo componente).

**Motivo**: el desborde era un bug real de geometría (no una preferencia de diseño) —
el panel de OG simplemente no tenía el alto que el cálculo de `maxHeight` asumía. El
chrome más grande es un pedido explícito de que la pieza de Facebook/OG se sienta
igual de sólida que el resto del sistema "Editorial Cinemática Riojana".

**Consecuencias**: títulos muy largos en modo Editorial + chip de localidad pueden
truncarse a 3 líneas con elipsis antes de lo que truncaban antes (a 4) — degradación
aceptada frente a la alternativa (desborde visible). `FacebookOgCard` nunca alcanza el
tamaño de fuente de `TYPE.titleBody` sin escalar (`OG_HEADLINE_SCALE` siempre reduce);
esto es intencional, el lienzo de 630px de alto no lo soporta. No cambia ningún
contrato de props: `FacebookOgCardSchema`/`AutomaticInstagramCardSchema` no ganan
campos nuevos en esta entrada.

**Revisar nuevamente cuando**: se rediseñe el lienzo de OG (p.ej. cuadrado en vez de
1.91:1) de forma que sobre alto real para el panel sin comprimir tanto el padding ni
la tipografía.

### 2026-08-02 — Publicaciones conserva el título y deriva un único destaque verificable

**Decisión**: la pestaña `Publicaciones` acepta títulos de 8 a 120 caracteres tanto
en HTML como en `pipeline/custom_post.py`. Para el origen `manual_custom_post`, el
prop explícito `publicationStyle=manual_publication` hace que `AutomaticInstagramCard`
mida el título con Canvas/fuente real y calcule un panel degradado de 260–554 px según
líneas, localidad y bajada. El margen vertical es proporcional (7,5%, acotado a
36–48 px por lado), admite hasta cinco líneas y puede bajar a 32 px; no se recorta el
contenido en la web ni se reemplaza el final por `...` dentro de ese contrato. La
sección fuerza la misma bandera/recuadro del masthead Premium: rojo
Crónica y el token exclusivo `SECTION_BLUE_DARK=#0B2F4F` para Editorial. El azul más
luminoso de `mode.accent` queda reservado al destaque dentro del título. El default
`automatic` conserva la geometría, cantidad de líneas y masthead previos.

La llamada existente `generate_locality_and_deck`, invocada con
`include_highlight=True` sólo desde Publicaciones, agrega `highlight_phrase`: una sola
frase relevante de 2 a 4 palabras contiguas copiadas literalmente del título. Las
reglas priorizan el núcleo informativo (acción + objeto, sujeto + decisión o resultado)
y la primera mitad; rechazan bordes funcionales, lugar/fecha aislados y cierres
genéricos. Una frase ubicada en el último 35% sólo pasa si contiene una acción o
resultado concreto. El backend valida la secuencia y las reglas; una propuesta ajena
se descarta. Si falta OpenAI o falla, el selector determinístico aplica la misma
política sin inventar datos, armas, personas ni hechos. El valor viaja como
`highlight_terms` y `FittedTitle` lo colorea con el acento de la card.

**Motivo**: el límite anterior de 240 caracteres era incompatible con un panel de
tres líneas y producía elipsis o riesgo de superposición. La card manual tampoco
alimentaba el contrato de highlights que Remotion ya soportaba, y el tratamiento de
sección variaba entre modos pese a la referencia visual del Estudio Premium.

**Alternativas rechazadas**: truncar silenciosamente el título antes de renderizar
(pierde información editorial); dejar 240 caracteres y reducir la fuente sin piso
(degrada legibilidad); hacer otra llamada a OpenAI sólo para el highlight (costo y
latencia innecesarios); aceptar una paráfrasis del modelo (podría introducir palabras
no escritas por el operador).

**Consecuencias**: los borradores manuales viejos con más de 120 caracteres deben
editarse antes de previsualizar o publicar; nunca se truncan automáticamente. Preview
y publicación siguen usando el mismo renderer real. El flujo automático no recibe
`highlight_terms` ni modifica su prompt o su composición por esta decisión. No cambia
el contrato JSON durable ni los publicadores de CMS/Meta.

**Revisar nuevamente cuando**: títulos reales dentro de 120 caracteres obliguen a
bajar de 32 px o cuando el equipo editorial prefiera que el operador elija manualmente
la frase destacada.

### 2026-08-02 — Publicaciones manuales renderiza a 2× y conserva crominancia 4:4:4

**Decisión**: `utils.remotion_renderer.render_still` acepta una escala explícita,
validada entre 0.1 y 4, y la transmite por igual al servidor persistente y a
`npx remotion still`. `layout.image_generator` pide escala 2 sólo cuando el origen es
`manual_custom_post`: la composición conserva su sistema lógico 1080×1350 y produce
un archivo 2160×2700. Ese PNG se convierte a JPEG calidad 95, `subsampling=0` (4:4:4)
y `optimize=True`. El fallback Pillow manual genera directamente con las mismas
dimensiones y opciones JPEG. El workflow automático sigue en escala 1 y JPEG calidad
90.

**Motivo**: la card estaba diseñada para el tamaño de feed, pero la UI permite verla
y ampliarla en un monitor. A 1080 px de ancho, el zoom hacía visible tanto la grilla
de píxeles como el submuestreo de color alrededor de texto azul/rojo. Duplicar la
densidad mejora esos bordes sin tocar medidas, auto-fit, footer ni proporción 4:5.

**Alternativas rechazadas**: escalar el JPEG 1080 después del render (interpola
píxeles pero no agrega detalle); usar PNG como artefacto social (archivo mucho mayor
y cambio de contrato); aplicar 2× al lote automático completo (duplica costo de
render y transferencia en el flujo de mayor volumen sin un pedido operativo).

**Consecuencias**: preview y publicación manual generan archivos más grandes y el
render consume más memoria/tiempo. La imagen original no gana detalle si ya llega en
baja resolución, pero texto, vectores, gradientes y composición sí se rasterizan a
2160×2700 reales. Un servidor persistente anterior que ignore `scale` no se acepta
para un pedido 2×: la ausencia del header de confirmación activa el CLI de respaldo.

**Revisar nuevamente cuando**: el tamaño de los JPEG manuales afecte tiempos de
subida, Meta imponga un límite más estricto o se quiera exponer una opción editorial
de resolución en vez del valor fijo 2×.

### 2026-08-02 — El automático adopta el paquete visual de Publicaciones detrás de un flag

**Decisión**: `AUTOMATIC_MANUAL_VISUAL_STYLE_ENABLED` controla únicamente la paridad
visual del workflow automático y tiene default seguro `false`. Cuando vale `true`, la
card automática de Instagram usa `publicationStyle=manual_publication`: panel
adaptativo sin elipsis dentro del contrato de 120 caracteres, sección en recuadro,
destaque relevante y salida JPEG 2160×2700, calidad 95 y crominancia 4:4:4. El
fallback Pillow conserva la misma resolución y codificación. La tarjeta OG recibe el
mismo estilo de sección y destaque dentro de su proporción propia 1200×630; no se la
deforma para copiar la geometría 4:5 de Instagram.

Las noticias nuevas obtienen `highlight_terms` en la llamada ya existente de
`generate_locality_and_deck`, sin sumar otro request a OpenAI. El prompt y el
validador exigen una frase contigua de 2 a 4 palabras tomada literalmente del título,
sin inventar datos, armas, personas ni hechos. Las entradas antiguas de las colas que
no tienen ese campo usan al renderizar el mismo selector local determinístico. El
campo se incorpora de forma opcional a la metadata; no exige migración ni modifica la
forma de los estados durables.

**Motivo**: el operador pidió que lo generado por autopublicación sea visualmente
igual a lo creado desde `Publicaciones`, incluidos legibilidad al ampliar, recuadro de
sección y palabra o frase relevante con el color de la card.

**Alternativas rechazadas**: cambiar el automático sin interruptor (riesgo operativo
en el workflow de volumen); hacer una segunda llamada de IA sólo para el destaque
(costo y latencia sin beneficio); dejar las entradas ya encoladas sin destaque
(resultado inconsistente); escalar el JPEG después de renderizar (no agrega detalle
real en tipografía ni vectores).

**Consecuencias**: con el flag activo aumentan el tiempo de render, el uso de memoria
y el tamaño de los archivos automáticos. El rollback visual es inmediato poniendo el
flag en `false`, sin tocar colas. Este host lo activa por pedido explícito, pero la
tarea productiva permanece detenida durante el QA y no se ejecuta ningún publicador.
Los flujos Premium y Reels conservan sus colas, contadores y renderers separados.

**Revisar nuevamente cuando**: el costo de 2× afecte el ciclo automático, Meta cambie
sus límites de imagen o se necesite seleccionar el destaque manualmente en lugar de
derivarlo con reglas verificables.

### 2026-08-02 — Reactivar 24/7 desde una línea de base fresca de 20 noticias

**Decisión**: ante la autorización explícita del operador, refrescar primero las
fuentes con los tres publicadores forzados a `off`, crear backup y aplicar
`queue-cutover --keep-latest 20` sólo con `unknown_order=0`. Después, validar el
perfil productivo mediante `scripts/start_24x7_production.ps1 -ValidateOnly`, habilitar
la tarea `LaVozRiojana-24x7` y arrancar en modo `all`. El canary permanece apagado.

**Motivo**: las primeras 20 entradas durables eran del 30/07 y no representaban las
últimas noticias disponibles. La ingesta previa evitó arrancar con ese lote antiguo;
el segundo corte dejó 20 identidades del 01/08, las más recientes expuestas por las
fuentes al momento de la activación.

**Condición conocida**: `preflight_cms` sigue `blocked` por falta de un endpoint GET
autenticado de capacidades. No se convierte en éxito. Se conserva la excepción
operativa del 27/07 —publicación CMS con evidencia de ID/URL, kill switch y rollback—
porque el operador volvió a autorizar explícitamente la activación. Fuentes, OpenAI,
R2, Facebook, Instagram y filesystem sí pasaron sus preflights.

**Consecuencias**: el primer ciclo publicó 17 notas Web, 5 Facebook y 2 Instagram;
tres Web eran duplicados y cinco publicaciones Web quedaron degradadas por el sexto
intento seguro, sin warnings factuales, judiciales ni de HTML. No hubo fallos externos
ni resultados ambiguos. La tarea programada queda habilitada de forma permanente y
el supervisor procesa ciclos horarios con watchdog cada cinco minutos. Los pendientes
sociales se conservan para ciclos siguientes y no se reintentan por fuera de la cola.

**Revisar nuevamente cuando**: el CMS incorpore `WEBAPP_PREFLIGHT_PATH`, el heartbeat
quede stale, aparezca un outcome ambiguo o cambien los límites de Meta.

### 2026-08-02 — EditorialReel extiende el sistema visual al video detrás de un flag manual

**Decisión**: agregar `EditorialReel` como composición Remotion aditiva 1080×1920 y
mantener `Main` sin cambios como rollback. La composición nueva reutiliza el esquema
de props existente (`titulo`, `seccion`, asset, variante, duración y
`highlightTerms`), suma 90 frames de cierre dentro del mismo render y adopta Archivo,
Source Serif 4, modos Crónica/Editorial y los tokens de color de las publicaciones.
El movimiento se construye exclusivamente desde el frame: reveal del medio,
Ken Burns/parallax, entrada del masthead y badge, título escalonado, sweep de luz,
textura, progreso, compactación y outro de marca.

El caller elige la composición únicamente cuando
`REEL_CINEMATIC_VISUAL_STYLE_ENABLED=true`. El default de código y `.env.example` es
`false`; este host lo activa por pedido explícito para la UI manual. Si el título no
trae `highlight_terms`, se usa `select_highlight_phrase`, el mismo selector verificable
de Publicaciones: copia una frase literal y no suma una llamada a OpenAI. Si Remotion
falla, el camino ffmpeg y el outro legacy siguen disponibles.

**Motivo**: Reels había quedado fuera de la dirección de arte "Editorial Cinemática
Riojana": todavía usaba Arial, menos capas de movimiento y un cierre independiente,
mientras las piezas estáticas ya compartían una identidad mucho más sólida. El pedido
explícito fue hacer la generación de videos más pulida, animada y profesional tomando
como base esos estilos.

**Alternativas rechazadas**: reemplazar `Main` en forma irreversible (elimina el
rollback y cambia comportamiento al desplegar); activar el cambio dentro del lote
automático o las colas Premium (son workflows separados); usar animaciones CSS
temporales (no son deterministas en render); sumar una llamada de IA sólo para elegir
el destaque; reusar el MP4 de outro cacheado, que mantendría el lenguaje visual viejo.

**Consecuencias**: un render cinemático dura tres segundos más que el contenido, igual
que el flujo anterior que concatenaba el outro, pero ahora la transición visual es
continua. La respuesta informa `visual_style=editorial_cinematic_v2`. El cambio no
publica, no consume cupos externos y no altera CMS, Meta, autopublicadores ni sus
colas. El costo de render es mayor que el layout legacy por las capas y efectos;
queda acotado al flujo manual y conserva fallback.

**Revisar nuevamente cuando**: haya métricas de tiempo/tamaño con videos fuente largos,
se quiera habilitar esta estética en otro workflow o haga falta exponer variantes de
movimiento elegibles por el operador.

### 2026-08-02 — El chrome del Reel usa reservas grandes de lectura móvil

**Decisión**: ampliar en `EditorialReel` la cabecera, la bandera de sección y el footer
como bloques completos, no sólo sus fuentes. La cabecera queda en 164 px con logo de
74 px; la sección en 78 px con etiqueta de 31 px; y el footer en 104 px con texto de
33 px e íconos de 38 px. El medio empieza en y=150, el panel termina en y=1784 y el
presupuesto del titular descuenta la nueva altura de sección.

**Motivo**: al reducir 1080×1920 al tamaño habitual de un teléfono, la escala anterior
perdía jerarquía y no permitía identificar claramente marca, sección ni firma social.

**Alternativas rechazadas**: escalar sólo texto e íconos (produce colisiones dentro de
franjas chicas); agrandar el chrome sin recalcular medio/panel (invade el titular);
cambiar la resolución del Reel (no corrige la proporción visual y altera el contrato).

**Consecuencias**: el medio cede 38 px superiores y 20 px inferiores, mientras el panel
inicial gana altura al comenzar antes. Títulos largos conservan auto-fit y safe area.
El cambio sólo afecta `EditorialReel`; `Main`, cards estáticas y publicadores no cambian.

**Revisar nuevamente cuando**: cambie el lienzo 9:16, el logo o el tamaño de reproducción
objetivo en la UI.

### 2026-08-02 — La fase compacta recompone sección y titular como un solo grupo

**Decisión**: usar dos layouts tipográficos: el grande de hasta 88 px y uno compacto
de hasta 72 px que vuelve a envolver el texto sobre 800 px seguros. Ambos cruzan su
opacidad mediante `compactProgress`; no hay animaciones CSS. El alto real del layout
compacto determina la posición final del panel completo. La sección conserva su
posición relativa a 18 px estructurales del titular y el bloque termina con safe area
antes del footer. Los renglones de `fitText` no pueden partirse otra vez dentro de los
spans de color.

**Motivo**: escalar con origen superior conservaba un vacío negro bajo el titular. El
primer ajuste trasladó sólo el texto y movió ese vacío al espacio entre sección y
título. Mover el panel corrigió el eje vertical, pero la escala uniforme todavía
encogía el ancho y desaprovechaba espacio donde podían entrar más palabras. La unidad
visual correcta es el panel completo con una composición tipográfica propia.

**Alternativas rechazadas**: rellenar la franja con otra capa (oculta el error de
layout); trasladar sólo el titular (separa la sección); mantener escala uniforme
(reduce también el ancho); cambiar los renglones en caliente en un único nodo (salta
durante el wrap); posicionar por cantidad de caracteres (no respeta métricas reales).

**Consecuencias**: sección, títulos cortos o largos y footer mantienen una composición
compacta equilibrada sin alterar la entrada escalonada ni la duración. Es un cambio
exclusivo de `EditorialReel`; no publica ni modifica colas o workflows automáticos.

**Revisar nuevamente cuando**: cambie la tipografía, el máximo de renglones, el ancho
seguro o la geometría del panel/footer.

### 2026-08-03 — La promoción manual a automática prevalece sobre filtros previos de Instagram

**Decisión**: una transición explícita `candidate→automatic` hecha por el operador es
autoritativa para la selección editorial de Instagram. `run_ig` cruza las identidades
de `noticias_meta.json` con `manual_override_history` en
`editorial_candidates.json`; si la noticia conserva ruta `automatic`, puede superar
`IG_ALLOWED_CATEGORIES`, la condición `breaking` y, sólo para Instagram, la espera de
URL Web. El cliente de Instagram no usa esa URL en el payload; sí conserva el gate de
imagen pública. No se agrega un campo ni una migración: se reutiliza evidencia durable
que ya existe. `published_reuse` no participa
porque esa candidata representa una publicación confirmada que sólo se reutiliza en
Premium.

**Motivo**: el operador confirmó que “Enviar a automática” significa publicar esa
noticia, no sólo cambiar una etiqueta interna. Antes, la UI ocultaba la candidata pero
el bootstrap podía omitirla por categoría, creando una falsa expectativa y dejando la
decisión sin efecto.

**Alternativas rechazadas**: tratar cualquier `route_by_channel.instagram=automatic`
como override (ampliaría silenciosamente todas las decisiones automáticas del router);
agregar un segundo marcador al JSON y migrar el estado (duplica la evidencia existente);
revivir `processing` o `dead_letter` (podría duplicar una publicación con outcome
ambiguo).

**Consecuencias**: las promociones existentes y futuras entran a la cola de Instagram
en el próximo ciclo, incluso si la publicación Web quedó pendiente o ausente. La
cola Meta activa tampoco es la única fuente: si el ítem rotó antes del bootstrap, se
recupera el payload que ya conserva `editorial_candidates.json`, con la identidad
original y sin migrar el formato. La
excepción no se extiende a Facebook ni al ruteo automático normal. Se conserva
validación de imagen, deduplicación, `completed`, claims, backoff, rate limit, kill
switch y dead-letter. El bootstrap expone `included_by_manual_override` y
`manual_override_without_web_url`, además de `restored_from_candidate_store`; la UI
confirma el efecto externo antes de guardar.

**Revisar nuevamente cuando**: se agreguen destinos manuales distintos de Instagram o
se quiera que el operador pueda revivir explícitamente un dead-letter después de una
conciliación externa.

### 2026-08-05 — Fuente paparazzi.com.ar: cupo reservado 8+2 en Instagram y carrusel imagen+video

**Decisión**: se agrega paparazzi.com.ar (farándula/espectáculos) como fuente de
scraping (`scraping/base_paparazzi.py`, `main_paparazzi.py`), apagada por defecto
(`SCRAPER_PAPARAZZI_ENABLED=0`). A diferencia de las demás fuentes, sus notas de
Instagram no compiten por `IG_MAX_PER_RUN` (8): `meta/run_ig.py` selecciona dos pools
independientes vía `utils.social_queue.get_pending(..., source_prefix=/exclude_source_prefix=)`
— hasta 8 generales (excluyendo paparazzi) + hasta `IG_PAPARAZZI_MAX_PER_RUN` (2) de
paparazzi — y los concatena. `_allowed_for_instagram` deja pasar cualquier ítem de esa
fuente sin depender de `IG_ALLOWED_CATEGORIES` (su categoría, `espectaculos`, no está en
la lista general por defecto).

Cuando la nota tiene video (la mayoría — el sitio embebe JWPlayer;
`scraping/base_paparazzi.py` resuelve el `media_id` contra el endpoint público
`cdn.jwplayer.com/v2/media/{id}` para obtener una URL mp4 directa y la duración real,
sin headless browser), se publica un carrusel — portada (mismo generador que el resto
del automático, `layout/image_generator.py`) + 1 o 2 slides de video editados con la
misma marca (`utils.video_renderer.render_paparazzi_clips`, nuevo, 1080×1350 igual
aspect-ratio que la portada). Usa como máximo `PAPARAZZI_CAROUSEL_VIDEO_TOTAL_MAX_SECONDS`
(120s) reales del video fuente — las notas fuente son entrevistas de varios minutos,
nunca aptas para publicar completas — y si eso supera
`PAPARAZZI_CAROUSEL_VIDEO_PART_MAX_SECONDS` (60s, límite de Instagram por hijo de video
en un carrusel), lo divide en 2 partes consecutivas de a lo sumo 60s cada una (carrusel
de 3 slides: portada + parte 1 + parte 2). Sin video utilizable, cae al post estándar de
imagen sola — nunca fuerza un carrusel de una sola imagen.
`meta/ig_client.post_paparazzi_carousel_to_instagram` es la función nueva; reutiliza el
mismo `ig_posted.json`/dedup que el flujo automático normal (a diferencia del carrusel
Premium, que es social-only con estado propio), porque estos ítems sí pasan por la cola
social estándar.

**Corrección post-activación (mismo día)**: al activar en producción, el primer ciclo
real mostró que ninguna nota de paparazzi llegaba a Instagram pese al cupo 8+2 — el
gate del router editorial (`EDITORIAL_ROUTER_ENABLED=true`, `_routed_for_instagram` en
`meta/run_ig.py`) es *independiente* del gate de categoría y bloqueaba todo por no
tener vínculo riojano (`gate:no_riojan_link`), algo que farándula nacional nunca va a
tener por diseño. `_routed_for_instagram` ahora bypassa "candidate" específicamente
para la fuente paparazzi (su propio cupo 8+2 + carrusel ES su política editorial, no
necesita también aprobar la del router), pero sigue respetando "suppressed"
(duplicado técnico real — protección que no depende de localidad).

**Corrección #2 (mismo día)**: Facebook no tenía ninguna lógica específica para
paparazzi — `meta/run_fb.py` llamaba `post_to_facebook_detailed` para todo, que sube
video nativo cuando hay `video_url` sin distinguir la fuente. Como el scraper deja el
`video_url` crudo del sitio (la entrevista completa, sin recortar ni marca — ver
`scraping/base_paparazzi.py`), varias notas salieron a Facebook con el video original
sin editar. Nueva función `meta/fb_client.py::post_paparazzi_video_to_facebook`
(dispatchada desde `meta/run_fb.py` igual que en Instagram): sube un único clip
editado vía `utils.video_renderer.render_paparazzi_clips(noticia, split=False)` —
Facebook no tiene el límite de 60s por hijo que sí tiene el carrusel de Instagram, así
que no hace falta dividir en partes; usa el mismo tope de
`PAPARAZZI_CAROUSEL_VIDEO_TOTAL_MAX_SECONDS` (120s) y el mismo branding que la
portada. Sin video utilizable, cae al post estándar (link/imagen), igual que del lado
de Instagram. `render_paparazzi_clips` ganó el parámetro `split` (default `True`) para
que Instagram y Facebook reutilicen exactamente la misma lógica de descarga/recorte/marca
sin duplicar código.

Se validó contra la Graph API real antes de construir el pipeline (spike de un solo
uso, no versionado): un carrusel con hijo `image_url` + hijo `video_url`+`media_type:
"VIDEO"` (ambos `is_carousel_item: "true"`) fue aceptado y publicado con éxito, mismo
aspect-ratio 4:5 en ambos hijos.

**Motivo**: el operador pidió sumar farándula sin diluir el cupo curado de Instagram
que ya tienen las categorías locales (`interior`, `sociedad`, `politica` + breaking), y
pidió específicamente que el video acompañe a la imagen "con el mismo estilo" en vez de
sólo texto.

**Alternativas rechazadas**: subir `IG_MAX_PER_RUN` a 10 y agregar `espectaculos` a
`IG_ALLOWED_CATEGORIES` (dejaría que ambos pools compitan por el mismo cupo sin
garantizar el reparto 8+2); reusar el carrusel Premium tal cual (es social-only, con su
propio estado y sin conexión a la cola/dedup automática que necesitan estas notas
scrapeadas); publicar el video completo de la entrevista sin recortar (excede el límite
de duración de Instagram para hijos de carrusel).

**Consecuencias**: `utils.editorial_priority.item_source()` y los parámetros
`source_prefix`/`exclude_source_prefix` de `get_pending` quedan disponibles como
mecanismo genérico de cupo reservado por fuente — cualquier fuente futura con la misma
necesidad puede reusarlos sin tocar `split_priority_batch`. paparazzi.com.ar
rate-limitea (429) sin pausa entre requests; el scraper aplica su propio
`PAPARAZZI_REQUEST_DELAY_SECONDS` (2.5s), a diferencia de las demás fuentes.

**Revisar nuevamente cuando**: Meta cambie los límites de duración/aspect-ratio para
video en hijos de carrusel, o se quiera un cupo reservado por fuente para más de una
fuente a la vez (hoy el mecanismo soporta N fuentes vía prefijo, pero sólo paparazzi lo
usa).

### 2026-08-05 — Estadísticas de Instagram promueven candidatas de buen rendimiento

**Decisión**: nueva etapa `meta/ig_insights.py` (agregada a `CYCLE_STEPS` en
`run_24x7.py` y `CYCLE_SCRIPTS` en `cli.py`, tag de canal `instagram`), apagada por
`IG_STATS_ENABLED`. Cada ciclo trae `reach`/`total_interactions` de hasta
`IG_STATS_MAX_POSTS_PER_RUN` (30) publicaciones recientes de `ig_posted.json`
(usando el campo `seccion` que cada publicación ya guarda) y agrega una tasa de
interacción (`total_interactions / reach`) por categoría normalizada, persistida en
`data/ig_category_performance.json`. Sólo hace `GET`; nunca publica ni toca colas.

El router editorial (`utils/editorial_router.py::evaluate_routing`) gana un segundo
camino para pasar el gate de localidad: si la nota no tiene vínculo riojano
confirmado (`detect_riojan_link`) pero su categoría tiene rendimiento fuerte
(`utils.category_performance.is_strong_performing_category` — tasa de interacción de
la categoría ≥ tasa promedio de la cuenta × `IG_STATS_PROMOTION_THRESHOLD_RATIO`
(1.0), con al menos `IG_STATS_MIN_SAMPLE_SIZE` (5) publicaciones de muestra), pasa
igual que si tuviera vínculo riojano confirmado. Deliberadamente **no** bypassa nada
más: breaking, material_update y sobre todo `TOPIC_AUTOMATIC_CAP` (el tope por tema)
se evalúan exactamente igual después — el rendimiento histórico decide si una
categoría entera merece confianza, no si un tema puntual puede saturar el feed.
`evaluate_routing` sigue siendo pura (recibe `category_performance` ya cargado por el
llamador, `utils.category_performance.load_category_performance()`, que devuelve `{}`
— mismo efecto que sin datos — si `IG_STATS_PROMOTION_ENABLED` está apagado o el
archivo no existe todavía). `openIA/rewrite_news.py` lo carga una sola vez por
corrida, no por noticia.

**Motivo**: el operador reportó ver demasiadas candidatas pendientes de revisión
manual (181 al momento de esta decisión — Deportes 53, Política 38, Policiales 36,
etc.), producto de que `detect_riojan_link` es puramente determinístico
(hashtag/categoría "interior"/keyword de localidad) y no tiene forma de reconocer que
una categoría entera viene funcionando bien en Instagram aunque una nota puntual no
mencione una localidad riojana. Pidió explícitamente usar las estadísticas reales de
Instagram como señal para no exigir revisión manual en esos casos.

**Alternativas rechazadas**: ampliar `IG_ALLOWED_CATEGORIES` estáticamente según
rendimiento (se discutió pero se descartó — mezclar un gate estático con una señal que
cambia con el tiempo es más confuso que extender el router, que ya es el lugar
correcto para decisiones caso-por-caso); usar alcance (`reach`) solo en vez de tasa de
interacción (el operador pidió específicamente la tasa, que normaliza por alcance en
vez de premiar posts que simplemente llegaron a más cuentas sin generar reacción).

**Consecuencias**: con la cuenta todavía joven (pocas publicaciones, historial de
horas no de meses), la mayoría de las categorías no van a alcanzar
`IG_STATS_MIN_SAMPLE_SIZE` todavía — el efecto práctico crece a medida que
`ig_posted.json` acumula más publicaciones con estadísticas reales. `IG_STATS_ENABLED`
y `IG_STATS_PROMOTION_ENABLED` son flags independientes: se puede recolectar
estadísticas sin que cambien las decisiones de ruteo (útil para observar antes de
confiar), o apagar solo la promoción sin perder la recolección.

**Revisar nuevamente cuando**: haya suficiente historial (semanas, no días) para
evaluar si `IG_STATS_PROMOTION_THRESHOLD_RATIO=1.0` es el punto justo, o si conviene
diferenciar el umbral por categoría en vez de un único ratio global.

### 2026-08-05 — El clip de video paparazzi se marca con Remotion, no PIL/ffmpeg

**Decisión**: nueva composición Remotion `PaparazziClip` (1080×1350,
`remotion/src/PaparazziClip.tsx`, registrada en `Root.tsx`) reemplaza el overlay
PIL/ffmpeg simple (barra de color + logo) que marcaba el clip del carrusel paparazzi
hasta ahora. La composición reusa exactamente el mismo chrome de marca que
`AutomaticInstagramCard` (la portada del mismo carrusel): `StillLayout` +
`EditorialMasthead` (logo, "La Voz Riojana", sección con color de `mode.accent`) +
`SocialFooter` (íconos FB/IG + `lavozriojana.com`), sin título propio (el titular ya
vive en la portada). El video fuente se compone con el mismo truco que
`EditorialReel` para material que no es nativamente 4:5 (entrevistas sueles ser
16:9): fondo blureado a pantalla completa (`@remotion/media` `&lt;Video&gt;` con
`objectFit="cover"` + `blur(50px)`) + copia nítida encima en `objectFit="contain"`,
sin recorte feo.

Del lado Python, `utils.video_renderer.render_paparazzi_clips` ahora recorta el
segmento con ffmpeg puro (`_ffmpeg_trim_clip`, sin marca) y se lo pasa a
`_render_remotion_paparazzi_clip` (mismo patrón que `_render_remotion_main`: copia el
asset a `remotion/public/tmp/`, escribe props a JSON, `npx remotion render
PaparazziClip ... --props=...`). Si Remotion/Node no está disponible o el render
falla, cae al overlay PIL/ffmpeg anterior (`_paparazzi_overlay` +
`_ffmpeg_compose_paparazzi_clip`, ahora operando sobre el clip ya recortado en vez de
recortar+marcar en un solo paso) — mismo patrón de fallback que `render_video()` con
`Main`/`EditorialReel`. No hay flag nuevo: la disponibilidad de Remotion es el gate,
igual que en el resto del sistema.

**Motivo**: el operador pidió explícitamente que la edición de video use el mismo
sistema Remotion/"Editorial Cinemática Riojana" que ya se ve en la UI manual de Reels
(127.0.0.1:8765) en vez del overlay simple — el video del carrusel quedaba visualmente
desprolijo al lado de una portada ya renderizada con el sistema de diseño completo.

**Hallazgo durante la investigación**: el sistema de diseño Remotion
(`designSystem.ts::SECTION_MODE`) mapea `espectaculos` al modo `"editorial"` (acento
azul), mientras que `layout/image_generator.py::SECTION_COLORS` lo mapea a rojo. El
overlay PIL de fallback sigue usando el rojo de `layout/image_generator.py` (no se
tocó, es sólo el camino degradado) — si se quiere reconciliar, hay que decidir cuál de
los dos sistemas es la fuente de verdad para esa categoría.

**Alternativas rechazadas**: reescribir `_paparazzi_overlay` en PIL para que se vea
más parecido a mano (no logra paridad real con el sistema de diseño — tipografía,
gradientes y el truco de blur-backdrop para video no-4:5 son mucho más simples de
mantener en React/Remotion, que ya es la fuente de verdad visual del resto del
sistema); renderizar el video completo con `EditorialReel` y recortarlo a 4:5 después
(esa composición es 9:16 con outro/título pensados para Reels independientes, no para
un slide de carrusel — recortar post-render pierde el control fino del encuadre).

**Consecuencias**: cada segmento ahora pasa por un recorte ffmpeg previo (sin marca)
antes del render Remotion — un paso más que antes, pero necesario porque
`&lt;Video&gt;` de Remotion reproduce el archivo completo tal cual (no hay trim por
props en esta composición); es más simple recortar antes que sumar lógica de offset
de frames a la composición. Los renders Remotion de video (a diferencia de los
stills) siempre son un subprocess fresco (`npx remotion render`), sin servidor
persistente — mismo costo por render que ya tenían `Main`/`EditorialReel`.

**Revisar nuevamente cuando**: se quiera evitar el recorte ffmpeg previo agregando
soporte de `startFrom`/duración por props directamente en `PaparazziClip`, o se
decida reconciliar el color de "espectaculos" entre `designSystem.ts` y
`layout/image_generator.py`.

### 2026-08-10 — Reel independiente de paparazzi (video solo), motor 127.0.0.1:8765

**Decisión**: cuando una nota de paparazzi.com.ar con video fuente ya se publicó con
éxito como carrusel/video estándar (`meta.ig_client.post_paparazzi_carousel_to_instagram`,
que dispara internamente el video nativo de Facebook también — ver decisión
2026-08-05), `meta/run_ig.py` dispara además, best-effort,
`utils.paparazzi_reels.publish_paparazzi_reel(noticia)`: renderiza un Reel con el
mismo motor que la UI manual (`utils.video_renderer.render_video` — Remotion
`EditorialReel`/`Main` con título superpuesto, distinto del clip de marca simple sin
título que usa el carrusel, `PaparazziClip`) a partir del mismo `video_url` crudo del
scraper, lo sube a R2 y lo publica como **segunda publicación independiente** en
Instagram (`media_type: REELS`) y Facebook (`/videos`).

Nuevas funciones "tontas" sin dedup propio —
`meta.ig_client.post_reel_video_to_instagram` y
`meta.fb_client.post_reel_video_to_facebook`, ambas toman un `item` con `video_url` ya
hosteado en R2 y publican sin chequear duplicados. La idempotencia vive enteramente en
`utils/paparazzi_reels.py`, con estado propio (`data/paparazzi_reels_posted.json`,
dedup_key `reel:{hash}` derivado de la misma identidad que el carrusel) — a propósito
separado de `ig_posted.json`/`fb_posted.json`: si reusara ese estado, el chequeo de
"publicación similar previa" (`_posted_duplicate_reason`, mismo `canonical_url`/`url`
que el carrusel ya publicado) bloquearía el Reel pensando que es un duplicado técnico,
cuando en realidad es una segunda publicación intencional en otro formato. Mismo
patrón que el carrusel premium (`premium_ig_posted.json`) para el mismo problema.

Apagado por defecto (`PAPARAZZI_REEL_ENABLED=false`) — no cambia el comportamiento
actual hasta activación explícita, siguiendo el mismo patrón que el resto de los kill
switches del proyecto. Con el flag encendido, cada plataforma respeta además su propio
switch (`IG_PUBLISH_ENABLED`/`FB_PUBLISH_ENABLED`): si sólo una está prendida, el Reel
se publica sólo ahí, nunca bypassa el switch de la otra. Si el video fuente no se
puede descargar al momento de renderizar (`render_info["source_used"] != "video"` —
cayó a Ken Burns/overlay), no se publica nada: este flujo es explícitamente "el video
solo", no un Reel de imagen.

**Motivo**: el operador pidió que las notas de paparazzi que ya salen con video en el
carrusel/nativo también salgan como Reel independiente (mejor alcance orgánico que un
hijo de carrusel), usando el mismo generador con título superpuesto que ya usa a mano
en la UI de Reels (127.0.0.1:8765) en vez del branding sin título del clip de
carrusel.

**Alternativas rechazadas**: reusar `ig_posted.json`/`fb_posted.json` con un
`dedup_key` distinto (el `dedup_key` exacto sí es único, pero
`_posted_duplicate_reason`/`_is_posted` de esos estados igual comparan por
`canonical_url`/`url` contra registros ya existentes, bloqueando el Reel); armar un
nuevo stage/script (`meta/run_paparazzi_reels.py`) con su propio canal en
`run_24x7.py`/`cli.py`/`utils/deployment.py` (más superficie para una función que
sólo aplica a un subconjunto de una sola fuente ya gateada por su propio flag; el
punto natural para generar el Reel es el mismo lugar donde ya se conoce el `noticia`
completo recién publicado, sin tener que releer ningún estado); recortar el video
fuente antes de pasarlo a `render_video` (innecesario — `render_video` ya limita a
90s reales del inicio del video, igual que si un operador pegara la misma URL larga en
la UI manual).

**Consecuencias**: una nota de paparazzi con video puede terminar publicada hasta 3
veces (carrusel IG, video nativo FB, Reel IG+FB) — intencional, no es un bug de dedup.
El renderizado ocurre síncronamente dentro del loop de `run_ig.py` (mismo patrón que
ya tenía el recorte del carrusel), agregando latencia por nota paparazzi cuando el
flag está activo. Cualquier fallo del Reel (render, R2, Graph API) se loguea pero
nunca afecta el resultado/contadores de la etapa `instagram` ni la publicación ya
confirmada del carrusel.

**Revisar nuevamente cuando**: se quiera medir el Reel independiente con estadísticas
propias (hoy `meta/ig_insights.py` sólo lee de `ig_posted.json`, no de
`paparazzi_reels_posted.json`), o se decida que el recorte de duración deba usar una
ventana distinta a "los primeros 90s" (por ejemplo, el mismo criterio de
`render_paparazzi_clips`).

### 2026-08-15 — Fuente infobae.com/sociedad/policiales/ y lote único de publicación (3 baldes) para Web/Facebook/Instagram

**Decisión**: se agrega infobae.com/sociedad/policiales/ (`scraping/base_infobae.py`,
`main_infobae_policiales.py`, apagada por defecto hasta probarse, luego habilitada) como
segunda fuente de policiales nacional/video, junto a paparazzi.com.ar. A diferencia de
TN.com.ar (evaluado y descartado: su player vodgc/Genoa resuelve el video con JS
ofuscado, sin endpoint público), Infobae embebe JWPlayer estándar — el JSON-LD
`VideoObject.contentUrl` de la nota ya trae la URL mp4 directa
(`cdn.jwplayer.com/videos/{id}.mp4`), sin resolver nada contra una API ni headless
browser. Política propia de la fuente: sólo se guarda una nota si tiene video o vínculo
riojano (`utils.editorial_router.detect_riojan_link`, reutilizado tal cual) — el resto
se descarta en el scraping mismo, antes de gastar reescritura, vía un nuevo parámetro
`extra_discard` en `scraping/runner.py::run_section` (opcional, `None` por defecto —
aditivo, no cambia el comportamiento de ninguna otra fuente).

Al mismo tiempo se reemplazó por completo el criterio de qué se publica en cada canal.
Antes: Web publicaba casi todo (sólo tope de Deportes=1/corrida), Facebook publicaba
literalmente todo lo que tuviera `web_url` (sin ningún filtro), e Instagram era el único
canal con curación real — un gate de categoría (`IG_ALLOWED_CATEGORIES`) más el router
editorial (`detect_riojan_link`, candidate/automatic), y paparazzi tenía además un cupo
reservado propio (`IG_PAPARAZZI_MAX_PER_RUN=2`) que bypassaba ese gate por completo. El
resultado observable: Instagram se llenaba de espectáculo (paparazzi, vía reservado sin
gate) mientras notas locales/policiales de La Rioja genuinas quedaban en `"candidate"`
sin publicarse — el gate de vínculo riojano exige mencionar literalmente una de ~20
localidades en el texto, algo que un medio riojano no siempre repite porque el contexto
ya es local.

Se reemplaza todo eso por un único cálculo de lote (`utils/publish_selection.py`,
`select_publish_batch.py` — nueva etapa en `run_all.py`, después de
`openIA/rewrite_news.py`) que decide qué se publica una sola vez por ciclo y lo marca
(`selected_for_publish`, `publish_batch_id`, `publish_bucket`) en ambas colas de salida
de la reescritura (`noticias_meta.json` y `noticias_web_pending.json`, correlacionadas
por `canonical_url`/`url`) — Web, Facebook e Instagram terminan publicando exactamente
el mismo lote, en vez de cada uno decidir por su cuenta. Tres baldes por corrida:
- **Local** (`PUBLISH_LOCAL_MAX_PER_RUN=6`): cualquier fuente que no sea paparazzi ni
  infobae, en el orden de prioridad editorial ya existente
  (`utils.editorial_priority.priority_interleave`, que ya prioriza
  policiales/interior por delante de política/sociedad/deportes) — sin código nuevo
  para el orden. Al excluir paparazzi/infobae por fuente (no por categoría ni por
  texto), el gate de vínculo riojano deja de ser necesario para este balde: todo lo
  que entra ya es de un medio riojano por construcción.
- **Paparazzi** (`PUBLISH_PAPARAZZI_MAX_PER_RUN=2`): video primero, después por el
  score de relevancia que ya calculaba la reescritura (`paparazzi_relevance_score`) —
  sin llamadas de IA nuevas.
- **Infobae** (`PUBLISH_INFOBAE_MAX_PER_RUN=2`): video primero, después por intensidad
  de `BREAKING_KEYWORDS` en el título (proxy gratuito de "fuerte/polémica", sin IA) —
  se evaluó agregar un score con IA como el de paparazzi y se descartó para no sumar
  llamadas por nota.

`meta/run_ig.py` y `meta/run_fb.py` ahora sólo encolan lo marcado `selected_for_publish`
(más `web_url` verificado); `pipeline/node_webapp/publisher.py::publish_pending` hace lo
mismo en vez de `split_priority_batch` con cap de Deportes. Se retiraron por completo
(código y variables): `IG_ALLOWED_CATEGORIES`, `_allowed_for_instagram`,
`_routed_for_instagram`, `IG_PAPARAZZI_MAX_PER_RUN`, `EDITORIAL_ROUTER_ENABLED` (el
router seguía corriendo igual sin el flag — sólo controlaba si `run_ig.py` lo
consultaba), `WEB_PUBLISH_MAX_PER_RUN`/`WEB_MAX_DEPORTES_PER_RUN`/`MAX_DEPORTES_PER_RUN`/
`SOCIAL_MAX_DEPORTES_PER_RUN` y `utils.paparazzi_relevance.passes_relevance_gate` (el
score en sí, `score_relevance`, se conserva — ahora alimenta el orden del balde en vez
de un gate booleano). Lo único del router que sigue gateando Instagram es
`route_by_channel.instagram == "suppressed"` (duplicado técnico real), igual que antes
sólo aplicaba a paparazzi — ahora aplica parejo a cualquier fuente.

**Corrección post-activación (mismo día)**: al reescribir `_matches_manual_automatic`
para depender sólo de `not suppressed` (en vez de exigir además
`route_by_channel.instagram == "automatic"`), un backlog de 50 candidatas que un
operador había promovido manualmente vía UI en días previos — nunca publicadas porque
el gate viejo las mantenía bloqueadas pese a la promoción — entraron todas de una sola
corrida de `run_ig.py`. Varias con video de paparazzi (minutos de procesamiento cada
una) hicieron que la etapa superara el timeout de 1200s dos ciclos seguidos
(`error_type: timeout`, `exit_code: 1`, cero publicadas). Se agregó
`IG_MANUAL_OVERRIDE_MAX_PER_RUN` (default 3): tope combinado entre los dos caminos de
restauración manual de `_bootstrap_queue` (encontradas en `noticias_meta.json` +
recuperadas desde `editorial_candidates.json`), pacea el drenaje del backlog a través
de varias corridas en vez de intentarlo todo junto. Lo no procesado por falta de cupo
no se pierde — sigue en `editorial_candidates.json`, elegible en la próxima corrida.

**Corrección post-activación #2 (mismo día) — la causa real de por qué casi nada
llegaba a Facebook/Instagram**: con el lote nuevo corriendo, `noticias_meta.json`
mostraba **0 de 952 notas con `web_url`** — incluidas las 8 recién seleccionadas por el
lote. El gate que exige `web_url` antes de publicar en redes es intencional (ver
KNOWN_ISSUES #52), pero no debería fallar para casi todo. Dos bugs distintos, ambos
preexistentes a este cambio:

1. `openIA/rewrite_news.py::normalize_meta_queue()` reconstruye **cada ítem** de
   `noticias_meta.json` vía `build_meta_item()` en **cada corrida** del pipeline (no
   sólo la primera vez — corre sin condición alguna dentro de
   `run_rewrite_pipeline()`), y `build_meta_item()` sólo conserva los campos listados
   en `META_FIELDS`. `web_url` (escrito por
   `pipeline.node_webapp.publisher.sync_meta_web_link` justo después de publicar en
   Web) nunca estuvo en esa lista — se borraba en silencio en el ciclo siguiente. Esto
   también amenazaba los campos nuevos de esta misma decisión
   (`selected_for_publish`/`publish_batch_id`/`publish_batch_at`/`publish_bucket`).
   Corrección: se agregaron `web_url`, `noticia_url`, `web_published_at`, `web_slug`,
   `web_post_id` y los 4 campos del lote a `META_FIELDS`. Test de regresión:
   `tests.test_node_webapp_publisher::test_normalize_meta_queue_preserves_fields_written_after_the_fact`.
2. `utils/publish_selection.py::compute_next_batch()` armaba el pool de candidatas
   sólo desde `noticias_meta.json` (952 ítems, un histórico que crece y se poda por su
   propio TTL) sin verificar que el ítem siguiera vivo en `noticias_web_pending.json`
   (29 ítems — se vacía al publicar y se poda por su propio TTL, independiente del de
   meta). Resultado: el lote podía seleccionar notas cuya entrada en la cola web ya
   había expirado semanas atrás, que nunca iban a conseguir `web_url` sin importar
   cuántas veces se recalculara el lote — de las primeras 8 seleccionadas, 7 eran así.
   Corrección: el pool ahora filtra a ítems que ya tienen `web_url` (publicados antes)
   O siguen presentes en `noticias_web_pending.json` (van a publicarse este ciclo o uno
   próximo). Test de regresión:
   `tests.test_publish_selection::test_excludes_meta_items_whose_web_queue_entry_already_expired`.

Reparación de datos (una vez, sobre producción): se restauraron desde backup las 29
entradas de `noticias_meta.json` correspondientes a notas que seguían vivas en
`noticias_web_pending.json` y que un cleanup manual previo había borrado por error (por
tener el mismo síntoma — sin `web_url` — que el backlog genuinamente muerto); se
recuperó `web_url` desde `noticias_web_publicadas.json` para una nota que sí se había
publicado antes; se eliminaron 7 notas sin salida posible (ni `web_url` ni presencia en
la cola web). Validado end-to-end contra producción real tras el fix: Web publicó 7/7,
Facebook 7/7 (incluye video paparazzi editado), Instagram 8/8 (incluye carrusel + reel
de una nota que vino del lote nuevo, no de un override manual) — la cadena
scraping→reescritura→lote→Web→sync→Facebook/Instagram quedó confirmada funcionando de
punta a punta, no sólo en tests.

**Motivo**: el operador pidió sumar policiales/video nacional sin caer en ninguno de los
dos extremos — ni "se publica todo en todos lados" (Web/Facebook de antes) ni "casi
nada local llega a Instagram" (el gate de vínculo riojano de antes) — y que el criterio
de selección sea el mismo en los 3 canales, coherente con un medio local que también
publica espectáculo y policiales/video nacional pero de forma acotada, no dominante.

**Alternativas rechazadas**: TN.com.ar como fuente de policiales/video nacional (video
sin resolver, ver arriba); mantener el gate de vínculo riojano por texto y sólo ampliar
la lista de localidades (no ataca la causa real — un medio riojano no necesita nombrar
la provincia en cada nota); cupo reservado propio para infobae igual que paparazzi
(hubiera mantenido dos mecanismos de selección distintos en vez de uno solo aplicado
parejo).

**Consecuencias**: Web y Facebook dejan de ser un espejo 1:1 de todo lo scrapeado — sólo
publican el lote curado. Cualquier fuente nueva que se agregue en el futuro entra
automáticamente en el balde "local" (no necesita código nuevo) salvo que se le quiera
dar su propio balde nacional, como paparazzi/infobae.

**Revisar nuevamente cuando**: se quiera que el lote sea literalmente idéntico
ítem-por-ítem entre los 3 canales en vez de "mismo criterio, misma marca, cada canal
publica a su propio ritmo" (hoy Web/Facebook/Instagram pueden desfasarse si alguno
falla o queda pendiente); se agregue una tercera fuente nacional (definir si comparte
cupo con paparazzi/infobae o necesita balde propio); o el backlog de candidatas
manuales (`IG_MANUAL_OVERRIDE_MAX_PER_RUN`) se drene por completo y el tope pueda
subirse sin riesgo de timeout.

### 2026-08-15 — El balde local no completa con Deportes/Espectáculos; el cupo libre pasa a paparazzi/infobae

**Decisión**: el operador reportó que se estaba publicando mucho Deportes. Causa:
`utils.publish_selection.select_batch` llenaba el balde local (`PUBLISH_LOCAL_MAX_PER_RUN=6`)
recorriendo todo el orden de prioridad editorial cuando no había 6 candidatas de
policiales/interior — bajando hasta política, sociedad, y finalmente deportes, la
categoría de menor prioridad. Se agrega `PUBLISH_LOCAL_EXCLUDED_CATEGORIES` (default
`deportes,espectaculos`): estas categorías quedan afuera del balde local por completo,
nunca completan aunque no haya nada más disponible esa corrida. La capacidad que el
local deja sin usar (`shortfall = PUBLISH_LOCAL_MAX_PER_RUN - len(local_selected)`) se
reparte entre paparazzi e infobae — mitad y mitad, redondeando a favor de paparazzi —
en vez de perderse; si uno de los dos no tiene candidatas suficientes para usar su
extra, el remanente pasa al otro (`select_batch`, ver docstring).

**Motivo**: Deportes es la categoría de menor prioridad editorial por diseño
(`DEFAULT_CATEGORY_PRIORITY["deportes"] = 9`, la más alta) — llegaba a publicarse sólo
porque completaba el cupo, no porque compitiera bien. El operador prefiere que ese
espacio lo ocupe contenido ya curado (paparazzi con score de relevancia, infobae con
video/intensidad) antes que relleno deportivo de bajo impacto. `espectaculos` se excluye
también porque paparazzi ya cubre esa categoría a nivel nacional con su propio criterio
de selección — no hace falta que el balde local la duplique con contenido local de menor
alcance.

**Alternativas rechazadas**: bajar `PUBLISH_LOCAL_MAX_PER_RUN` (reduciría también
policiales/interior genuino, no sólo el relleno); excluir deportes/espectaculos del todo
el sistema en vez de sólo del balde local (deportes/espectaculos locales fuertes
igual pueden competir si alguna vez se les da un balde propio — acá sólo se les quita
el rol de "relleno automático").

**Consecuencias**: en una corrida sin suficiente policiales/interior/política/sociedad
local, paparazzi e infobae pueden superar su cupo nominal (hasta duplicarlo) esa
corrida puntual — es intencional, no un bug de cupo.

**Revisar nuevamente cuando**: se quiera un balde propio para deportes/espectaculos
local en vez de excluirlos sin más; o `PUBLISH_LOCAL_EXCLUDED_CATEGORIES` necesite
categorías adicionales según cómo evolucione el volumen por fuente.

---

### 2026-08-21 — El servicio corre exclusivamente en una PC de producción dedicada

**Decisión**: `AutoPublicador_LaVozRiojana` sólo se ejecuta 24/7 (supervisor + UI
manual + tareas programadas) en una PC de producción dedicada
(`PC@192.168.1.150`, `C:\LVR`), accedida por SSH con clave. Cualquier otra copia del
repo, incluida la máquina de desarrollo (`pc10`), es exclusivamente para escribir
código, correr tests y validar renders — nunca para correr el servicio real, ni
siquiera temporalmente. El flujo de cambios es: desarrollar/probar en dev → commit →
push → PR con CI (`reliability-windows`) verde → merge a `main` → `git pull` +
reinicio del backend por SSH en la PC de producción.

**Motivo**: la máquina de desarrollo conservaba tareas programadas
(`LaVozRiojana-24x7`, `LaVozRiojana-ManualUI`) del arranque productivo original del
2026-07-27. Al migrar el servicio a la PC dedicada se detuvieron los procesos en dev
pero no se borraron esas tareas, que lo relanzaron solas cada 5 minutos con
credenciales productivas reales — dos instancias vivas, con las mismas credenciales
de Facebook/Instagram/OpenAI/R2/CMS, sin compartir estado de deduplicación entre sí.
Ver el incidente completo en `docs/KNOWN_ISSUES.md` #84.

**Alternativas rechazadas**:
- Dejar ambas máquinas capaces de correr el servicio y confiar en que el operador
  recuerde apagar una antes de encender la otra: rechazada porque ya falló una vez
  de esta forma exacta, y el costo de un error (publicación duplicada en redes con
  cuentas reales) es alto y visible públicamente.
- Compartir un único `.env`/`data/` entre ambas máquinas (por ejemplo, por una
  carpeta de red): rechazada porque el bloqueo de archivos (`FileLock`) protege
  contra corrupción de un JSON individual, pero no fue diseñado ni probado para dos
  supervisores completos compitiendo por las mismas colas desde dos hosts.

**Consecuencias**: todo cambio de código tarda un paso más en llegar a producción
(push + PR + merge + pull + restart por SSH, en vez de simplemente reiniciar en el
lugar donde se editó). A cambio, dev puede tener `.env` de pruebas, credenciales
apagadas o `PIPELINE_DEPLOYMENT_MODE=observe` sin ningún riesgo de que eso se
confunda con producción real. El procedimiento de despliegue queda documentado en
`docs/RUNBOOK.md` ("Entorno: desarrollo vs. producción").

**Revisar nuevamente cuando**: se decida automatizar el despliegue (CI/CD real hacia
la PC de producción) en vez de `git pull` manual por SSH; o se agregue una segunda
PC de producción, caso que `Ops\docs\ARCHITECTURE.md` (proyecto hermano HolaSalta)
ya advierte que requiere asignar capacidades/recursos explícitos, no asumir un
segundo agente con todo habilitado por default.

---

### 2026-09-10 — SQLite derivado para el Archive Context Engine (no reemplaza JSON)

**Decisión**: crear `data/derived/editorial_context.sqlite3` (índice FTS5 con
fallback `LIKE`, probado en runtime) como índice **derivado, reconstruible y no
autoritativo** para el Archive Context Engine y Story Engine
(`docs/EDITORIAL_CONTEXT.md`). Las colas JSON siguen siendo el estado autoritativo.

**Motivo**: la decisión previa de 2026-07-23 rechazó migrar a SQLite como
*reemplazo* de JSON por falta de evidencia de volumen — esa razón sigue vigente y no
se contradice acá. Lo que se necesita ahora es un índice de búsqueda full-text sobre
miles de notas históricas para el retrieval en dos pasos (Parte 7 del plan de
contexto editorial), algo que recorrer JSON completo no puede resolver a un costo
razonable, y que además puede borrarse y reconstruirse sin ningún riesgo (`cli.py
archive-index rebuild`), a diferencia de las colas productivas.

**Alternativas rechazadas**: reemplazar las colas JSON por SQLite (fuera de alcance
y contradiría la decisión anterior); mantener sólo búsqueda en memoria sobre JSON
completo por ciclo (no escala con miles de notas ni sobrevive reinicios sin
recalcular todo).

**Consecuencias**: nueva dependencia de runtime (sqlite3, ya en la stdlib, sin
paquete nuevo) y un archivo binario nuevo en `data/derived/` (gitignored). Si el
build de `sqlite3` del host no soporta FTS5, se usa automáticamente un fallback
`LIKE` más lento pero funcional — confirmado disponible en Python 3.10.0 (mismo
build que producción) al momento de esta decisión.

**Revisar nuevamente cuando**: el volumen de `archive_articles` crezca lo
suficiente como para que el fallback `LIKE` (si algún host no soporta FTS5) se
vuelva lento; o se quiera exponer un buscador de noticias público
(`ArchiveSearchProvider` ya está diseñado para eso, Parte 48).

---

### 2026-09-10 — Backfill del archivo propio vía API del CMS, no sitemap

**Decisión**: usar `GET /api/public/posts` (endpoint de lectura ya existente del
CMS propio) como fuente principal de backfill histórico
(`editorial_context/archive_backfill.py`), en vez de sitemap + JSON-LD por
artículo como sugiere el orden de preferencia genérico de la Parte 6 del plan.

**Motivo**: `noticias_web_publicadas.json` resultó ser sólo una ventana rodante de
7 días (podada en cada lectura por `publisher.py::_load_published_history`), no un
histórico completo — el plan ya anticipaba que podía hacer falta backfill. El
endpoint público del CMS ya devuelve exactamente los campos necesarios
(slug/título/excerpt/categoría/fecha/tags) paginado, en una sola llamada por
página; sitemap + JSON-LD hubiera requerido primero descubrir todas las URLs y
después un fetch HTML por artículo — más requests, más lento, mismo resultado.

**Alternativas rechazadas**: sitemap + JSON-LD por artículo (más caro, más lento,
sin ventaja de datos); scraping del HTML público de cada nota (innecesario
existiendo un endpoint JSON propio).

**Consecuencias**: el backfill depende de que `GET /api/public/posts` no cambie de
forma sin aviso — los nombres de campo se tomaron de la auditoría del repo
`LaVozRiojana`, no de una respuesta real verificada; queda como riesgo abierto
documentado (`docs/EDITORIAL_CONTEXT_PROGRESS.md`).

**Revisar nuevamente cuando**: se confirme el formato exacto de
`GET /api/public/posts` contra una respuesta real; o el CMS cambie ese contrato.

---

### 2026-09-10 — `metadata` JSON existente para "En contexto", columna nueva sólo para `storyKey`

**Decisión**: en el CMS (`Post`), agregar únicamente una columna nueva real
(`storyKey String? @db.VarChar(160)`, indexada) para el timeline; el antecedente
"En contexto" (cuando no hay timeline) se guarda dentro del campo `metadata Json?`
que ya existía (`metadata.archiveContext`), sin modelo ni migración adicional.

**Motivo**: `storyKey` necesita un índice real porque se consulta con `WHERE
storyKey = ? ORDER BY publishedAt` sobre potencialmente miles de posts — un campo
JSON no indexable no serviría ahí. El antecedente de "En contexto" es sólo para
mostrar 1-2 notas relacionadas en la UI, no se consulta por ese campo desde SQL, así
que reusar `metadata` (ya presente, ya nullable, ya sin impacto en notas viejas) es
la solución más simple que cumple la Parte 41 ("preferir la solución más simple").

**Alternativas rechazadas**: tabla `Story` completa + tabla `PostRelation` (Parte
41 lo permite, pero es arquitectura de más para lo que hace falta hoy — no hay
necesidad de metadata de historia más allá de agrupar por `storyKey`); una segunda
columna JSON dedicada a `archiveContext` (redundante con `metadata`, que ya cumple
la misma función sin nueva migración).

**Consecuencias**: `metadata.archiveContext` es JSON libre sin validación de schema
en el lado de lectura — `components/news/ArchiveContextNote.tsx` lo parsea de forma
defensiva (`parseArchiveContext`), tolerando forma inesperada sin romper el render.

**Revisar nuevamente cuando**: se necesite consultar por contenido de
`archiveContext` desde SQL (ej. reportes), momento en que sí justificaría una tabla
propia.

---

### 2026-09-10 — HTML_INDEX por sección en vez de sitemap para `argentina.gob.ar`

**Decisión**: para las 10 fuentes nacionales bajo `www.argentina.gob.ar`
(Gendarmería, PFA, Vialidad Nacional, Salud Nación, Educación Nación, ARCA, SENASA,
Energía Nación, Prefectura, Seguridad Nación), usar HTML_INDEX por sección en vez
de sitemap, pese a que el orden de preferencia genérico de la Parte 21 pone sitemap
por encima de HTML index.

**Motivo**: se confirmó con un fetch real que `sitemap.xml` de ese dominio es un
índice genérico de **todo el portal** (miles de URLs de trámites, ministerios y
contenido histórico desde 2017 mezclados), sin forma barata de filtrar sólo la
sección de noticias de un organismo. El índice HTML por sección
(`/gendarmeria/noticias`, etc.) da exactamente lo que hace falta con un solo
request por sección.

**Alternativas rechazadas**: descargar y filtrar el sitemap completo del portal
(mucho más pesado y lento por sección que un solo HTML index, sin ninguna ventaja
de datos).

**Consecuencias**: el adapter genérico `sources/strategies/html_index.py` es una
heurística (anchors con texto largo, mismo host, path con ≥2 segmentos, fecha
opcional del contenedor cercano) — no un scraper a medida por sitio, así que puede
devolver `published_at` vacío para algunos ítems o requerir ajuste si el sitio
cambia de plantilla. Se acepta ese costo de precisión a cambio de mantenibilidad
(Parte 21: preferir lo simple/mantenible).

**Revisar nuevamente cuando**: `source_metrics` muestre `parse_failures` altos o
`items_new` en cero sostenido para alguna de estas fuentes.

---

### 2026-09-10 — Corrección: no mandar `authorName` fijo por categoría

**Decisión**: eliminar `pipeline/node_webapp/publisher.py::_CATEGORY_AUTHORS`
(mapeaba categoría → `"Redacción Política"`, `"Redacción Deportes"`, etc.) y dejar
de mandar `authorName` en el payload cuando no hay autor explícito, para que el CMS
resuelva su propia política editorial actual (Fernando Nahim Mora,
`lib/post-mutations.ts::resolveAuthor`).

**Motivo**: hallazgo de la auditoría inicial de esta etapa —
`_CATEGORY_AUTHORS` contradecía directamente la Parte 61 del plan de contexto
editorial, que pide explícitamente mantener la política real del CMS y no
reintroducir bylines tipo "Redacción X". El CMS ya tenía el fallback correcto
implementado (commit previo "Consolidar autoría: Fernando Nahim Mora firma real de
todas las notas" en el repo `LaVozRiojana`); el autopublicador lo estaba
sobrescribiendo en cada publicación sin que nadie lo pidiera así.

**Alternativas rechazadas**: mandar `authorName: "Fernando Nahim Mora"` explícito
desde el autopublicador (duplicaría la política editorial en dos repos; si el CMS
cambia de responsable editorial en el futuro, el autopublicador quedaría
desactualizado sin que nadie lo note).

**Consecuencias**: las notas publicadas a partir de este cambio muestran el autor
real (Fernando Nahim Mora) en vez de un nombre de sección genérico. No afecta notas
ya publicadas (no se hizo backfill de autoría histórica, fuera de alcance de esta
etapa).

**Revisar nuevamente cuando**: el CMS cambie su política de autoría por defecto —
en ese caso, esta ausencia deliberada de `authorName` seguiría siendo correcta (el
autopublicador seguiría delegando en el CMS), no haría falta tocar nada acá.

---

### 2026-09-10 — Fuentes sin estrategia confirmada quedan deshabilitadas, nunca adivinadas

**Decisión**: `policia_larioja`, `salud_larioja`, `secretaria_justicia_larioja`,
`anses`, `indec`, `smn_alerts` y `boletin_oficial_larioja` quedan sembradas en
`config/official_sources.json` con `enabled=false` y una razón documentada en
`notes`, en vez de forzar una estrategia sin evidencia real de que funciona.

**Motivo**: un relevamiento técnico real (fetch en vivo, no inferencia) mostró que
estas fuentes no tienen un mecanismo de descubrimiento confirmado hoy: sin
alternativa a Facebook, sitio caído, HTML sin listado real, contenido cargado por
JS sin endpoint visible, o dominio sin provenance oficial confirmada. Inventar una
estrategia sin confirmarla arriesgaría publicar con datos de un parser roto o de
una fuente ilegítima. Ver `docs/OFFICIAL_SOURCES.md` para el detalle por fuente.

**Alternativas rechazadas**: implementar un adapter "mejor esfuerzo" para cada una
igual (rechazado explícitamente por el plan: "no inventar, comprobar"; y por el
criterio de decisión general de este proyecto de preferir no perder/corromper datos
antes que sofisticación).

**Consecuencias**: quedan sin cobertura automática algunas fuentes de prioridad
HIGH/CRITICAL del plan (notablemente ANSES e INDEC, relevantes para economía). El
`SourceSelector` simplemente no las selecciona mientras estén deshabilitadas.

**Revisar nuevamente cuando**: alguien confirme manualmente (o con un fetch real
con headers de navegador, no sólo el usado en este relevamiento) un mecanismo
estable para alguna de estas fuentes.

### 2026-10-01 — Reset de cola social por operador y corte durable del bootstrap

**Contexto**: el bucle `LVR-085` dejó 1.724 pendientes de Facebook con más de 48 h y
50 promociones manuales de Instagram de julio/agosto drenándose de a 3 por corrida.
`queue-cutover --keep-latest` también archiva la cola Web, que no estaba afectada, y
`noticias_meta.json` lo usan además la selección del lote Web y el router editorial.

**Decisión**: `queue-cutover --social-reset` sólo modifica
`noticias_sociales_pendientes.json`: estados no terminales a `excluded`
(`operator_social_reset`), `processing` a `dead_letter`, sin tocar `completed`,
`expired` ni `dead_letter`. Registra un evento resumen por plataforma (no miles con
payload, que desplazarían historial por la retención del journal); el estado
completo queda en el backup previo. `SOCIAL_BOOTSTRAP_NOT_BEFORE_TS` (vacío =
apagado) impide reencolar noticias o promociones manuales anteriores al corte. Una
exclusión `operator_*` nunca se revierte sola.

**Revisar nuevamente cuando**: se quiera republicar a mano algo anterior al corte
(hoy requiere una decisión explícita y una herramienta propia).

### 2026-10-01 — Caption de redes desde la versión web, OG en dos columnas y KPIs

- **Caption (LVR-IMPROVEMENT-0001)**: al publicar en la web se guarda
  `web_editorial` (título, bajada, lead, `social_*`, hasta 4 puntos clave) en
  `noticias_meta.json` y la cola social, sólo para notas nuevas (sin migración: el
  campo es opcional y se conserva en `META_FIELDS`). Con
  `IG_CAPTION_FROM_WEB_ENABLED=true` el caption de IG/FB se arma con esos datos de
  forma determinística —sin llamadas extra a IA— y cae al caption anterior si
  faltan. Producción lo activa desde el script de arranque.
- **OG (LVR-IMPROVEMENT-0003)**: `FacebookOgCard` pasa a dos columnas (foto a alto
  completo con `cover` centrado, sin recorte inteligente; titular a la derecha). El
  titular es `titulo_instagram` (ya generado, se conserva en la cola web), la OG
  parte de la imagen original y no de la WEBP recomprimida, JPEG 95 sin
  submuestreo. Sin flag, por decisión del operador. El reescalado no se
  implementó: las fuentes publican fotos de 640–1.052 px en origen y un
  reescalado con IA requiere un binario externo y GPU (sólo Intel UHD 630).
- **KPIs (LVR-NOTE-0001)**: `meta/ig_insights.py` guarda alcance/interacciones por
  publicación (`ig_media_insights.json`, 120 días) y una lectura diaria de
  seguidores IG/FB (`kpi_daily.json`, 400 días; 2 llamadas por día). `cli.py kpis`
  resume por semana. Medir nunca cambia el resultado de la etapa.

### 2026-10-01 — Notas con video: sólo Reel en Instagram; videos de X como Reel

- **Instagram**: una nota de paparazzi con video ya no publica carrusel
  portada+video seguido de un reel aparte (dos publicaciones de la misma nota).
  `meta/run_ig.py::_publish_paparazzi` publica un único Reel
  (`utils/paparazzi_reels.py::publish_paparazzi_reel_as_instagram_post`, mismo
  motor EditorialReel). Sin video utilizable, imagen sola. La evidencia queda en
  `paparazzi_reels_posted.json` e `ig_posted.json`. Facebook no cambia: video post
  + reel (este último detrás de `PAPARAZZI_REEL_ENABLED`).
- **Videos de X**: el backend de HolaSalta anota en
  `C:/sources/x_video_sources.json` (sólo lectura para LVR) los links que manda a
  procesar. La etapa `meta/run_x_videos.py` (canal instagram del supervisor) toma
  `job_id` nuevos, deduplica también por id del post, omite los de más de
  `X_VIDEO_MAX_AGE_HOURS` (24) y procesa hasta `X_VIDEO_MAX_PER_CYCLE` (2): texto
  del post vía yt-dlp, caption con el mismo generador (una llamada a IA, sección fija
  `X_VIDEO_DEFAULT_SECTION`), reel con `render_reel_item` y publicación sólo como
  Reel en IG y FB según el plan de despliegue. Estado propio en
  `data/x_video_reels.json` (pending/processing/completed/skipped/dead_letter); un
  `processing` heredado pasa a `dead_letter` sin reintento ciego; 3 intentos máximo;
  comparte con el resto sólo el backoff de rate limit de Meta.
  `X_VIDEO_REELS_ENABLED` apagado por defecto, activo en el script de producción.

### 2026-10-04 — Calidad de Instagram guiada por alcance real

**Evidencia**: 116 publicaciones con insights (`ig_media_insights.json`): Reels
mediana 596 cuentas alcanzadas contra 38 de las imágenes estáticas; por franja,
00–06 h entre 15 y 21 contra 187–253 entre 15 y 21 h. Con 8 posts por ciclo y 24
ciclos, la cuenta alcanzó el tope diario de Instagram (KNOWN_ISSUES 91).

**Decisión**:
- Caption desde la web (sigue detrás de `IG_CAPTION_FROM_WEB_ENABLED`): título
  social + lead en oraciones completas + pregunta + cierre a la nota + hashtags; los
  chips web no se listan (KNOWN_ISSUES 89). `web_editorial.source_fallback` es un
  campo opcional y aditivo: los registros previos no lo tienen y se tratan como
  `false`, por eso no requiere migración.
- `IG_STATIC_QUIET_HOURS` ("0-7"; vacío = apagado, comportamiento previo): en esa
  franja las imágenes estáticas no se toman de la cola (sin `claim`) y quedan para
  el primer ciclo fuera de horario; Reels y videos no cambian. Si todo lo
  seleccionado se difiere, la etapa es `no_work`, no `degraded`.
  El perfil de producción (`scripts/start_24x7_production.ps1`) lo activa con
  `0-7` por decisión del operador (2026-10-06).
- No se cambia todavía el formato estático a video: es el cambio de mayor impacto
  según los datos, pero toca render, costo y tiempos de ciclo; queda como propuesta.

**Revisar nuevamente cuando**: haya dos semanas de insights con la franja activa
(comparar alcance mediano de estáticas antes/después con `cli.py kpis`).

### 2026-10-15 — Page Token directo y cache de token atada al token de origen

**Contexto**: tras invalidarse la sesión de Meta (`KNOWN_ISSUES` 92) el operador
generó un Page Token. El gestor sólo sabía canjear user tokens y reusaba una cache
derivada del token anterior.

**Decisión**: `fb_token_cache.json` agrega el campo opcional `source_fingerprint`
(SHA-256 del token configurado). Una cache sin ese campo o con otra huella se
considera vencida y se rederiva: migración perezosa e idempotente, sin backup
especial porque la cache es descartable y se reconstruye desde `.env`. Si el token
configurado ya es el Page Token de `FB_PAGE_ID` (`/me` devuelve la página) se usa
directo; `FB_ALLOW_DIRECT_TOKEN_FALLBACK` sigue apagado y sólo cubre errores de red.
Un 190/401 de publicación invalida la cache. El preflight acepta como evidencia de
permisos los `scopes` de `debug_token` cuando `/me/permissions` no existe.

**Revisar nuevamente cuando**: se migre a un System User token sin vencimiento.

### 2026-10-15 — Reels automáticos: sólo plantilla Remotion y puntaje editorial con IA

**Contexto**: el operador vio reels con dos plantillas distintas (`KNOWN_ISSUES` 93)
y que se publicaba como Reel todo video que entraba: todas las notas de paparazzi
con video (5–14 por día) y todos los videos de X del backend de HolaSalta (hasta 16
por día).

**Decisión del operador**: (1) reintentar Remotion y, si igual falla, no publicar el
reel con la plantilla clásica; (2) filtrar con un puntaje editorial de IA.

- `utils/reel_editorial_score.py::score_reel_candidate` (una llamada a Gemini por
  video, mismo cliente/reintentos que los captions) devuelve 0–100 y un motivo.
  `REEL_EDITORIAL_SCORE_ENABLED` (default apagado) y `REEL_EDITORIAL_MIN_SCORE`
  (default 60; producción 70). Aplica antes del render en los tres flujos
  automáticos: videos de X, Reel de Instagram de notas de paparazzi y Reel adicional
  (`publish_paparazzi_reel`).
- X: rechazado ⇒ `skipped` / `editorial_score_below_threshold` con
  `editorial_score` y `editorial_reason`, terminal; su URL queda bloqueada para el
  ingest. IA no disponible ⇒ reintento (`editorial_score_unavailable`, 3 intentos).
  Un descarte no cuenta como trabajo fallido de la etapa.
- Paparazzi: rechazado o IA no disponible ⇒ la nota se publica como imagen, sin reel.
- Calibración con los 16 últimos reels publicados (sólo títulos): el prompt inicial
  rechazaba 7/8 de paparazzi por "falta de relación con La Rioja"; se agregó que en
  espectáculos/deportes nacionales pese la popularidad nacional. Con umbral 60
  pasaban 14/16, con 70 pasan 10/16 (se caen p. ej. BTS en Chile, una infidelidad
  de farándula). Producción usa 70.
- El prompt prohíbe inventar datos, cifras, armas, personas o hechos.

**Revisar nuevamente cuando**: haya dos semanas de `reel_editorial_score.log`
para comparar alcance de reels aprobados vs. el período anterior y ajustar el umbral.

### 2026-10-16 — Puntaje editorial sólo para videos de X

**Contexto**: tras revisar el criterio, el operador pidió no puntuar las notas de
paparazzi con video.

**Decisión del operador**: el puntaje (`score_reel_candidate`) aplica sólo a
`meta/run_x_videos.py`. Se retiró de `publish_paparazzi_reel_as_instagram_post` y
de `publish_paparazzi_reel`: toda nota de paparazzi con video vuelve a publicar su
reel (siempre con `EditorialReel`; si Remotion falla, sale como imagen). Reemplaza
la parte "Paparazzi" de la entrada del 2026-10-15.

### 2026-10-16 — Criterio editorial del lote: qué se publica y dónde

**Contexto**: `KNOWN_ISSUES` 94. El lote común (Web = Facebook = Instagram) sólo
ordenaba; se publicaba casi todo lo que entraba.

**Decisión del operador** (flags apagados por defecto; producción los activa en
`scripts/start_24x7_production.ps1`):

- **Paparazzi con video ⇒ sólo el Reel** (`PAPARAZZI_VIDEO_ONLY_ENABLED`): la nota
  no entra al lote (sin artículo Web, sin link en Facebook, sin imagen en
  Instagram). `meta/run_paparazzi_videos.py` la publica como Reel EditorialReel en
  IG y FB, con estado propio `data/paparazzi_video_jobs.json`, hasta
  `PAPARAZZI_VIDEO_MAX_PER_CYCLE` (2) por ciclo, sólo notas posteriores al corte
  social y de menos de `PAPARAZZI_VIDEO_MAX_AGE_HOURS` (24). Render fallido ⇒
  reintento (3) y dead-letter; nunca imagen. Comparte el dedup de
  `paparazzi_reels_posted.json`. Semana al 15/10: 48 notas.
- **Paparazzi sin video ⇒ relevancia ≥ 6/10** (`PUBLISH_PAPARAZZI_MIN_SCORE`).
  Semana al 15/10: pasan 55 de 69.
- **Falla de IA en la relevancia ⇒ sin puntaje** (antes 10): paparazzi sin puntaje
  pasa pero al final de la fila; internacional sin puntaje no entra.
- **Internacionales ⇒ balde propio de alto impacto**
  (`PUBLISH_INTERNATIONAL_BUCKET_ENABLED`): `score_international_impact` (Gemini,
  0–10, calculado en la reescritura) ≥ `PUBLISH_INTERNATIONAL_MIN_SCORE` (8), hasta
  `PUBLISH_INTERNATIONAL_MAX_PER_RUN` (1) por ciclo, sin usar cupo local.
  Calibración con las 22 de la semana: pasan 13 (Papa, Malvinas, Rusia-Ucrania,
  aluvión en Chile, Lula, Ormuz); quedan afuera curiosidades y desastres lejanos.
- **Instagram más selectivo que la Web; Facebook igual** (lleva tráfico a la Web):
  locales sólo último momento + `IG_LOCAL_CATEGORIES` (policiales, sociedad) y
  `IG_LOCAL_DAILY_MAX` (12) por día local, contado sobre `ig_posted.json`. Lo que
  excede el tope queda `excluded` con motivo `policy_ig_local_daily_cap`, que el
  bootstrap no reactiva (pasarlo al día siguiente publicaría noticias viejas).
  Promociones manuales no cuentan para el tope. Datos: alcance mediano local
  38–120 cuentas vs 1.240 de espectáculos; semana al 15/10: 9–17 candidatas por día.
- **Deportes sigue excluido** del lote local por decisión del operador.
- Lo que no entra queda en las colas hasta su TTL, como ya pasaba con deportes.

**Revisar nuevamente cuando**: haya dos semanas de `ig_media_insights.json` con las
reglas activas, para comparar alcance por publicación y ajustar categorías/tope.

### 2026-10-16 — Paparazzi completo en la Web, Infobae con video sólo Reel, videos sin puntaje ni cupo

**Contexto**: revisión del operador sobre la entrada anterior.

**Decisión del operador** (reemplaza las partes de paparazzi de la entrada anterior
y la del puntaje de X):

- **Web publica todas las notas de paparazzi** (`PUBLISH_PAPARAZZI_WEB_ALL`), sin
  cupo, con video o con relevancia baja incluidas. El cupo
  `PUBLISH_PAPARAZZI_MAX_PER_RUN` queda sólo para redes. Las que no van a redes
  quedan marcadas en el lote con `social_skip_reason` (`policy_video_reel_only`,
  `policy_paparazzi_low_relevance`, `policy_paparazzi_social_cap`) y
  `run_fb`/`run_ig` no las encolan.
- **En redes, paparazzi con video sigue siendo sólo el Reel** y paparazzi sin
  video sigue necesitando relevancia ≥ 6.
- **Infobae Policiales conectado** (`KNOWN_ISSUES` 95, opción A): con video ⇒ sólo
  Reel EditorialReel en redes (`INFOBAE_VIDEO_ONLY_ENABLED`, misma etapa
  `meta/run_paparazzi_videos.py`) y artículo Web sin cupo, marcado
  `policy_video_reel_only`; sin video ⇒ nota normal en su balde. El video fuente se recorta a 90 s como cualquier Reel.
- **Todos los videos se publican, sin valoración y sin ocupar cupo**: puntaje
  editorial apagado también para X (`REEL_EDITORIAL_SCORE_ENABLED=false`);
  `X_VIDEO_MAX_PER_CYCLE=0` y `PAPARAZZI_VIDEO_MAX_PER_CYCLE=0` significan sin
  tope por ciclo. Cada etapa de video corta por tiempo
  (`VIDEO_STAGE_TIME_BUDGET_SECONDS`, 480 s: un Reel tarda hasta ~7 min y el timeout
  de la etapa es 1200 s; con 900 s el 16/10 se cortó un Reel a mitad de subida) y
  deja el resto pendiente para el ciclo siguiente. Los Reels no cuentan en
  `IG_MAX_PER_RUN`, `PUBLISH_MAX_PER_RUN` ni `IG_LOCAL_DAILY_MAX`.

### 2026-10-17 — Localidad/bajada de Gemini sólo para notas que renderizan la card de IG

**Contexto**: el operador pidió bajar el gasto de Gemini desde el próximo ciclo.
Mediciones (logs y `ai_call_metrics`, 01–17/10): el modelo
(`gemini-3.1-flash-lite`) y el volumen diario no cambiaron; no hay más reintentos.
Cada nota reescrita hace ~5 llamadas: título, clasificación, caption, localidad/bajada
y redacción web (1,56 en promedio con revisiones), más relevancia de paparazzi e
impacto internacional cuando aplica. Instagram publica ~25–50 estáticas de ~50–100
notas reescritas por día, pero la localidad/bajada (que sólo usa la card estática de
IG, `AutomaticInstagramCard`) se pedía para todas.

**Decisión**: `LOCALITY_DECK_LAZY_ENABLED` (default `false`, activado en
`scripts/start_24x7_production.ps1` y en el `.env` del host). Con el flag, la
reescritura marca `locality_deck_deferred` (persistido en `META_FIELDS`) y
`meta/ig_client.py::_prepare_image` llama a
`openIA/caption_generator.py::ensure_locality_and_deck` justo antes de renderizar.
La cola social no guarda los párrafos: el contexto es `excerpt` + `texto_instagram`
(o los párrafos, si la nota viene del almacén de candidatas). Un fallo deja la card
sin bajada, igual que el fallback anterior; nunca bloquea la publicación. Lo
generado no se persiste: un reintento de la misma nota vuelve a pedirlo.

**Descartado**:

- Diferir el caption: `titulo_instagram` es el título del artículo web
  (`build_web_item`) y el CTA alimenta el caption desde la web; Facebook también lo
  usa.
- Filtrar por ruta `candidate`: Instagram ya no se decide por ruta sino por
  `selected_for_publish`.
- Cortar la revisión editorial ante `revision_no_material_change`: desde el 01/10
  habría ahorrado 16 de 1352 llamadas (~1 %) y, en 18 de los 21 casos, un intento
  posterior salió bien; el corte los habría degradado a fallback. Las primeras
  revisiones se deben a warnings factuales (`invented_proper_noun`,
  `invented_number`), que no se relajan.

**Revertir**: `LOCALITY_DECK_LAZY_ENABLED=false` (o quitar la línea del script).
Las notas ya marcadas siguen completándose al renderizar.

### 2026-10-17 — Activación de Visual System V2 en Reel, card de IG y OG

**Contexto**: V2 se evaluó contra V1 en la galería y el artifact de comparación
(Reel policial, sin hook de cifra). El responsable editorial lo aprobó y autorizó
el despliegue.

**Decisión**: selector `utils/visual_version.py` cableado en los tres call sites
de render; `VISUAL_STYLE_VERSION=v2` en el script de arranque y el `.env` del
host. El código mantiene `v1` como default y las composiciones V1 intactas.

**Descartado**: reemplazar las composiciones V1 (impide el rollback por variable);
activar sólo un canal (la identidad debe coincidir entre Reel, post y link).

**Rollback**: `VISUAL_STYLE_VERSION=v1` (script y `.env`), borrar
`remotion/.render-cache` y reiniciar supervisor y UI manual.

### 2026-10-18 — Revisión V2: Reel sin hook, portadas propias, post más completo y guardia de ubicación

**Contexto**: tras el primer día de V2 en producción, el responsable editorial
pidió: (1) no referenciar La Rioja en hechos ajenos (Reel de X "El bebé
riojano…", fuente de una cuenta extranjera); (2) eliminar el titular que se
muestra, se borra y vuelve a mostrarse, la animación partida y el fondo vacío
del Reel; (3) portadas compatibles con 9:16 y el recorte 4:5 del feed; (4) posts
menos "plantilla".

**Decisión**:
- Pauta del caption: regla explícita de ubicación y "impacto para La Rioja sólo
  si ocurre en La Rioja". Control determinístico
  (`invented_riojan_reference`): términos riojanos en la salida que no están en
  la fuente → reintento con corrección; si persiste, fallback al texto de la
  fuente (`caption_fallback_reason=riojan_reference_invented`). Hashtags
  riojanos sólo con vínculo verificable (`detect_riojan_link`, localidad o medio
  riojano).
- Reel: composición estable desde el cuadro 0 (ver
  `docs/design/VISUAL_SYSTEM_V2.md` §3). Portada `ReelCoverV2` como
  `cover_url` y miniatura de Facebook best-effort, detrás de flags.
- Post: formato "portada" (§4).

**Descartado**: mantener el hook con una animación corregida (el pedido es no
repetir el titular); generar la bajada del Reel con otra llamada a IA (se usa la
primera oración del caption ya publicado); usar `thumb_offset` como portada (no
controla qué queda dentro del 4:5).

**Rollback**: `REEL_COVER_ENABLED=false` / `REEL_COVER_FACEBOOK_ENABLED=false`
quitan las portadas; `VISUAL_STYLE_VERSION=v1` vuelve todo a V1. La guardia de
ubicación no tiene flag: es una corrección factual.

### 2026-10-18 — Formatos sociales, fuentes de servicio y reporte por correo

**Contexto**: el responsable del medio aprobó (con correcciones sobre una
maqueta con datos reales) historias en Instagram y Facebook, contenido de
servicio para La Rioja, el carrusel de las 8, un Reel semanal rediseñado,
seguimiento de noticias, respuestas a preguntas y un reporte cada 3 días,
pidiendo no aumentar el costo de Gemini. Descartó Threads, Telegram,
subtítulos, TikTok, YouTube, X, WhatsApp y Bluesky. Ver
`docs/SOCIAL_FORMATS.md`.

**Decisión**:
- Historias sólo de publicaciones de Instagram ya hechas, con la pieza tal
  cual salió (la API no permite adjuntar el post); la misma imagen en
  Facebook (`/photo_stories`). Cupo propio (20/día, 6/ciclo).
- Sin IA en historias, carrusel, resumen semanal y seguimiento: todo sale de
  fuentes verificables. IA sólo en respuestas (Flash-Lite, tope 15/día) y en
  el resumen del reporte (1 llamada cada 3 días).
- Seguimiento: comentario en el post de Instagram (no se puede editar su
  texto por API) y edición del texto del post de Facebook.
- Respuestas: primera semana en modo sugerencia.
- Fuentes: datos abiertos del SMN, dolarapi, calendario oficial de feriados;
  cortes y rutas desde notas propias. `gobierno_larioja` y `hacienda_larioja`
  pasan a APIs JSON; `smn_news` se deshabilita.
- Reporte y vigilante como tareas programadas propias, fuera del supervisor
  (si el supervisor se cae, el vigilante igual avisa).

**Descartado**: compartir el post con sticker (no existe en la API); usar la
OG del sitio como foto (ya trae el titular); deducir cortes de los sitios de
EDELaR/Aguas Riojanas (no publican listados); responder en policiales,
política o espectáculos.

**Rollback**: interruptores por formato en
`scripts/start_24x7_production.ps1`; `schtasks /delete` para las tareas.

## 2026-10-22 — Ventana de 72 h para el dedup de Instagram por título

**Contexto**: el dedup por similitud de título contra `ig_posted.json` no tenía
ventana. Temas recurrentes (cortes de luz, fechas deportivas) quedaban bloqueados
semanas después (KNOWN_ISSUES #99, `LVR-BUG-0006`). El operador autorizó corregir y
activar el 22/10.

**Decisión**: `IG_POSTED_DEDUP_WINDOW_HOURS=72` en producción; default del código
`0` (sin ventana). La coincidencia exacta por clave/URL sigue sin ventana. Sin
cambios de forma en el JSON: se usa el `posted_at` ya existente.

**Rollback**: `IG_POSTED_DEDUP_WINDOW_HOURS=0` en el script de arranque.

## 2026-10-22 — Tope de locales en Instagram a 30 e interior como relleno

**Contexto**: el operador vio policiales locales relevantes en Web y Facebook que no
llegaban a Instagram. Con `IG_LOCAL_DAILY_MAX=12` el tope se agotaba todos los días:
33, 34 y 42 exclusiones `policy_ig_local_daily_cap` el 19, 20 y 21/10 (p. ej. la
muerte del joven de Sanagasta el 22/10). Volumen local de la semana al 22/10: ~9
policiales, ~2 sociedad y ~4 interior por día.

**Decisión del operador**:

- `IG_LOCAL_DAILY_MAX=30` (antes 12).
- `IG_LOCAL_FILL_CATEGORIES=interior`: categorías locales de relleno. Entran a
  Instagram sólo con el cupo del ciclo (`IG_MAX_PER_RUN`) que no usó el resto del
  lote: `run_ig` arma primero el lote sin relleno y completa con relleno si sobra
  lugar. Cuentan para `IG_LOCAL_DAILY_MAX` y, por orden, después de lo principal.
  Default del código: vacío (sin relleno, comportamiento anterior).
- Facebook y Web sin cambios.

**Rollback**: `IG_LOCAL_DAILY_MAX=12` y `IG_LOCAL_FILL_CATEGORIES=""` en
`scripts/start_24x7_production.ps1`.

## 2026-10-22 — Fénix 95.1 como tercer medio local

**Contexto**: el operador pidió evaluar fenix951.com.ar. Contra lo scrapeado de
Tiempo Popular y Nueva Rioja el 22/10, Fénix tenía policiales riojanas propias que
no estaban en ninguno de los dos (incendio cerca de la UNLaR, muerte por
quemaduras en Villa Castelli, choque de motos en Gardel y Capitán Giachino,
detenido en Catamarca buscado por la Justicia riojana). Las coincidencias reales
eran casi todas nacionales.

**Decisión del operador**: sumar `main_fenix.py` (sección Locales,
`categoria.php?id=1`) con `SCRAPER_FENIX_ENABLED`, apagado por defecto y activo en
`scripts/start_24x7_production.ps1`. Fuente `fenix_locales`, sección `locales`.

- "Locales" de Fénix mezcla entrevistas de temas nacionales: entra sólo lo que
  nombra una localidad o institución riojana (`RIOJAN_LOCALITY_TERMS` más
  `FENIX_RIOJAN_TERMS`) en título, copete o cuerpo. La línea de fecha
  ("… | La Rioja, Argentina | Fenix Multiplataforma") y los copetes de los menús
  no cuentan. En la muestra del 22/10: 6 de 10 entran; Chaco, Córdoba, Diputados y
  vivienda quedan afuera.
- Al pasar ese filtro, se trata como medio riojano en hashtags, contexto editorial,
  carrusel e historias (igual que Tiempo Popular y Nueva Rioja).
- Las repetidas con los otros medios las frena el dedup por título existente.

**Limitaciones**: cuerpos cortos (300–2.000 caracteres); sin RSS ni metadatos
`og` salvo la imagen; el listado trae ~10 notas, así que depende de la frecuencia
del ciclo.

**Rollback**: `SCRAPER_FENIX_ENABLED = "0"` en el script de arranque.

## 2026-10-22 — Reel en Instagram para locales con YouTube incrustado

**Contexto**: relevamiento del 22/10 sobre 181 notas actuales: 8 de Tiempo Popular
traen YouTube en el cuerpo (todas del canal Medios Provincia: recortes de 3–13 min
de entrevistas de sus programas en vivo), 2 de Nueva Rioja (ninguna local) y 0 de
Fénix. En policiales, 1 de 55. Son entrevistas en estudio, horizontales y con la
marca del canal, no imágenes del hecho. El operador decidió igual publicarlas como
Reel y priorizarlas en Instagram, para policiales e interior.

**Decisión del operador**:

- Los scrapers locales guardan `video_embed_url` (YouTube, primer iframe del cuerpo)
  y `video_embed_author` (canal, vía oEmbed). Campos nuevos y opcionales en las
  colas; no se usa `video_url` para no cambiar lo que recibe la Web.
- `LOCAL_VIDEO_REEL_ENABLED` + `LOCAL_VIDEO_REEL_CATEGORIES=policiales,interior`:
  la nota local seleccionada con video entra como job de
  `paparazzi_video_jobs.json` con `reel_channels=["instagram"]`. Facebook mantiene
  su post con link a la Web. Como todo Reel, no cuenta para `IG_MAX_PER_RUN` ni
  `IG_LOCAL_DAILY_MAX`.
- `run_ig` corre antes que la etapa de Reels: no encola la imagen mientras se
  espere el Reel (`local_reel_expected`) y la retoma si el job queda en
  `dead_letter` o `expired`. El dedup de Instagram por clave sigue evitando el
  doble posteo.
- Crédito: "Video: <canal>" en pantalla y "🎥 Video: <canal>" al final del caption.
- `yt-dlp` sumó `bv*[ext=mp4][height<=1080]+ba[ext=m4a]` y
  `--merge-output-format mp4`: YouTube ya no ofrece MP4 con audio y video juntos
  (el selector anterior fallaba con "Requested format is not available"). El
  primer formato no cambia, así que X y el resto siguen igual.

**QA visual**: Reel real de Sanagasta renderizado en local (sin R2 ni publicación):
1080×1920, 90 s, 20,5 MB, ~3 min de render. Los primeros ~20 s son la cortina del
programa (toma de la ciudad) antes de la entrevista.

**Riesgos**: contenido de un tercero con su marca en pantalla; recorte desde el
inicio del clip; bajo volumen esperado (≈1–3 por semana en policiales/interior).

**Rollback**: `LOCAL_VIDEO_REEL_ENABLED = "false"` en el script de arranque.

## 2026-10-22 — MPF y Función Judicial a redes; placas de Hacienda e INPRES

**Contexto**: relevamiento de fuentes oficiales para redes. MPF y Función Judicial
estaban en el Source Registry sólo como contexto editorial. Hacienda publica el
cronograma de pagos a estatales; INPRES, los sismos sentidos.

**Decisión del operador**:

- **MPF y Función Judicial** entran como policiales automáticas
  (`main_judiciales.py`, `SCRAPER_JUDICIALES_ENABLED`). La información es oficial
  y verificada: no se suaviza, pero tampoco se publica el comunicado crudo.
  Requisitos: puntaje alto y nada repetido. Una sola llamada a Gemini antes de la
  reescritura devuelve puntaje 0–10 y "mismo caso" contra hasta 80 títulos
  locales encolados en 72 h (sin deportes, espectáculos ni cultura). Pasa con
  `JUDICIAL_MIN_SCORE` (7); sin respuesta se reintenta (`fail` retryable).
  `JUDICIAL_RULES` en título, nota Web y caption: estado procesal exacto, sin
  condicionales que la fuente no usa, sin agregar datos que identifiquen a la
  víctima y sin datos de víctimas menores.
- QA real del 22/10 (18 notas): institucionales (campamento forense, pasantías,
  congreso, disertación) 1–2 puntos; casos 8–10. Detectó como mismo caso dos ya
  cubiertas por Nueva Rioja y el de violencia de género que publicaron MPF (con
  iniciales) y Función Judicial (con nombre).
- **Placas de servicio** como post (`ServiceCardV2`, 1080×1350) + historia
  (`StoryV2` `payments`/`quake`), formato fijo sin IA: pagos de Hacienda el día
  anterior o la mañana del pago; sismos sentidos en La Rioja con magnitud ≥ 3,0
  (4 de 5 en las 6 semanas previas). La historia de servicio cubre la historia
  automática del post.

**Verificado y descartado**: EDELaR no publica cortes programados (autogestión
detrás de captcha de Cloudflare, sin RSS ni API); Municipalidad de Chilecito sin
sitio oficial que responda. No se suman Municipalidad de La Rioja (web vacía),
Aguas Riojanas (sin avisos), Concejo Deliberante (última nota 28/08), Salud (en
mantenimiento), UNLaR (bloquea lectores) ni buses (directorios fijos).

**Rollback**: `SCRAPER_JUDICIALES_ENABLED = "0"`, `PAYMENT_POSTS_ENABLED = "false"`,
`QUAKE_POSTS_ENABLED = "false"` en el script de arranque.

## 2026-10-23 — Placas de servicio v2 (pagos y sismos)

**Contexto**: las placas del 22/10 repetían la lista de organismos en la imagen
y publicaban sismos sentidos desde 3,0 aunque el epicentro estuviera fuera de la
provincia. El operador fijó reglas de formato para todas las placas de servicio.

**Decisión del operador**:

- Plantilla única para post (1080×1350) e historia (1080×1920): zonas libres de
  250 px arriba y 350 px abajo, etiqueta de estado con color fijo (HOY, MAÑANA,
  ACTUALIZADO, CANCELADO), un solo dato protagonista, pie "Fuente · actualizado
  HH:MM" y un máximo de 25 palabras.
- **Sismos**: sólo con epicentro en La Rioja y magnitud ≥ 4,0, a cualquier hora,
  en post, historia y Facebook. Fuente: listado inmediato de INPRES
  (`sismos.xml`, dice si es automático o revisado) más el detalle (distancias
  a localidades). Si el dato es automático, la placa lo dice; si INPRES lo
  corrige, historia ACTUALIZADO. El caption pregunta "¿Lo sentiste? ¿Desde
  dónde?".
- **Pagos**: historia a las 7 cada día de pago; post en Instagram sólo el primer
  día del cronograma (mismo concepto) y en Facebook todos los días de pago. La
  placa dice "Cobran estatales", la fecha, el concepto y el próximo pago si ya
  está anunciado; la lista de organismos va al texto del post.

**No se puede con estas reglas**: aviso útil desde el Source Registry (sólo
guarda texto libre; extraer qué cambia, para quién y desde cuándo sin IA no es
confiable) y cortes de luz/agua (EDELaR sin vía pública). Las historias de cortes
existentes (desde notas propias) no siempre tienen lugar: queda pendiente decidir
si se apagan o se filtran.

**Rollback**: `PAYMENT_POSTS_ENABLED = "false"` / `QUAKE_POSTS_ENABLED = "false"`
en el script de arranque; volver al commit `948065d` restaura las placas v1.

## 2026-10-23 — Mismo hecho con IA, alertas sólo del SMN y lugar en la placa

- Contexto: el 23/10 a las 07:33 y 07:34 Instagram publicó "Confirmaron muerte
  cerebral…" y "Murió el joven que había volcado…": cuatro notas de dos fuentes
  sobre el mismo vuelco en Sanagasta. El dedup por título no reconoce el mismo
  hecho con otras palabras, y Sanagasta no estaba en la lista de localidades
  del router (`no_riojan_link_detected`). La alerta por lluvias de la
  cordillera salió como noticia de Fénix: la historia de alerta leía
  `zipopendata.php?dato=alertas`, que viene vacío (nunca hubo una `svc:alert`).
- Decisión: una llamada a Gemini por nota local con candidatas (mismo patrón
  que `assess_judicial`), con ancla verificable para no relacionar hechos
  distintos; actualización en post e historia de IG, edición del post de FB y
  misma `storyKey` en la web. Alertas sólo desde el feed CAP del SMN; las notas
  de otros medios sobre alertas no salen. Hasta dos lugares en la pestaña.
- Evidencia: sobre 24 notas reales de la cola, la evaluación final marcó bien
  la secuencia de Sanagasta (actualización y luego duplicado) y "Detuvieron al
  conductor…" (actualización del choque de Aimogasta); sin ancla, "Murió un
  empresario tras volcar…" dejó de relacionarse con otro vuelco. El feed CAP
  devolvió una alerta amarilla por viento para Vinchina que la fuente anterior
  no veía.
- Rollback: `SAME_EVENT_CHECK_ENABLED=false` y `WEATHER_ALERT_NEWS_SMN_ONLY=false`
  en `scripts/start_24x7_production.ps1`.

## 2026-10-23 — Datos para la web como JSON en R2

- Contexto: la web necesita lo más visto con URL, datos de servicios para armar
  sus widgets, las actualizaciones de notas y los videos de Instagram. El CMS
  sólo tiene `POST/PATCH /api/private/posts`.
- Decisión: documentos JSON públicos en el bucket R2 que ya sirve
  `media.lavozriojana.com` (`feed/v1/`), publicados por una etapa propia al
  final del ciclo. No hace falta tocar el CMS; la web los lee cuando quiere.
  Cada fuente falla por separado y conserva el último dato bueno.
- Límite: "lo más visto" es alcance en Instagram, no visitas de la web (el
  pipeline no tiene esa métrica).
- Rollback: `WEB_FEED_ENABLED=false`; los archivos quedan con su última
  `actualizado`.

## 2026-10-24 — Tope de 100 publicaciones de Instagram y Reels repetidos

- Contexto: Meta permite 100 publicaciones por API cada 24 h y las historias
  cuentan (`content_publishing_limit`: 85/100 el 24/10 a las 13 h). En las 24 h
  previas al corte del 24/10 hubo 96: 44 posts, 28 historias y 24 Reels. Además
  salieron Reels repetidos porque Paparazzi reutiliza el mismo clip en notas
  distintas (p. ej. `nfm0LHYu` en dos notas sobre Gisela Gordillo).
- Decisión: `POST_STORIES_MANUAL` (apagado por defecto) saca de la API de
  Instagram las historias "Nueva publicación" y de Reel; el operador las sube
  a mano sobre el fondo vacío `ManualStoryTemplate` (Remotion), con la
  publicación compartida y el sticker de link a la web, que la API no permite.
  Último momento y servicio siguen automáticos; Facebook no cuenta para el
  tope y sigue igual. El ingreso de Reels descarta una nota cuyo video (URL sin
  query) ya está en un job vivo o en la evidencia publicada.
- Diagnóstico: el backoff de rate limit registra http/code/subcode de Meta
  (tope diario 9/2207042 vs. límite de llamadas 4/32/613); la imagen de
  Instagram distingue `image_render_error` de `r2_upload_error` y registra la
  excepción; la disponibilidad de Remotion se da por buena si el servidor de
  render responde `/health`, sin `npx remotion versions` (60 s bajo carga
  mandaron diez placas OG al diseño de respaldo el 23/10).
- Datos de alcance (10 días): los Reels de Infobae policiales (mediana 1.384)
  rinden más que los posts policiales locales (267): no se recortan.
- Rollback: `POST_STORIES_MANUAL=false`.

## 2026-10-24 — Etiquetas del Gobierno y ubicación en Instagram

- Pedido: si una nota nombra un ministerio, etiquetar en Instagram a la
  cuenta del ministerio y a su responsable, además de mencionarlos con @.
- Decisión: `utils/gov_tags.py` con directorio versionado
  `config/gov_directory.json`. Sólo cuentas confirmadas con Business Discovery
  (el nombre de la cuenta coincide con el titular); las que no respondieron
  (p. ej. Vergara, Scaglioni, Bazán, @jose.delg95) quedan afuera hasta
  verificarlas. Detección determinista, sin IA: notas locales, nunca policiales
  (`GOV_TAGS_EXCLUDED_SECTIONS`), sin ministerios si la nota habla del Gobierno
  nacional, y un nombre propio sólo cuenta si el texto nombra un cargo
  (evita homónimos: "Jerónimo Quintela", presidente de Edelar). Topes:
  `GOV_TAGS_MAX_PER_POST=4`, `GOV_TAGS_DAILY_MAX=20`. Las menciones van sólo
  al caption de Instagram; Facebook no puede etiquetar páginas por API y su
  texto queda sin @. Si Meta rechaza el contenedor por una etiqueta o la
  ubicación, se reintenta una vez sin ellas (el contenedor rechazado no se
  publicó). Simulación sobre 1.500 notas de la cola: 72 con etiqueta.
- Ubicación: `utils/ig_location.py` + `config/ig_locations.json` por el campo
  `locality` de la nota. La búsqueda de lugares de la API está deprecada
  (v8.0): se cargó el `facebook_places_id` (página de lugar de Facebook, lo
  que pide `location_id`) de las 20 localidades, sacado del buscador de lugares
  de instagram.com el 2026-10-25 (entrada "<Localidad>, La Rioja, Argentina"
  con coordenadas en la provincia; el `pk` de `explore/locations` no sirve).
  Sin ID, sin ubicación.
- Flags: `GOV_TAGS_ENABLED`, `IG_LOCATION_ENABLED` (apagados por defecto,
  encendidos en `scripts/start_24x7_production.ps1`). Rollback: `false`.
- Revisión: el directorio se revisa cada mes; Zárate pasa a fiscal general a
  principios de noviembre de 2026.

## 2026-10-25 — Medios Rioja como fuente local

- Contexto: en la competencia rinden las policiales y sucesos hiperlocales de
  Capital (choques con la esquina exacta, allanamientos, incendios). Medios Rioja
  publica ~20 notas por día con ese tipo de cobertura y tiene RSS de WordPress.
- Decisión: `scraping/base_mediosrioja.py` + `main_mediosrioja.py`
  (`SCRAPER_MEDIOSRIOJA_ENABLED`). Se usa la categoría del RSS como vínculo
  riojano (Locales/Departamentales, nunca Nacionales/Internacionales): a
  diferencia de Fénix, el sitio separa lo nacional, y un filtro por palabras
  descartaba notas como "Incendio de pastizales en el barrio Las Talas". QA
  read-only del 25/10: 5 notas locales de 20 del feed, todas con foto.
- Duplicados con Nueva Rioja/Tiempo Popular: los resuelve el control de mismo
  hecho existente (`SAME_EVENT_CHECK_ENABLED`, una llamada a Gemini por nota con
  candidatas), que ya incluye a Medios Rioja como fuente local.
- Rollback: `SCRAPER_MEDIOSRIOJA_ENABLED = "0"` en el script de arranque.

## 2026-10-28 — Historias nativas con stickers por la API privada (instagrapi)

- Contexto: desde el 24/10 el operador sube a mano la historia de cada post
  (publicación compartida + sticker de link) porque la API Graph no admite
  stickers en historias y además esas historias consumían el tope de 100
  publicaciones por 24 h.
- Decisión: etapa propia `meta/run_native_stories.py` con `instagrapi==3.1.0`
  (la versión con las correcciones de stickers múltiples, incidencia #2320),
  dentro del mismo proceso Python (no hace falta un servicio aparte: el
  pipeline ya es Python y la dependencia se importa sólo si la etapa corre).
  Estado propio `data/ig_native_stories.json`; no comparte cupos ni dedup.
- Alternativas descartadas: dibujar los stickers sobre el JPG (no son
  interactivos); `media_share_to_story()` (sólo arma el post compartido).
- Riesgo aceptado con resguardos: es la API privada de la app. Flag apagado,
  dry-run por defecto, cupos bajos, sesión persistente, sin flujo automático
  de challenge y pausa de 24 h ante cualquier control de la plataforma.
- Sin cambios de forma en JSON existentes: estado propio en
  `data/ig_native_stories.json`.
- Rollback: `IG_NATIVE_STORIES_ENABLED=false`.

- Ajuste del mismo día: las historias nativas sólo salen para notas policiales o
  con vínculo riojano (`detect_riojan_link`), reutilizan el post sin contenido
  nuevo y llevan ubicación sólo si el post original la tenía (sin recurrir a la
  tabla de localidades); nunca agregan menciones.
- Prueba real y ajustes (2026-10-28): los stickers de la API son invisibles, así
  que la imagen dibuja post, ubicación y botón bajo cada zona (diseño editorial
  V2, aprobado por el operador). Policiales de cualquier provincia. La ubicación
  se lee del post publicado (un pedido a la app; sin IA), no de un registro
  propio. La imagen se sube sin recodificar (instagrapi la bajaba a calidad 75).

## 2026-10-30 — Plan maestro T01/T02: medición por cohortes y reglas visuales (apagado)

- Contexto: el plan maestro de crecimiento pide comparar piezas a edades
  comparables y corregir encuadre, destacados y legibilidad del V2 sin otro
  motor. `ig_media_insights.json` sólo guardaba el último valor de las 30
  publicaciones más recientes (ninguna medición a 72 h ni 7 d) y el 22 % de las
  fotos horizontales son montajes que el OG recortaba por la costura.
- Decisión: sin base ni cola nuevas. T01 agrega `cohorts` y `growth_render`
  como campos opcionales a los JSON existentes, un inventario de lectura que
  deduplica por `media_id` y `cli.py kpis --growth`. T02 son reglas
  determinísticas (Pillow `ImageChops`, sin dependencias nuevas ni IA) y una
  prop `growth` en las composiciones V2. Detalle: `docs/GROWTH_T01_T02.md`.
- Flags apagados: `GROWTH_METRICS_ENABLED`, `GROWTH_IMAGE_RULES_ENABLED`
  (+ `GROWTH_IMAGE_RULES_WORKFLOWS`, `GROWTH_COHORT_MAX_PER_RUN`).
- Alternativas descartadas: visión con IA para elegir panel (costo por pieza y
  el adaptador no es multimodal); detección de caras (dependencia pesada);
  dashboard nuevo.
- Compatibilidad: `record_media_insights` ahora fusiona el registro (antes lo
  reemplazaba) para no perder campos; los cinco campos de siempre conservan su
  forma. Con el flag apagado el OG es idéntico píxel a píxel y el IG difiere
  ≤ 5/255 por ruido del propio render (lo mismo entre dos corridas del código
  anterior).
- Rollback: los flags en `false`.

## 2026-10-30 — Instagram: el mismo hecho no se repite, más locales riojanas y tope repartido

- Contexto (datos del 23 al 30/10, Graph y `ig_posted.json`): la licencia de
  conducir salió 4 veces en el feed desde 4 medios. Gemini la reconoció como el
  mismo hecho, pero el ancla ("licencias de conducir") no es un nombre ni un
  número y `valid_anchor` la rechazó (53 rechazos así desde el 20/10). En 72 h,
  unas 105 notas locales salieron en Facebook y no en Instagram (política,
  economía, educación, salud, cultura: fuera de `IG_LOCAL_CATEGORIES`). El 29/10
  el tope de 30 se llenó a las 19:37 y el resto de la noche sólo salieron Reels.
  Las historias nativas, de a 2 por ciclo, dejaron 34 de 59 posts sin historia en
  48 h. El tope de Meta iba en 81/100 publicaciones cada 24 h.
- Decisión del operador: ampliar sociedad y sumar las notas de La Rioja.
  - `IG_LOCAL_CATEGORIES=policiales,sociedad,salud,educacion`;
    `IG_LOCAL_FILL_RIOJAN=true`: cualquier nota local con vínculo riojano
    (`detect_riojan_link`) entra como relleno.
  - `IG_LOCAL_DAILY_MAX=40` repartido: a cada hora sólo puede llevar publicada
    la parte proporcional del día activo (7–24 h) + `IG_LOCAL_PACING_SLACK` (4).
    Lo que excede el reparto queda pendiente sin `claim`; con más de
    `IG_LOCAL_PACING_MAX_AGE_HOURS` (6) se descarta para Instagram.
  - `IG_STATIC_QUOTA_CEILING=88`: con `content_publishing_limit` (lectura, no
    consume el tope) en 88 o más, las imágenes esperan y los Reels siguen. Si no
    se puede leer, no frena nada.
  - Mismo hecho sin ancla: `assess_same_event` lo marca `event_related` (la nota
    sigue saliendo en Web y Facebook, nunca se descarta la reescritura). Con
    `SAME_EVENT_SOCIAL_SKIP=instagram`, no se repite en Instagram si la anterior
    (o la anterior de esa, hasta 3 saltos) ya salió ahí
    (`policy_same_event_already_posted`).
  - `IG_NATIVE_STORY_MAX_PER_CYCLE=4` (antes 2; el tope diario sigue en 40).
- Alternativas descartadas: aflojar `valid_anchor` (un falso "mismo hecho"
  descarta la nota también de la Web); carrusel local (más desarrollo, el
  operador eligió posts individuales).
- Fuera de alcance: los Reels de Infobae, paparazzi y X no pasan por el control
  del mismo hecho (Nancy Godoy: 6 Reels y 5 posts en 3 días).
- Rollback: en `scripts/start_24x7_production.ps1`,
  `IG_LOCAL_CATEGORIES=policiales,sociedad`, `IG_LOCAL_FILL_RIOJAN=false`,
  `IG_LOCAL_DAILY_MAX=30`, `IG_LOCAL_PACING_SLACK=0`,
  `IG_STATIC_QUOTA_CEILING=0`, `SAME_EVENT_SOCIAL_SKIP=""`,
  `IG_NATIVE_STORY_MAX_PER_CYCLE=2`; reiniciar el supervisor.

## 2026-10-30 — WhatsApp (canal y grupo) con Baileys e historia "Sumate"

- Pedido del operador: publicar en un canal y un grupo propios, lo más liviano
  posible y sin abrir navegador; el grupo recibe lo mismo que Facebook (los
  Reels como link a la nota con "VIDEO") y el canal las alertas apenas salen;
  una historia para sumarse, 3 veces por semana a las 20.
- Decisión: Baileys 6.7.24 en un proceso Node de una sola corrida
  (`whatsapp/wa.mjs`), invocado por la etapa `meta/run_whatsapp.py`. Sin
  servicio residente, sin Chromium, sin IA. Vinculación por QR publicado como
  artefacto privado (el operador trabaja por SSH). Detalle: `docs/WHATSAPP.md`.
- Alternativas descartadas: API oficial de WhatsApp Business (no publica en
  grupos ni canales); `whatsapp-web.js` (abre Chromium); servicio HTTP
  residente como el de HolaSalta (más piezas para un envío por ciclo).
- Grupos de Facebook: ver la entrada siguiente.
- Rollback: `WHATSAPP_ENABLED=false`, `WA_JOIN_STORY_ENABLED=false`.

## 2026-10-30 — Grupos de Facebook por localidad (navegador con la sesión del operador)

- Pedido del operador, sabiendo el riesgo: compartir automáticamente las notas
  locales en los grupos de su localidad (lo de Chilecito en Chilecito), 1–2
  grupos por ciudad, sin semana de ensayo.
- Decisión: Chrome sin ventana (Playwright 1.58.0) con la sesión importada del
  navegador del operador, publicando como la página; 1 publicación cada 12–25 min
  en un proceso aparte, 1 por grupo por ciclo (pedido del operador; techo de
  seguridad 12 por día), de 9 a 21 h, freno de 48 h ante cualquier aviso. Detalle: `docs/FB_GROUPS.md`.
- Contexto de riesgo: Facebook pidió captcha al iniciar sesión desde esta PC y
  la página tiene un video eliminado el 28/10 (seguridad de menores). Por eso el
  ritmo es bajo y la mayoría de los grupos de Capital no se usan.
- Alternativas descartadas: resolver el captcha (es el control anti-bots);
  publicar como perfil personal; grupos de compra-venta de Capital (las
  noticias se borran o se denuncian).
- Rollback: `FB_GROUPS_ENABLED=false`.

### 2026-10-30 — Noticiero de la Noche: Reel locutado con IA, prueba de 3 noches

**Decisión**: formato fijo diario a las 21 (`docs/NIGHTLY_NEWSCAST.md`):
notas propias del día, policiales primero, hechos del mismo tema agrupados,
guion de Gemini con control factual de cifras/nombres/días contra cada nota,
voz Gemini Pro TTS Orus con ritmo 0.97 y dirección de tonada riojana (elegida por el operador tras escuchar la edición del 30/10), render
`NightlyNewscastV2` con sirena, música y cortinas de Pixabay (licencia libre,
`remotion/public/newscast/CREDITS.md`). Tarea programada propia
(`LaVozRiojana-Noticiero`, 20:30) en vez de una etapa del supervisor, porque
los ciclos no caen a hora fija. Tres noches sólo genera; el operador revisa y
sube a mano; luego `NIGHTLY_NEWSCAST_PUBLISH=true`.
**Motivo**: pedido del responsable del medio; los Reels tienen ~20 veces la
mediana de interacción de los posts de imagen.
**Alternativas rechazadas**: Chirp 3 HD (sin voz es-AR y sin control de
estilo); Gemini Flash TTS (sonó más plano en la edición completa; su cupo es de 100 pedidos por día);
Azure es-AR (no hay clave); ElevenLabs (pago, queda como mejora si la voz no
convence); sonidos sintetizados (menos reales).
**Consecuencias**: una llamada de guion (hasta 3 reintentos), ~10 de control
visual y ~6 de TTS por edición, unos US$0,06; 2 publicaciones de la cuota diaria de Meta cuando se
active. Si el guion no pasa el control factual, no hay noticiero ese día.
**Revisar nuevamente cuando**: termine la prueba de 3 noches o la voz genere
quejas.

### 2026-10-31 — Noticiero V3: plan audiovisual por hechos y subtítulos alineados

**Decisión**: reconstruir el render del noticiero sin reescribir el sistema:
mismo orquestador, selección, control factual, voz Orus, entregables y
publicación por ID. Se agregan `utils/newscast_v3.py` (guion por tramos,
puertas de recursos, cartera, plan determinista en ms→frames, validación,
inspección), `utils/newscast_align.py` y `NightlyNewscastV3`, detrás de
`NIGHTLY_NEWSCAST_VISUAL=v3`. Plan interno en `visual_plan.json` en vez de
cambiar la forma de `guion.json` (sólo se agregan claves).
**Motivo**: auditoría externa del Reel V2 (apertura de ~18 s con sirena y
flash, cierre de 13 s, una sola plantilla, sin subtítulos, riesgo de imágenes
de otro hecho). Verificado en el fixture del 30/10: el video de la nota del
penal mostraba "allanamientos en zona norte"; el CTA decía `@lavozriojana`
pero la cuenta es `@lavozriojana.ok`.
**Alineador**: whisper.cpp CPU (9 MB + modelo de 190 MB, MIT, versión y
SHA-256 fijos). El host no tiene torch ni GPU: WhisperX/CTC sumaría ~2 GB de
dependencias. stable-ts descartado (archivado). Medido: ~26 s por edición en
12 núcleos, US$0 de API.
**Alternativas rechazadas**: TTS por tramo (más llamadas y cupo; se alinea el
bloque), segundo orquestador, base de datos, generación de imágenes, APIs
pagas nuevas, migración de Remotion, Barlow/Source Sans (Archivo variable ya
cubre condensada + lectura y se carga localmente).
**Editorial**: el tope policial rígido del guion se reemplaza por cartera de
importancia + revisión trazable (>65 % del tiempo o 3 seguidas); temas
sensibles incluidos por pedido del responsable con reglas reforzadas.
**Revisar nuevamente cuando**: haya escucha humana de la mezcla y anotación
de tiempos para medir error de subtítulos, o métricas reales de Meta.

### 2026-10-31 — Noticiero V4: formato policial de 24 h y motor de animación

**Decisión**: el noticiero pasa a ser policial de 24 h con 8–12 hechos y
≈1:45, apertura de 5–7 s con gancho determinista (títulos cortos validados de
los hechos con imagen), titulares con revelado por máscara que se contraen en
regleta, datos que aparecen cuando la voz los dice, cuatro transiciones
propias, música con presencia y efectos, cierre de 3–4 s. Biblioteca de notas
propias (`data/newscast_library.json`) para reutilizar fotos ya procesadas,
videos y controles visuales; incluye política para una próxima integración.
**Motivo**: el responsable rechazó la V3 (estática, voz lenta, pocas
policiales: eligió 2 de ~13 hechos locales del día).
**Alternativas rechazadas**: gancho escrito por el modelo (frases de 8 palabras,
apertura de 11,5 s y hechos sin imagen); acelerar toda la voz con ffmpeg (sólo
se corrige la toma lenta, hasta 1,12×); cortina negra con logo (se leía como
un corte vacío); términos clave sobre cualquier foto (el sello "ROBO" junto a la
foto del juez sugería culpa).
**Revisar nuevamente cuando**: haya escucha humana y métricas de retención.

### 2026-10-31 — Noticiero: ningún hecho sin imagen propia

**Contexto**: en la V4 dos hechos salieron sólo con tipografía (la foto del penal
mostraba otro hecho y el retrato de Chilecito era de un juez). El responsable no
quiere noticias sin imagen en el Reel.
**Decisión**: prefiltro de imágenes antes del guion (`prescreen_media`) con las
mismas puertas del armado; sólo las notas con foto o video propio elegible llegan
al guion, y el armado descarta cualquier bloque sin imagen. Bandera
`NIGHTLY_NEWSCAST_REQUIRE_MEDIA` (default `true`). Con pocos hechos con imagen la
edición queda `no_work`, no se rellena.
**Evidencia**: fixture real del 31/10: 13 de 16 notas pasan; el guion pasó de 10
hechos (2 tipográficos) a 11 con imagen, e incluyó tres que antes quedaban afuera.
**Costo**: 4 llamadas de control visual nuevas (el resto vino de la biblioteca).

### 2026-10-31 — Noticiero: apertura con video y publicación diaria

**Contexto**: en la edición con prefiltro la apertura arrancaba con una gráfica,
duraba 7,6 s y decía "Juicio por tentativa femicidio".
**Decisión**: el gancho abre con un hecho con video, tope de 10 palabras y de 7 s
(si se pasa, sale la última frase); los títulos cortos recuperan preposiciones
desde el título o la locución. El responsable activó la publicación diaria a las
21 en Instagram y Facebook (tarea `LaVozRiojana-Noticiero` a las 20:15).
**Rollback**: `NIGHTLY_NEWSCAST_PUBLISH = "false"` (sólo genera) o deshabilitar
la tarea; `NIGHTLY_NEWSCAST_VISUAL = "v2"` vuelve al formato anterior.
**Pendiente**: la corrección de la apertura no se renderizó antes de activar
(decisión del responsable); se verifica con la primera edición real.

### 2026-11-01 — Noticiero: situación procesal exacta y hechos del día

**Contexto**: la primera edición publicada (31/10) abrió con "Detenido por
intento de robo" para un menor que la nota daba como *demorado*, e incluyó dos
notas republicadas el viernes que contaban hechos "de este miércoles".
**Decisión**: `status_drift` descarta título corto o frase del gancho (y marca
el título para reintento) si afirman una familia procesal o de desenlace que
las notas no mencionan; `stale_weekday` saca de las candidatas las notas cuyo
comienzo ubica el hecho dos o más días antes de la edición.
**Evidencia**: sobre la biblioteca real, ventana de 24 h: salen exactamente las
dos notas del miércoles (moto en el centro e incendio en Santa Rosa 2), ninguna
del viernes o sábado.
**Rollback**: revertir el cambio en `utils/newscast_v3.py`; no hay bandera.

### 2026-11-01 — Noticiero V5: apertura en frío, edición por frases, portada y caption

**Contexto**: el Reel del 31/10 (V4) midió, ~85 min después de publicado,
186 reproducciones, 152 cuentas, 6,7 s de visualización promedio sobre 118,9 s
(5,6 %), 1 me gusta y 0 comentarios/compartidos/guardados (Graph API, lectura).
Instagram mostró 50 % de retención a 1 s y 18 % a 3 s. Auditoría cuadro a
cuadro del MP4 publicado: frame 0 sin texto ni marca; titular genérico
("Incendios en la provincia") legible recién a los 0,25 s; 45 % inferior de
pantalla vacío; placa de marca a los 4,3–5,5 s que interrumpe; la primera
noticia repite la foto del gancho; 9 de 10 historias con una sola foto durante
8–13 s (8 tramos estáticos ≥ 2,5 s, ~24 s en total); "Detenido" para un menor
*demorado*; dos notas del miércoles como "últimas 24 h"; una contravención sin
interés público; caption con dos bloques de hashtags y la lista de fuentes;
portada = cuadro de los 6 s. Hipótesis principal del abandono: en el primer
segundo no se entiende qué pasó ni dónde (titular genérico, nada de La Rioja
legible) y el primer cambio de imagen llega a los 2,4 s.
**Decisión**: V5 detrás de `NIGHTLY_NEWSCAST_VISUAL=v5` reutilizando la cadena
de V4: guion directo (140–210 palabras, primero qué pasó), apertura en frío con
la noticia principal y la marca integrada (sin locución de gancho aparte),
voz con pausas medidas acortadas y ritmo ≤ 1,08× (Rubber Band local), tomas de
~2,6 s cortadas en pausas reales (general/detalle/contraplano; franja, tarjeta
o pantalla completa según resolución), mapa con contorno y nomenclador
oficiales sólo para localidades exactas, subtítulos cinéticos de 1–4 palabras,
datos sincronizados que no se pisan con titular ni mapa, transiciones que
dibujan la toma entrante, portada 1080×1920 como `cover_url`, caption
informativo sin fuentes con 4 hashtags y `location_id` de La Rioja.
Se compararon tres aperturas sobre el mismo material y audio (titular directo,
resumen de tres titulares, mapa del día); ganó el titular directo por claridad
en 1 s, legibilidad en teléfono y coincidencia voz/imagen; las otras quedan
como `NIGHTLY_NEWSCAST_OPENING` para pruebas A/B.
**Evidencia**: demo con el material real del 31/10 (misma locución de Orus,
sin TTS; mismas fotos; títulos reescritos con las reglas nuevas y pasados por
las barreras factuales): 74,7 s en vez de 118,9 s con los 7 hechos válidos;
0 tramos estáticos (el original: 8); 4–5 tomas por historia (el original: 1);
voz de 139–158 a 154–168 ppm con factor ≤ 1,08; −14,2 LUFS, pico −1,9 dBFS;
caption de 942 caracteres. Revisión visual en 4 rondas (render → inspección →
corrección): ver `docs/NIGHTLY_NEWSCAST.md` § V5 y la skill `lvr-video-qa`.
**Pendiente**: la retención real sólo se sabrá con ediciones publicadas; las
hipótesis medibles están en `docs/NIGHTLY_NEWSCAST.md` § V5 → Métricas.
**Rollback**: `NIGHTLY_NEWSCAST_VISUAL = "v3"` en `scripts/run_nightly_newscast.ps1`.

### 2026-10-31 — Videos de X: fuera los de Salta

**Contexto**: el backend de HolaSalta comparte con LVR todos los videos de X que
procesa; desde el 2/10 salieron 278 Reels, 7 de @QuePasaSalta (Orán, plaza 9 de
Julio, Jujuy, etc.). El responsable pidió no publicar los que digan ser de Salta.
**Decisión**: `salta_reason` descarta, antes de la IA y del render, el post de
una cuenta salteña (`QuePasaSalta`) o cuyo texto menciona Salta (con mayúscula,
para no tomar el verbo), salteño/a o localidades salteñas (Orán, Tartagal,
Metán, Cafayate, etc.). Queda `skipped` con `reason=region_salta`, terminal, y
bloquea la URL. `X_VIDEO_EXCLUDE_SALTA=false` lo desactiva (default activo, sin
reiniciar el 24/7: cada ciclo lanza la etapa de nuevo).
**Evidencia**: sobre los 278 publicados, el filtro habría sacado exactamente los
7 de @QuePasaSalta y ninguno más.

### 2026-11-13 — Render server sin arranques en frío e Instagram hasta 12 por ciclo

**Contexto**: el render server de Remotion tarda ~95-100 s en bundlear y Python
lo esperaba 90 s; además se apagaba a los 20 min de inactividad, y los ciclos
están separados ~90-100 min. Casi todos los ciclos arrancaban en frío y caían al
`npx remotion still` viejo (~5-7 min por imagen). Con el host cargado, cada
intento lanzaba otro servidor más (13/11 14:04-15:00: 8 intentos seguidos sin
servidor y la etapa de Instagram cortada por timeout con 2 publicadas). Aparte,
`IG_MAX_PER_RUN` se aplicaba antes de sacar actualizaciones y mismo hecho: en 107
ciclos (8-13/11) nunca salieron 8, había 46 ciclos con 0, y el relleno local
casi no entraba (31 pendientes, muchas con 20-45 h).
**Decisión**:
- `REMOTION_RENDER_SERVER_STARTUP_TIMEOUT` pasa de 90 a 240 s por defecto.
- El servidor recibe `RENDER_SERVER_IDLE_MS` desde
  `REMOTION_RENDER_SERVER_IDLE_SECONDS` (default 4 h) y queda tibio entre ciclos.
- `remotion/.render-server.starting` (pid + hora): mientras el proceso lanzado
  siga vivo y arrancando, otro proceso espera en vez de lanzar un segundo bundle.
- `meta/run_ig.py` toma una ventana de candidatas de 3× el tope, aplica los
  filtros (actualización, mismo hecho, horario silencioso, reparto local,
  cuota) y recorta al tope al final.
- El tope por ciclo de Instagram es configurable con `PIPELINE_IG_MAX_PER_CYCLE`
  (default 8, acotado a 1-20). Producción usa 12. El timeout de la etapa
  `meta/run_ig.py` pasa de 1200 a 1800 s.
**Evidencia**: el render server levantado a mano bundleó en 97,4 s; los logs de
`remotion_renderer` muestran 4/4/13/20 fallos de `/health` el 9, 11, 12 y 13/11.
Uso de la API de Meta: 48-72 publicaciones por día, sin rate limits en el período.
**Consecuencia**: las locales viejas (> `IG_LOCAL_PACING_MAX_AGE_HOURS`) que
exceden el reparto de la hora se descartan para Instagram apenas entran en la
ventana, tal como ya decía la política de 2026-10-30.
**Rollback**: `PIPELINE_IG_MAX_PER_CYCLE = "8"` en
`scripts/start_24x7_production.ps1` y reiniciar el supervisor;
`REMOTION_RENDER_SERVER_STARTUP_TIMEOUT=90` y
`REMOTION_RENDER_SERVER_IDLE_SECONDS=1200` para el comportamiento anterior del
render server.

### 2026-11-13 — Vínculo riojano por referentes e instituciones

**Contexto**: `detect_riojan_link` sólo miraba localidades, la fuente y la
categoría. Las notas de Quintela, Braida, Luna Corzo o del MPF que no dicen "La
Rioja" en el título quedaban "sin vínculo": no entraban a Instagram como
relleno riojano (`IG_LOCAL_FILL_RIOJAN`) y, por lo tanto, tampoco recibían las
etiquetas del Gobierno. El usuario pidió poder etiquetarlos para que compartan
las publicaciones.
**Decisión**: además del criterio de localidad (`_locality_link`, sin cambios),
cuentan como vínculo las fuentes `judicial_mpf` y `judicial_justicia`, y los
referentes de `RIOJAN_ENTITY_TERMS` (Quintela, Luna Corzo, Teresita Madera,
Braida, Martín Menem, Vera Barros, Función Judicial, UNLaR, EDELaR) como palabra
completa. Los nombres de `config/gov_directory.json` también cuentan, si tienen
dos palabras o más y el texto nombra un cargo. `compute_topic_key` sigue usando
sólo la localidad. No se agregó ningún bloqueo de notas ajenas: el usuario
pidió sólo esta parte.
**Evidencia**: sobre las 625 notas "sin vínculo" de los últimos 14 días, 13
pasan a riojanas y las 13 lo son (11 por referente y 2 del MPF); ningún falso
positivo. Tests en `tests/test_riojan_entities.py`.
**Rollback**: vaciar `RIOJAN_ENTITY_TERMS` y `RIOJAN_INSTITUTIONAL_SOURCES` en
`utils/editorial_router.py`.

### 2026-11-14 — Fuentes oficiales sólo con evidencia del mismo hecho y control de fechas en la web

**Contexto**: caso Anguinán (KNOWN_ISSUES 113): fuente oficial de otro caso y
«este domingo» en lugar de «este viernes».
**Decisión**:
- `editorial_context/bundle.py`: las palabras de relato y de tipo de hecho
  (cuando, primera, joven, choque, homicidio, audiencia, etc.) ya no cuentan
  como términos en común. En `policiales` hacen falta dos evidencias
  independientes entre entidad específica, localidad específica y ≥ 2 términos
  distintivos; una persona (un fiscal), un barrio o el tipo de delito solos no
  alcanzan. Cada fragmento lleva un rótulo de fecha para la IA: «Comunicado
  oficial del dd/mm/aaaa» o, si tiene más de `OFFICIAL_STRICT_MAX_AGE_DAYS` (3)
  días, «Antecedente oficial … no confirma el hecho actual». La evidencia de
  cada asociación queda en `editorial_context.log`. La forma de `sources[]` del
  CMS no cambia.
- `scraping/base_nuevarioja.py`: la bajada visible va como primer párrafo (como
  el copete de Fénix); nunca la meta description.
- `pipeline/node_webapp/editorial.py`: la IA recibe `contexto_temporal` (fecha
  de publicación de la fuente y fecha de redacción, hora argentina) y reglas de
  fechas en el prompt. `_temporal_warnings` marca `invented_weekday` (día que no
  está en la fuente ni se deduce de su fecha, de «hoy/ayer/anoche» o de una
  fecha absoluta), `invented_relative_day` y `stale_relative_day` («ayer» de la
  fuente usado otro día). Son warnings duros: piden revisión y bloquean el
  último intento, igual que `invented_date`.
**Evidencia**: replay de sólo lectura sobre 718 notas reales recientes:
notas con fuente oficial 329 → 236; se mantienen las asociaciones legítimas
(Martorelli, Trinidad Ruarte). Suite completa 1385 tests OK.
**Rollback**: revertir los tres archivos (no hay migración ni cambio de estado).
Para relajar sólo policiales: quitar `policiales` de `OFFICIAL_STRICT_CATEGORIES`.

### 2026-11-14 — Rotación al azar de diseños de la placa de Instagram (T02)

**Decisión**: con `T02_LAYOUT_ROTATION_ENABLED=true` (default `false`), cada placa
con foto sale al azar con uno de tres diseños aprobados por el usuario en la mesa
de formatos: la card V2 actual (`layout: "auto"`, T02-N-0), la portada con
localidad (`"localidad"`, T02-N-A2, sólo si la nota tiene localidad) o el bloque de
color (`"bloque"`, T02-N-C2). Sin foto sigue el póster. La foto completa (T02-N-B)
quedó fuera de la rotación por pedido del usuario.
**Contexto**: el usuario quiere variar el feed sin reglas fijas («intercalar de
manera aleatoria»).
**Implementación**: `utils/growth_image_rules.py::rotation_layout` (azar sembrado
con la URL de la nota: un reintento del mismo post repite el diseño), cableado en
`layout/image_generator.py::_generate_instagram_remotion` (queda en
`render_meta["t02_layout"]`) y dos composiciones nuevas en
`remotion/src/v2/AutomaticInstagramCardV2.tsx` (`LocalityCover`, `ColorBlock`).
**Evidencia**: renders reales de los tres diseños con fotos de la semana; tests
`tests/test_t02_rotation.py`; suite completa 1371 OK en el worktree.
**Activación**: poner la variable en `true` y reiniciar el render server para que
cargue el bundle nuevo (ver memoria del render server persistente).
**Rollback**: `T02_LAYOUT_ROTATION_ENABLED=false`; el render vuelve a ser idéntico.
**Estado**: activada en producción el 2026-11-14 17:29 UTC por decisión del dueño
del proyecto (variable en `true` y render server reiniciado entre ciclos).

## 2026-11-14 — Historia "Mandanos tu noticia" por WhatsApp (WA-D4)

**Contexto**: en la mesa de formatos de la Fase 2 el responsable del medio
aprobó el formato WA-D4 (chat continuo, número 380 492-2704) y decidió que
salga sólo en historias, justo después de la historia "Sumate a nuestro
WhatsApp".
**Decisión**: `meta/run_wa_aportes_story.py` publica, detrás de
`WA_APORTES_STORY_ENABLED` (default `false`), un video de 11 s
(`WaAportesStory`: notificación → chat → llamado con número y botón) con un
sticker de enlace a `wa.me` sobre el botón dibujado, por la sesión de las
historias nativas. Sólo los días en que la historia "Sumate" ya quedó
`completed`; una por día; `unverified` no se reintenta. Sin IA: tres textos
fijos que rotan por día. La foto del chat es un adjunto genérico (ícono de
cámara), nunca una foto de una nota presentada como aporte de un vecino.
**Evidencia**: `tests/test_wa_aportes_story.py`; render real 1080×1920, 11 s,
h264 + aac, 17 s de render.
**Rollback**: `WA_APORTES_STORY_ENABLED=false`.

## 2026-11-14 — Controles de costo de IA

**Contexto**: los créditos prepagos de Gemini se agotaron dos veces en la
semana; el responsable pidió bajar el costo, empezando por la reescritura, con
un volumen más local y sin sacar paparazzi de la web (sólo bajarle el volumen).
**Decisión** (cada punto detrás de su interruptor, apagado por defecto):
1. Medición: toda llamada a la IA queda en `ai_call_metrics` (las que no pasan
   `stage` se registran como `auto:<módulo>`; voz y control de imágenes también)
   y `python cli.py ai-usage --days N` estima el gasto por etapa y modelo.
2. `CAPTION_LAZY_ENABLED`: el caption con IA ya no se genera al reescribir cada
   nota; con `IG_CAPTION_FROM_WEB_ENABLED` las redes usan el texto de la web.
   Se genera sólo si hace falta y queda en `data/caption_cache.json`. Las notas
   con video lo siguen generando al reescribir (los Reels lo usan).
3. `PAPARAZZI_HEURISTIC_ENABLED`: puntaje 0–10 sin IA (figuras de primer nivel,
   hechos fuertes, relleno) antes de procesar; mínimo `PAPARAZZI_HEURISTIC_MIN`
   (5) y tope `PAPARAZZI_DAILY_MAX` (10) por día. Calibrado con las 105 notas de
   la semana: pasa el 70 %.
4. `REWRITE_SINGLE_CALL_ENABLED`: título, hashtag, sección y puntaje
   (relevancia/impacto) en una sola llamada JSON; ante una respuesta inválida se
   usan las llamadas separadas de siempre (nunca se pierde la nota).
5. `NATIONAL_WEB_SKIP_ENABLED` (queda apagado): las nacionales sin vínculo
   riojano no van a la web. Como Instagram y Facebook exigen `web_url`, también
   dejan de salir en redes; activarlo es decisión del responsable.
**Evidencia**: `tests/test_cost_controls.py`; reporte de uso sobre datos reales.
**Rollback**: cada interruptor en `false`.

## 2026-11-14 — Reels propios: Último momento y Datos útiles

**Contexto**: criterios del responsable (mesa de formatos, ronda 5): Último
momento sólo si es primicia, con foto fuerte y video, máximo 2 por día; Datos
útiles sin tope, sólo notas con muchos datos y alto interés para La Rioja.
**Decisión**: `meta/run_format_reels.py` (apagado por defecto). Una composición
Remotion guiada por datos (`FormatReel`): gancho con el título completo que se
enciende con la voz, chips/sellos/cifra (UM) o tarjetas apiladas (DU),
subtítulos integrados con un modo distinto por tramo y cierre
Compartí/Guardá/Seguí. Guion de Gemini controlado contra la nota: cifras,
nombres, días y "hoy/mañana/ayer/anoche" que no figuran, y toda palabra con
contenido de lo que se lee en pantalla tiene que estar en la nota (si no, se
reintenta con la devolución; nunca se relaja). El cuerpo se lee sólo de
`.article-lead/.lr-key-points/.lr-article` (las cajas de contexto traen datos
de otras notas). Video de UM: detección de cortes, se usan sólo las tomas
clasificadas como "lugar" y una revisión final cuadro a cuadro rechaza todo
el video ante un cuadro de estudio, placa o sin verificar; se acerca el
encuadre para dejar afuera el zócalo del medio de origen.
**Voz 3.x**: los modelos de voz 3.x leen en voz alta la dirección larga de los
2.5 (y a veces una etiqueta corta). `nightly_newscast.synthesize` les manda
una etiqueta corta y `trim_spoken_preamble` recorta (whisper.cpp local) todo lo
dicho antes de la primera palabra del texto. El noticiero sigue con
`gemini-2.5-pro-preview-tts` hasta probar el 3.8 con su voz (retiro del 2.5:
2026-11-17).
**Evidencia**: `tests/test_format_reels.py`; renders reales de UM (ATUR, video
de Fénix) y DU (Rioja Bus).
**Rollback**: `FORMAT_REELS_UM_ENABLED=false` / `FORMAT_REELS_DU_ENABLED=false`.

## 2026-11-15 — Reel "Un día como hoy" (EF) y recorte de preámbulo con cifras

**Contexto**: el responsable vio en la mesa que UM y DU ya tenían voz más rápida,
subtítulos integrados y más gráfica, y que Efemérides seguía con el prototipo
anterior (EF-A4, voz 2.5, 21 s). Criterio de la ronda 5: EF a las 9 h, sólo días
con fecha riojana, desde una lista fija que revisa él.
**Decisión**: `FormatReel` gana `kind: "ef"` con las tomas aprobadas de EF-A4
(titular completo sobre el retrato con la palabra dicha marcada, apodo/nombre y
cargos con medallón, mapa que se dibuja con mira, regla de décadas + contador de
años, calendario que pasa las hojas + sello) sobre un retrato de archivo
continuo (duotono, grano, viñeta). Subtítulos marker/callout/pill/chunk, voz
`gemini-3.8-flash-tts` con `FORMAT_REELS_EF_TEMPO=1.12` (≈18,6 s en vez de 21).
El guion NO lo escribe la IA: sale de `config/efemerides_riojanas.json`, se
controla contra la nota fuente de lavozriojana.com (mismos controles de UM/DU)
y los años se calculan con el año en curso. Sin `aprobada` y
`foto_licencia_verificada` en `true` no sale; la entrada queda rechazada en el
estado con el motivo y no se vuelve a evaluar ese año.
**Voz 3.x**: el recorte de preámbulo buscaba las primeras palabras literales y
whisper oye las cifras en letras ("12" → "doce"): no lo ubicaba y la etiqueta de
estilo quedaba leída al comienzo. Ahora las cifras valen como comodín, un JSON
roto de whisper.cpp se reintenta (y se lee con `strict=False`), y
`format_reels.opening_gap` rechaza la locución (no se publica) si arranca tarde
o tiene un hueco entre las primeras palabras. Vale para UM, DU y EF.
**Evidencia**: `tests/test_format_reels.py` (EF, recorte con cifras, hueco
inicial); render real del Chacho Peñaloza sin publicar.
**Rollback**: `FORMAT_REELS_EF_ENABLED=false`.

## 2026-11-15 — Efemérides automáticas desde Wikipedia (EF)

**Contexto**: con la lista fija sólo había una fecha (el Chacho). El responsable
pidió ampliar a efemérides más generales "sin dejar de ser de un medio de
comunicación", desde un lugar fijo scrapeable, y que salgan automáticas. Sobre
las fechas de noviembre eligió: sí La Rioja (Facundo Quiroga y todo lo riojano),
ARA San Juan, Día de la Soberanía y 25N; quizá Día del Deportista y de la
Música; no fundaciones de otras ciudades (Santa Fe, La Plata) ni Lola Mora.
**Decisión**: fuente fija = página "<día> de <mes>" de Wikipedia en español (API
`parse`/`query`): acontecimientos argentinos, natalicios y muertes sólo de
riojanos (por categorías del artículo), celebraciones de Argentina y de la ONU.
La IA sólo elige (hasta 3, con ese criterio) y redacta desde el texto del
artículo enlazado + la línea del día + las conmemoraciones del mismo tema (p.
ej. la ley del Día del ARA San Juan). Todo pasa por `validate_ef` (cifras con
números: "cuarenta y cuatro" se leía como 40). Foto: imagen principal del
artículo en Commons, sólo dominio público, CC0, CC BY o CC BY-SA (sin NC/ND,
verificado por `extmetadata`), y la IA confirma que muestra el hecho; crédito y
licencia en el posteo. La lista fija sigue teniendo prioridad. Voz EF con
dirección propia (narrador firme y cálido, sobrio en tragedias). Costo estimado
≈ USD 0,01 por video (elección + guion con flash-lite y ~20 s de TTS 3.8).
**Evidencia**: `tests/test_efemerides_auto.py`; pruebas reales sin publicar del
15/11 (ARA San Juan), 20/11 (Vuelta de Obligado) y 27/11 (Facundo Quiroga).
**Rollback**: `FORMAT_REELS_EF_AUTO=false` (vuelve a la lista fija).
**Ajustes del mismo día** (pedido del responsable): retrato de EF en duotono
rojo/bordó en vez del gris pálido; la voz 3.x termina con un "psh" de ~150 ms
tras un silencio corto (estaba en todas las locuciones): `trim_tail_noise` lo
corta antes de alinear (UM/DU/EF). El alineador separa palabras que whisper
funde ("Arasanjuan", "Bosriojana") y corre hacia atrás el redondeo del último
segmento (hasta 1,5 s); subtítulo marker con más separación.
**Misma voz en todo y DU en rojo oscuro** (pedido del responsable, 15/11): le
gustó mucho la voz del Datos útiles de Vialidad (Gemini 3.8 Flash, Fenrir,
dirección enérgica, ritmo 1.0, sin el ruido final) y pidió que sea "así
siempre": EF deja su dirección propia y su ritmo 1.12 y usa la misma. En DU el
amarillo pasa a rojo oscuro (`#8B0F1D`): donde era fondo va con texto blanco;
donde era texto sobre el navy, blanco o rojo claro (el rojo oscuro no se lee).
Corrección del mismo día: en EF el responsable quería en rojo los RESALTADOS, no el
fondo → el retrato vuelve al gris con duotono navy/bordó y el acento de EF pasa a
rojo LVR (`#B30000`, texto blanco encima; rojo claro donde es letra sobre oscuro).

## 2026-11-15 — Limpieza automática de disco

**Contexto**: el disco C: quedó con 0,5 GB libres y el render de Remotion falló
con ENOSPC. `output/web_media` tenía 19 GB de videos bajados por el publicador
web que nunca se borraban, `output/renders` 5 GB de videos ya publicados y
`remotion/public/tmp` 3 GB de restos que además Remotion copiaba en cada render.
**Decisión**: etapa `pipeline/run_disk_cleanup.py` al final del ciclo que borra
sólo por antigüedad y sólo en esas carpetas (más los bundles de Remotion en
`%TEMP%`); nunca estado, logs ni FotosLVR. Ninguna cola apunta a archivos de
`web_media` (sólo el journal histórico); el noticiero reusa fotos de 72 h y
vuelve a bajar lo que falta. Limpieza manual inicial con autorización del
responsable: 22,8 GB.
**Evidencia**: `tests/test_disk_cleanup.py`; simulación sobre producción.
**Rollback**: `DISK_CLEANUP_ENABLED=false`.

## 2026-11-18 — Más video: Reels locales en todas las secciones y en Facebook, UM hasta 10/día

**Contexto**: el responsable no veía videos y pidió que salgan más. Hay ~17
videos/día (X, paparazzi/Infobae, DU, noticiero) y en IG rinden ~3 veces más que
las placas (mediana de alcance 1.918 contra 575, últimos 10 días). Pero de 77
notas locales con YouTube incrustado sólo salieron 6 Reels: `_video_key` cortaba
la query y todo `youtube.com/watch?v=...` quedaba con la misma clave, así que se
descartaban como "video repetido". Mientras tanto `run_ig` tampoco las publicaba
como imagen (esperaba el Reel) hasta que vencían a las 24 h. Además
`run_format_reels` moría con `TypeError` (dict comparado contra un set) justo
después de cada Reel publicado y la etapa figuraba `failed`.
**Decisión** (pedido explícito del responsable): (1) clave de video con el ID de
YouTube (`youtube:<id>`); (2) `LOCAL_VIDEO_REEL_CATEGORIES` con las 10 secciones;
(3) nuevo flag `LOCAL_VIDEO_REEL_FACEBOOK` (apagado por defecto): el Reel local
sale también como video en Facebook, sin quitar el post con link a la Web;
(4) `FORMAT_REELS_UM_MAX_PER_DAY=10`. (2)–(4) se activan en
`scripts/start_24x7_production.ps1`.
**Riesgo**: cada Reel consume la cuota de IG (100/24 h) que comparte con las placas;
en Facebook la misma nota aparece como link y como video.
**Evidencia**: `tests/test_local_video_reels.py`, `tests/test_format_reels.py`.
**Rollback**: en el script de arranque, `LOCAL_VIDEO_REEL_CATEGORIES=policiales,interior`,
`LOCAL_VIDEO_REEL_FACEBOOK=false`, `FORMAT_REELS_UM_MAX_PER_DAY=2`, y reiniciar el supervisor.

## 2026-11-18 — Fuera los recortes de radio de Fénix; destrabe de los Reels propios

**Contexto**: con el arreglo del dedup, 12 de 13 Reels locales fueron de Fénix:
recortes de su programa de radio, gente hablando a cámara. El responsable no los
quiere. Ese mismo día no salió ningún Reel propio: DU rechazó todos los guiones
por palabras gramaticales ("también", "pueden", "comienza") y por cifras con unidad
escritas distinto que en la nota ("30 horas" contra "30 hs", "5 metros" contra
"cinco metros"); la foto de la EF (Wikimedia) devolvió 429 por el User-Agent
genérico; UM no tuvo ninguna nota con video del lugar de 6 s o más.
**Decisión**: `LOCAL_VIDEO_REEL_EXCLUDED_SOURCES` (default `fenix`); los jobs ya
encolados de esa fuente pasan a `expired` (`source_excluded`) y `run_ig` publica
la nota como imagen. Stopwords gramaticales en el control de pantalla de DU (los
sustantivos siguen controlados). Una cifra con unidad vale si la nota trae el mismo
número con una unidad equivalente (hs/h/horas, m/mts/metros, km/kilómetros, años,
también en letras); con otra unidad se sigue rechazando. User-Agent con contacto
para descargas de wikimedia.org/wikipedia.org.
**Evidencia**: `tests/test_local_video_reels.py`, `tests/test_format_reels.py`.
**Rollback**: `LOCAL_VIDEO_REEL_EXCLUDED_SOURCES=` (vacío) vuelve a incluir a Fénix.

## 2026-11-18 — DU: se descarta la tarjeta con datos ajenos, no el Reel

**Contexto**: al regenerar los 6 guiones DU rechazados hoy se vio que el control
tenía razón: el modelo agregaba datos ("30 horas" cuando la nota dice "a las 17:30",
"sucursales" cuando dice "bocas de pago", cifras que no están). Un solo dato malo
tiraba el Reel entero tras 4 intentos.
**Decisión**: si una tarjeta trae algo que no está en la nota, primero se le quitan
cápsula y detalle (opcionales); si sigue sucia, se descarta la tarjeta entera. El Reel
sale si quedan al menos `FORMAT_REELS_DU_MIN_CARDS` (4) tarjetas limpias; nunca se
publica texto sin verificar. El prompt pide 5 tarjetas cuando hay un quinto dato y
prohíbe calcular o convertir cifras. Resultado sobre los 6 rechazados: pasan 5, con
guiones revisados a mano contra la nota.
**Evidencia**: `tests/test_format_reels.py` (tarjeta inventada descartada, detalle quitado).
**Rollback**: revertir el commit.

## 2026-11-18 — Último momento con fotos (galería de la nota original)

**Contexto**: UM exigía un video de 6 s o más del lugar. En 3 días hubo 27 notas locales
urgentes y sólo 5 traían video; ninguna sirvió. Las policiales riojanas traen casi
siempre una foto; Nueva Rioja trae 2 a 5 en aproximadamente la mitad de sus notas.
El responsable eligió "con foto" y "varias fotos".
**Decisión**: flag `FORMAT_REELS_UM_PHOTO_ENABLED` (apagado por defecto, activo en el
script de arranque). Si la nota no trae video, o el video no sirve, UM sale con fotos:
las del cuerpo de la nota original (`source_gallery`: sólo figuras del cuerpo, nunca
relacionadas, avatares ni publicidad), si hay 2 o más que pasen `strong_photo`, una por
tramo; si no, la foto de la nota con zoom y paneo de punta a punta. Crédito
"FOTO: <medio>". Siguen las exigencias de urgente, riojana, primicia y foto fuerte.
Remotion: `PhotoBackdrop` en `FormatReel.tsx` y prop `gallery`.
**QA**: render real sin publicar (granizo en Catuna, 2 fotos, 18,5 s), revisado cuadro
por cuadro.
**Rollback**: `FORMAT_REELS_UM_PHOTO_ENABLED=false` en el script de arranque y reiniciar.

## 2026-11-18 — Negaciones juntas en subtítulos; efeméride riojana con vínculo concreto

**Contexto**: en el tramo "balance" de UM, "no hubo personas lesionadas" se mostró como
"NO HUBO" y después "✓ PERSONAS LESIONADAS", que se lee al revés. La efeméride de Nasif
Estéfano salió sin mencionar La Rioja (murió en la curva de Aimogasta; nació en
Concepción, Tucumán). El responsable pidió reglas generales, no correcciones puntuales.
**Decisión**: (1) subtítulos de Reels de formato (`cuesOf` en `FormatReel.tsx`) y del
noticiero (`build_cues`): una negación (no, ni, sin, nunca, nadie, ningún, tampoco...)
queda en el mismo subtítulo que lo que niega, hasta 3 palabras después o hasta el fin de
la frase. (2) EF automática: el alcance (`scope_of`) llega al guion; si es riojana, el
gancho tiene que decir el vínculo concreto con La Rioja tal como figura en la fuente
(nació, murió, vivió en...), nunca "vinculado a"; el validador lo exige (hasta 18
palabras) y el gancho tiene que priorizar lo más fuerte del texto sobre una descripción
genérica. No se agrega ningún filtro de fotos crudas: si está en la nota, va.
**Evidencia**: `tests/test_newscast_v3.py`, `tests/test_format_reels.py`; guion real de
hoy regenerado sin publicar: "Un 18 de noviembre de 1932 nacía Nasif Estéfano, quien
murió en Aimogasta, La Rioja."

## 2026-11-19 — Compuerta de valor con IA para Reels locales, Último momento y Datos útiles

**Contexto**: después de abrir los Reels locales a todas las secciones y UM con fotos,
salieron Reels sin valor: videos institucionales (Quintela recordando un discurso, notas
de "Medios Provincia"), un tema nacional (UCA/INDEC), un colegio de Santiago del Estero,
UM que eran advertencias o conflictos y un DU que era un reclamo gremial. Ninguno de esos
flujos tenía un filtro de valor editorial.
**Decisión** (el responsable eligió "puntaje IA en todos"): `REEL_VALUE_GATE_ENABLED`
(apagado por defecto, activo en el script de arranque) con `score_value` en
`utils/reel_editorial_score.py`: una llamada por candidata con el criterio de cada tipo
(local: el video muestra el hecho y no es institucional, techo de 50 si no pasó en La
Rioja; UM: hecho urgente en curso; DU: información que se puede usar). Umbral calibrado
con los Reels reales del 18-19/11: locales 70, UM y DU 65. Rechazado: el local vence
(`low_value`) y la nota sale como imagen; UM/DU quedan marcados. IA caída: no se aprueba
ni se marca, se reintenta en el próximo ciclo. No toca X ni paparazzi.
**Evidencia**: `tests/test_reel_value_gate.py`; calibración sobre 23 Reels publicados.
**Rollback**: `REEL_VALUE_GATE_ENABLED=false` en el script de arranque y reiniciar.

## 2026-11-19 — Paparazzi: tope 25 por día, repartido en la jornada

**Contexto**: el responsable vio que paparazzi "no sirve videos ni noticias". El scraper
trae unas 30 notas por día (casi todas con video JWPlayer propio), pero el tope de costo
del 14/11 (`PAPARAZZI_DAILY_MAX=10`) se llenaba todos los días desde el 15/11 y los Reels
de paparazzi cayeron de 11-13 a 1-5 por día. Los otros faltantes no eran fallas: los
videos de X dependen de los links que manda el backend de HolaSalta (26 el 11/11, 3-5
por día desde el 17/11); Tiempo Popular no publicó policiales el 19/11; Nueva Rioja trajo
menos notas nuevas.
**Decisión** (el responsable: "subí el tope pero que tampoco se llene apenas empieza el
día"): `PAPARAZZI_DAILY_MAX=25` y `PAPARAZZI_PACING_HOURS=8-24`: el tope se habilita de a
partes iguales por hora de la franja y lo no usado se acumula
(`paparazzi_paced_allowance`). La nota fuera de ritmo va a dead-letter con
`paparazzi_pacing` (distinto de `paparazzi_daily_cap`). Sin la variable no hay reparto.
**Evidencia**: `tests/test_cost_controls.py`.
**Rollback**: `PAPARAZZI_DAILY_MAX=10` y quitar `PAPARAZZI_PACING_HOURS` del script de arranque.


## 2026-12-16 — Auditoría de lo hecho por Codex: no se integra su rama

**Contexto**: el responsable pidió auditar el trabajo de Codex (prompts
`01/02/03-CODEX-*.md` y ramas `docs/refactor-editorial-2026-12`,
`base/refactor-editorial-2026-12-m0`, 65 commits, 80 archivos).
**Decisión**: no mergear. `publisher.py` de esa rama quita reintentos ante 5xx/red
(contradice "No retirar backoff/retries"), convierte 409 en fallo y exige un
"contrato v2" que la web no tiene; sus videos de evidencia son ilustraciones sobre
fondos vacíos. Se tomaron sólo hallazgos verificados en el código vigente (geografía
del caption, éxito parcial de formatos, RSS de CRILAR, mismo hecho en el noticiero).
Del mandato de la conversación con ChatGPT se aplicó apagar el carrusel de la mañana.
**Rollback**: `MORNING_BRIEF_ENABLED="true"` en `scripts/start_24x7_production.ps1`;
`META_TOKEN_WATCH_ENABLED=false`; `NIGHTLY_NEWSCAST_GALLERY=0` para volver a una foto
por nota.

## 2026-12-18 — Motor nuevo de Reels y placa IG en producción; videos sólo riojanos o policiales

El responsable aprobó el formato y la edición del laboratorio audiovisual (artefacto
privado "Visual Motion Lab: antes y después", motion-lab/5.1) y pidió restringir los
videos ambiguos o lejanos de La Rioja: salen sí o sí las informativas riojanas y las
policiales.

- `FORMAT_REELS_ENGINE=motion`: Último momento y Dato útil con `MotionLabReel`
  (`utils/motion_reels.py` + `lab/motion/planner.py`, determinista, sin IA). Guion, voz,
  medios, caption y publicación no cambian. Si el motor nuevo falla, sale `FormatReel`.
  Efemérides siguen con `FormatReel`.
- `IG_CARD_ENGINE=lab`: placa automática de Instagram con `IgCardLab`
  (`lab/ig/planner.py`); si falla, sale la V2. Manual/premium sin cambios. Requiere
  reiniciar el render server persistente y tener los emojis en `public/lab/_emoji`
  (`utils.motion_reels.stage_all_emoji()`).
- `VIDEO_SCOPE_ENABLED=true` (`utils/video_scope.py`): Reel sólo si la nota es riojana o
  policial (`VIDEO_SCOPE_POLICIALES=todas|riojanas`). Se restringen farándula porteña,
  notas ubicadas en otra provincia o país y, en medios riojanos, temas nacionales o
  publicitarios que no nombran La Rioja. Aplica a paparazzi/Infobae/locales, X y Reels
  de formato. La nota local restringida sale como imagen.
**Rollback**: `FORMAT_REELS_ENGINE=format`, `IG_CARD_ENGINE=v2`, `VIDEO_SCOPE_ENABLED=false`
en el `.env` y reiniciar el supervisor (`cli.py stop` + `Start-ScheduledTask
LaVozRiojana-24x7`): `run_24x7.py` carga el `.env` al arrancar y las etapas heredan esos
valores (lo mismo vale para el token de Meta).
