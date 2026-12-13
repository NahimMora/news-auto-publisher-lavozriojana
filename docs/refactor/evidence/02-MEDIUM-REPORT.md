# MEDIUM · 12/12/2026

## MEDIUM · rama aislada, integración bloqueada
[Informe](02-MEDIUM-REPORT.md) · [Resultados](02-RESULTS.json) · [Traspaso](02-HANDOFF.md) · [Revisión](FINDINGS.md). Se conserva el corte anterior como histórico. LOW autorizado el 13/12. Se conserva el orden cronológico de la evidencia.


## M1 · proteger confirmaciones, canales, caché y datos públicos

Desde d2c546d. check.py reproduce 1 POST en vez de 3, localidad ajena detectada y once fuentes rechazadas. m0_check.py con mocks verifica corrección de caption, cero envíos con FB apagado y degraded parcial. Se separó el mock de fallo FB del caso de canal apagado. 409 sin prueba de revisión, 5xx y red incierta requieren conciliación por journal antes de reencolar. Se mantiene 429. No se implementó reserva durable ni índice de idempotencia. Escalar C2 a HIGH con migración aprobada y MySQL aislado. No desplegar.

## M2 · recuperar RSS, inventario de formatos y trazabilidad

CRILAR, GET público acotado 200. XML con espacios iniciales produjo ParseError y al quitar prefijo se leyeron 10 ítems. Se conservan fallos de XML inválido. safe_get en índices y notas de siete bases. 43 pruebas focalizadas OK tras corregir dos regresiones de aclaración provincial. Ficha derivada en sombra EDITORIAL_CARD_SHADOW apagada, sin inferir geografía. Golden valida procedencia, no calidad de modelo. Contexto de artículo durante processor e intento en caption y web. Faltan correlación global, precio real, revisión semántica y caché transversal. Se incorporan reels con marca preenvío y variante T02 prospectiva, sin imputar alcance pasado.

## M3 · revalidar destino, vigencia y localidad antes de distribuir

WhatsApp vuelve a verificar edad y horario tras pausa y miniatura. Invitación por defecto al canal, grupo solo con WA_JOIN_DESTINATION=group. Grupos FB ya no deducen Capital solo por provincia. Primer ensayo 112/113, una fixture dependía de esa inferencia. Ahora comprueba exclusión y utiliza ciudad explícita para cupos. 113/113 OK (test_whatsapp, test_fb_groups, test_social_formats, test_format_reels). No se probó envío ni se cambió endpoint. Mantener IDs, pausas y bloqueo ante resultado ambiguo. Revisión de permisos y estado nativo queda en HIGH.

## M4 · validar piloto y aislar medición semanal

Contrato idéntico byte por byte. python docs/refactor/evidence/pilot.py valida tres series ficticias, sin convertir faltantes en cero. No existe evidencia nueva de autorización ni serie primaria validada para una investigación. Mantener el ejemplo fuera de distribución. Antes, collect incluía texto de comentarios y logs. utils.editorial_memory.collect_local reduce ventanas móviles 7/30/90 de ops_report a campos fijos en directorio privado, suprime <10 y congela por minuto final y ventana. week.synthetic.json muestra la salida. No comparar semana calendario C3 con ventana móvil. Sin netos reales por arrastre del primer dato en growth. python -m unittest tests.test_editorial_memory OK con colisión y filtración simuladas. Suite post M3 de 1511 OK tras actualizar fixture del enlace. Sin tarea ni envío.

## M5 · probar variantes, diversidad de tomas y lectura móvil

[Control papel](papel.png) · [localidad](localidad.png) · [bloque](bloque.png). Misma ilustración vectorial sintética, título y bajada. Las tres muestran titular íntegro a escala 0,5. Localidad destaca el lugar y bloque jerarquiza título, pero ambas omiten la aclaración. Con deck_required=true la ruta automática exige papel V2 con foto y bajada, rechaza desborde y bloquea fallback Pillow. Sin esa marca queda T02 anterior. La marca requiere decisión editorial, no se infiere. python docs/refactor/evidence/bench.py, nueve renders en servidor QA ya disponible, [datos](bench.json). Mediana 899 ms, p95 por rango superior 997 ms, RSS final 450–547 MiB, CPU observada 688–1141 ms por cuadro en procesos vivos al muestrear. No representa 2× ni pico ni ventaja significativa.

