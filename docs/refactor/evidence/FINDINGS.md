# Registro HIGH · 12/12

> Corte original HIGH. Para la base conciliada, consultar [Conciliación M0](M0.md) · [Revisión de prioridades](M0-REVIEW.md) · [Handoff vigente](01-HANDOFF.md).

C = evidencia de código/medición (el daño potencial no implica incidente). H = hipótesis a validar. S acotado, M varios módulos, L coordinación o migración. Costos relativos de trabajo, sin importes inventados. Responsable de próxima puerta HIGH (H), MEDIUM (M) o LOW (L). Salvo indicación, abiertos y sin despliegue. [Matriz web W01–12](https://github.com/NahimMora/lavozriojana-news-app/tree/docs/refactor-editorial-2026-12/docs/refactor/evidence/01-WEB-AUDIT.md).

|ID · P · tipo · responsable · costo|Causa, efecto y evidencia|Tratamiento, alternativa y aceptación|
|---|---|---|
|A01 P0 C H M|8e826cd y checkout 2822cec difieren en 65 archivos. Cambiar en el directorio del task puede sustituir código|Aislamiento realizado. Bloquear integración hasta cotejar diferencias con propietario, fijar releases e identificar SHA efectivo por proceso. Probar arranque simulado en ruta independiente|
|A02 P0 C M L|publisher.py:320,400–431 ante ReadTimeout repite POST tres veces en check.py. W01 crea slug y relaciones por separado. Posible duplicado y escritura parcial|C2 antes de retry. Simular commit remoto y pérdida, exactamente un recurso tras recuperación. Conservar backoff seguro|
|A03 P0 C M M|publisher.py:329–373 acepta 409 con evidencia sin cotejar identidad. :937ss sí exige evidencia posterior pero no basta para draft|Validar identidad, estado, revisión y URL. 409 ajeno, 200 sin prueba, draft y futuro no liberan Meta|
|A04 P0 C M M|publisher.py:230–245 envía historial interno y :333ss registra cuerpo, editorial.py:1269 preview. W02, W03 amplían riesgo|Proyección positiva pública, errores por clase sin cuerpo. Fixture sensible ausente en logs y DTO. No limitarse a redacción de tokens|
|A05 P0 C M S|caption_generator:263–268 deja pasar Chepes ante Chilecito. reel_generator:22–27,107 atribuye geografía/permiso por plantilla|Comprobar lugar y vínculo individual, nunca inferir derecho. check.py debe detectar Chepes, nacional sin hashtag local, recurso sin permiso excluido|
|A06 P0 C M M|rewrite:763–779 ignora error de comparación devuelto por same_event:174,207. Duplicado posible. Filtro judicial separado|Estado indeterminado explícito, retener alto riesgo y resolver con backoff. Pruebas sobre dos fuentes, caso distinto, fiscalía sin score y actualización real|
|A07 P0 C M M|scraping/base_*.py GET directos de notas y feeds frente a safe_get en medios. No toda redirección pasa por política central|Uniformar validación y límites sin perder espera. Mocks de redirect permitido y rechazado, MIME falso y exceso de tamaño, sin red real|
|A08 P0 C M M|ai_client:48–88,120–157 y SDK directos. 932 fallos de 13603 registros, 73,5% sin ID, posible gasto repetido|Circuito ADR 3 y atribución completa. Rechazo permanente una vez, transitorio con backoff, distinguir revisión, caché y TTS. No fijar cuota sobre factura desconocida|
|A09 P1 C M M|rewrite:189–301, classifier:32,77, ig_client:450 generan derivados temprano o en memoria. Taxonomía excluyente|ADR 1–2. Nota judicial del interior conserva tema y geografía, retry no regenera bajada, descarte previo sin caption. No unir todos los prompts|
|A10 P1 C M S|RSS CRILAR 56 errores/57, reproducción y TTL en SOURCES. Posible ceguera científica|Fixture XML inválido, clasificar degradación, feed sano no vacío. No sustituir por [] silencioso|
|A11 P1 C M M|runner:45ss evita URL conocida y escribe dos destinos. Corrección omitida o crash intermedio|Versión por digest y reconciliación, carrera entre dos workers y consumidor. Nunca vaciar entrada antes de confirmar destino|
|A12 P1 C M M|growth_measurement:291–308 ordena menor edad, tope extra 6. Solo 4,4% observado 7d. Hipótesis de postergación, sin causalidad demostrada|Simular misma cuota por vencimiento más próximo y reservar servicio entre ventanas. Aumentar 7d sin reducir cobertura 24h ni violar límites|
|A13 P1 C M M|growth_measurement:106–168 omite flujos nuevos y conserva content_type del primer registro. kpis:43ss puede convertir faltantes a cero. ops_report:37–49 tolera sección fallida|Unificar IDs, procedencia y nulos. Fixture reel duplicado en dos estados, nuevo workflow y snapshot corrupto dan una pieza y calidad explícita|
|A14 P1 C M S|run_social_formats:55,77 marca success si un canal tuvo éxito. Fallo parcial invisible|Resultado por canal, parcial degraded. Un éxito y un rechazo no reenvían el éxito|
|A15 P1 C M S|WA 293 vencidos, wa_join_story:43–46 acepta destinos distintos. Grupos FB:104 Capital por fallback|Medir espera por causa, validar objetivo, no acelerar spam. Quiet hours, TTL, envío incierto y ubicación desconocida probados|
|A16 P1 C H M|Automatización con clientes no oficiales y versión Graph configurable. Riesgo de restricción|Revisión de condiciones, permisos y derechos antes de ampliar. Mock de bloqueo detiene cola. Sin evasión ni canary|
|A17 P1 C M M|9827 resúmenes iguales a excerpt, 17 cotejos parciales W06. Contexto circular no prueba valor|Piloto trazable ADR 4, evidencia primaria, método y corrección visibles. Rechazo humano impide distribución|
|A18 P1 C M M|158/175 historias repiten media y p95 de voz excede guía. VISUAL, V5:854–940|Control antes de locución, story sin recursos se acorta. Probar variedad semántica y sincronía, no solo pixel diff|
|A19 P2 C M M|PhotoTop compartido y hookStyle sin variantes reales. VISUAL V1|Probar registro con casos iguales, legibilidad y coste. No rotar solo color|
|A20 P2 C L S|Perfil línea 85 forzaba brief activo|Resuelto en rama 7b55248. Verificar apagado y restauración sin tocar weekly y servicio. Sin cambio operativo|
|A21 P2 H H S|No hay atribución local por seguidores. Gran alcance de espectáculos puede sesgar agenda|Cohortes ADR 5 y protección de utilidad. No incrementar cuota sin evidencia|
|A22 P3 H H L|Avatar, otra base y proveedor externo sin beneficio medido|Diferidos. Reabrir solo con prueba de comprensión, derechos y costo marginal justificado|

## MEDIUM · revisión sobre M0 sin despliegue

|ID|Cambio y alcance pendiente|
|---|---|
|A01|M0 aislado. SHA de procesos y hosting pendientes.|
|A02|Reserva en journal bajo flag, sin reintento incierto. Falta recuperación remota de v0 entre hosts.|
|A03|409 retenido. Estado, fecha e identidad. Piloto C2 con hash. Falta lectura canónica para convencionales.|
|A04|Se omiten seis campos internos y cuerpos de errores del evento. Falta auditoría histórica privada.|
|A05|Guarda de localidad y EF, hashtag y rectificación optativos. Faltan licencias por activo y equivalencia judicial amplia.|
|A06|Error de same_event retiene en cola. No ampliar a judicial sin validar política.|
|A07|Siete bases usan safe_get. Falta medir extracción en campo por origen.|
|A08|Huella de entrada y desagregación SDK en SQLite derivado. Faltan conciliación de factura y cobertura por artículo.|
|A09|Caption v3 por contenido con reserva. Ficha en sombra. Falta equivalencia factual y caché de otras etapas.|
|A10|RSS CRILAR 0 → 10 entradas. Verificar actualización continuada y cuerpo completo.|
|A11|Locks ordenados, cupo opcional por día y URL. Falta cubrir corte entre ficheros con consumo y cambios a igual URL.|
|A12|Reserva 7d opcional sin más consultas. Falta medir sesgo y cobertura.|
|A13|Formato tardío y T02 incorporados. Referencia 1554 + 122 = 1676 en M0. Sin reconstruir alcance.|
|A14|Resultado parcial degraded. Falta recuperación integral por canal tras caída.|
|A15|WA revalida destino y caducidad. Grupos FB requieren localidad explícita. Adhesiones ND.|
|A16|Kill switch FB probado con cero intentos. Permisos y clientes no oficiales a HIGH.|
|A17|Borrador sintético Python → MySQL, veinte notas web contrastadas estructuralmente. Sin serie verificada ni distribución.|
|A18|V5 agota fotos antes de repetir bajo flag. Falta comparación audiovisual final y gestión de voz larga.|
|A19|Papel, localidad, bloque, PremiumSlide y portada de reel QA. Pendientes contraste premium y revisión con contenidos variados.|
|A20|Brief apagado conservado. No alterado el calendario real.|
|A21|Saldo IG exacto si existen extremos. Atribución local y likes sin datos adecuados.|
|A22|Avatar y proveedores diferidos por diseño.|