V5 elegía A,B,A aun con C disponible. NIGHTLY_NEWSCAST_DIVERSITY_V5=true agota elegibles antes del reuso en tomas ordinarias y anota agotamiento. No cambia mapas, voz ni revisión sensible. GROWTH_RESERVE_7D=true reserva un cupo sin subir límite y el inventario completa formato desconocido con segundo registro. Ambos apagados de fábrica. Pruebas de crecimiento, V5 y T02 y suite completa 1516 OK. Perfil línea 85 mantiene brief false. tsc y ESLint src antes y después sin errores, dos advertencias objectFit heredadas en Main. Pendiente comparación de video final, no extrapolar rendimiento social.

## M1.1 · exigir confirmación de identidad y fecha del CMS

La revisión de la respuesta mostró que un estado ausente se trataba como publicado. Para envíos published se exige estado explícito, fecha no futura, ID, URL y eco de externalId si se envió. Se quitaron del POST seis campos internos de score, advertencias e historial. Prueba con seis respuestas incluyendo identidad distinta, futuro y borrador. 59 pruebas junto con reels OK. Asegurar respuesta privada compatible del hosting antes de integrar. Conservar la conciliación ante faltantes, sin volver a enviar automáticamente.

## M2.1 · registrar fallos del SDK y reservar captions concurrentes

Tres controles de visión, voz y preflight instrumentados también ante excepción o JSON/audio inválido. El ID input es huella de entrada, no ID editorial. La respuesta válida a nivel de SDK no certifica veracidad. Caption v3 invalida por fecha local, modelo y evidencia, TTL de un día. Reserva auxiliar de cinco minutos por clave, espera máxima 60 s, liberación por propietario y sin lock durante red. Dos procesos, una generación ficticia. Scraper revalida dentro de update_json_files en orden cola → historial. Con consumidor entre productores ya no reencola si existe historial. Sigue abierta la caída física entre escrituras con consumo y la política de correcciones a igual URL. EF no local pierde el hashtag provincial. 21 pruebas de test_medium y test_cost_controls OK.

## M4.1 · comparar saldos con extremos diarios verificables

[Ejemplo simulado](week.synthetic.md). Se añade informe Markdown y saldo IG de cada horizonte con su período anterior únicamente cuando hay dos observaciones exactas. Una caída de 143 a 130 se registra como −13, faltantes de 30 y 90 días quedan ND. Test de reejecución y supresión OK. No se generaron cortes del host. El portal [Datos Argentina](https://datos.gob.ar/es/dataset/smn-registro-temperatura-365-dias) y su variante sin idioma devolvieron 404 en el cliente local y la [descarga SMN](https://www.smn.gob.ar/descarga-de-datos) 403. Sin serie ni permiso verificados, se conserva piloto sintético. HIGH debe validar procedencia y derechos.

## M4.3 · cruzar borrador de estación y veinte artículos públicos

utils/weather_pilot.draft reutiliza el cálculo de HIGH. Entrada por estación, día, versión, enlace y fecha de consulta, huella privada del original, serie cerrada y sin media si falta un día. python -m unittest tests.test_weather_pilot y python docs/refactor/evidence/pilot.py OK. pilot.synthetic.json con una máxima válida de dos días y una repetición exacta se validó en MySQL por duplicado, mismo ID en DRAFT. El adaptador genera un documento sin enviarlo. Queda pendiente disponer de la serie oficial con derechos y validar el gráfico real. Comparación web documentada en el informe coordinado.

## M4.4 · cerrar semanas y probar medición concurrente

[Índice estable](../../analytics/INDEX.md). weekly_export toma el lunes local de cierre y compara 7/30/90 sin texto libre. Ensayo de veinte piezas ficticias y saldo −12. Once reels se suprimen para evitar revelar las nueve restantes. python -m unittest tests.test_weekly_export, tres OK. Mediana de tiempos en ms y de alcance solo con muestra suficiente. Seguidores por extremos exactos. Los datos ajenos al catálogo, nulos obligatorios adulterados, no finitos y archivos mayores de 256 KiB se rechazan. Sin cron ni volcado privado.

## M1.3 · proteger reservas ante caída y rotación del journal

WEB_PUBLICATION_GUARD_ENABLED apagado. Para published reserva la huella de URL de fuente o identidad externa en queue_events antes del POST. Un fallo incierto conserva processing aun tras rotación. Rechazo inequívoco por configuración, credencial o 429 libera. Éxito cierra tras historial y requiere ID. No seguir redirecciones con credenciales. El mock CMS inicialmente no aceptaba allow_redirects. Ahora exige False. python -m unittest tests.test_medium tests.test_external_contracts tests.test_cost_controls 33/33 tras el ajuste. Carrera con dos hilos, 110 eventos posteriores y caída simulada. La guarda es local al journal compartido. No garantiza dedup entre hosts ni corrige por sí sola. Antes de desactivar, revisar los processing sin reenviar. No limpiar el journal con pendientes.

PAPARAZZI_RESERVE_ENABLED apagado. Reserva opcional por URL y día evita consumir dos cupos al recuperar el mismo trabajo. Se inicializa el diccionario adicional de forma idempotente bajo update_json, con backup de la capa de archivos. Los conteos anteriores no se atribuyen retroactivamente. Desactivar conserva el contador.

## M5.1 · comparar arranque en frío y piezas 9:16

[Datos en frío](cold.json), python docs/refactor/evidence/bench.py --cold. Mismo insumo de 540×675. Proceso nuevo por render, p50 5838 y p95 6010 ms con n=3. No se vació caché de disco. [Papel](papel-cold.png), [localidad](localidad-cold.png), [bloque](bloque-cold.png). Diferencia media absoluta por canal RGB frente al servidor 0,24 / 0,44 / 0,69 sobre 255. Los PNG no son idénticos. No atribuir la diferencia de tiempo únicamente al proceso, hubo cambios posteriores en el guard opcional de bajada. Registro frío de CPU y RAM no disponible.

python docs/refactor/evidence/visual_medium.py con el mismo recurso original. [Premium](PremiumSlide.png), [portada 9:16](ReelCoverV2.png) y [reel de QA](reel-qa.mp4). Rótulos y título íntegros, La Rioja identificada por marca, topónimo en chip, crédito de ilustración y bajada en la portada vertical. En premium revisar contraste de destacado rojo sobre fondo oscuro. ffprobe H.264 540×960, 174 cuadros en 5,8 s, render 12,55 s a concurrencia 2. Sin voz, TTS, música, consumo externo ni envío. Es una prueba de composición, sin inferencia de retención.

## M2.2 · separar consumo informado y estimado y detectar rectificaciones tardías

ai_usage_details amplía la base SQLite derivada sin cambios en colas. Se preservan métricas originales. Detecta ID ausente por huella de entrada y distingue el enlace editorial. total, cached y thoughts admiten nulos, no se suman entre sí. Caso de prueba con 40 de entrada, 10 de salida, total 55, caché 30 y pensamiento 5 conserva 55. Las 26 pruebas focales de instrumentación, contexto y costo pasan. Los precios de DEFAULT_PRICES son supuestos locales, no factura. No se cambió de proveedor.

EDITORIAL_TITLE_GUARD=false. Con true ambas rutas de redacción incluyen el cierre y priorizan una aclaración tardía dentro de 1500 caracteres. Filtro por hashtag explícito y retención por cifras, incertidumbre, cambio judicial o rectificación faltante. Se advierte con códigos sin guardar la fuente en métricas. El caso largo de golden conserva suspensión tras 2000 caracteres. Esto no equivale a validación semántica completa ni se habilitó sobre material real.

## M1–M5 · Cierre MEDIUM y traspaso a LOW

Suite local de 1530 pruebas OK (61,826 s). Ver [informe web](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/02-WEB-REPORT.md) y 02-RESULTS.json. Sin activación.
