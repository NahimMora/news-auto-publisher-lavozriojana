# Corte HIGH-FINAL · 13/12/2026

[Instrucciones](../refactor/evidence/high-final/HF5.md). Sin programación, datos reales ni rama de métricas activa. En QA, con LVR_DATA_DIR temporal y sin .env, usar python scripts/weekly_private.py 2026-12-07 --folder RUTA_PRIVADA. El lunes es el primer día excluido. latest.json apunta al último cierre. index.json identifica por semana y revisión la carpeta con snapshot, manifiesto, editoriales, rendimiento y kit privado. Verificar READY y manifiesto antes de leer. Para corregir, conservar la anterior y pasar --revision 2. Misma semana y revisión con datos distintos debe fallar.

Lectura futura de C3 con --c3, WEBAPP_BASE_URL HTTPS y WEB_STATS_READ_KEY propia solo tras autorización. La tarea semanal del operador podría invocar ese comando al terminar el reporte existente. No hay subida de esa carpeta. No copiar staged, kit, índices ni registros de lectores a un repositorio público. Antes de aprobar cualquier agregado revisar diferencias entre semanas, supresión y cambios de método. Al revisar desde ChatGPT cotejar semana, período anterior, código, versión del diseño, cambios de cobertura y edad antes de atribuir resultados.

﻿# Memoria editorial · índice estable

## MEDIUM · 13/12 · histórico local

Entrada utils.weekly_export.collect_closed(lunes, carpeta_privada, page_views=()). Reutiliza lectura de ops_report, el inventario consolidado y las instantáneas de kpis. Intervalos locales semiabiertos de 7, 30 y 90 días con el lunes excluido y su período anterior disjunto. Datos derivados con la cobertura disponible, sin imputación de días faltantes. Antes de interpretar tendencias, verificar continuidad de archivos. Las llamadas usan instante UTC convertido por SQLite. Las solicitudes de fuentes usan la fecha de la tabla, cuya equivalencia local requiere validación. Los segmentos por edad de IG usan publicación desplazada diez días y mediana de alcance de observaciones de 7 a menos de 10 días. Se excluyen marcas preenvío en esa mediana. render_ms es la mediana de piezas con tiempo registrado. El saldo es diferencia de snapshots de cuenta, nunca atribuible a una nota. Las visitas requieren datos C3 compatibles de dos semanas. No se suman períodos móviles.

[Ejemplo sintético](synthetic/2026/W49/snapshot.json) · [Editorial](synthetic/2026/W49/EDITORIAL_REPORT.md) · [Rendimiento](synthetic/2026/W49/PERFORMANCE_REPORT.md). Los tres archivos se congelan por semana y se consideran completos sólo con READY. No se activó ningún cron. Si se interrumpe la escritura, repetir con la misma entrada. Un resultado diferente genera conflicto. Este subconjunto interno semanal no implementa el contrato público completo que se describe debajo. Nunca exportar automáticamente al repositorio de informes. Falta la revisión humana de cobertura, supresión complementaria entre ventanas y método de costos. No hay rama pública de cortes.

## Diseño histórico HIGH

Estado 12/12/2026: diseño HIGH, sin automatización ni rama de informes creada. [Baseline](../refactor/evidence/01-BASELINE.json) · [informe y definiciones](../refactor/evidence/01-HIGH-REPORT.md) · [contrato web C3](../refactor/evidence/CONTRACT.md). Punto de entrada futuro en la rama pública analytics-weekly, ruta docs/analytics/INDEX.md. No usar enlaces de latest como si ya hubiera datos publicados.

## Árbol y algoritmo

- docs/analytics/latest.json contiene versión, semana ISO, rutas relativas y hashes de último conjunto completo. Historial append-only docs/analytics/YYYY/Www/{snapshot.json,EDITORIAL_REPORT.md,PERFORMANCE_REPORT.md}. Comparaciones en docs/analytics/YYYY/Www/comparisons.json. Corregir con sufijo -r2 y supersedes, nunca sobrescribir semanas.
- Enlazar desde docs/CURRENT_STATE.md al índice al integrar. Mantener la serie HIGH como corte metodológico separado. En el índice histórico figurarán semana, cobertura, enlace a cada documento y estado de revisión, aun cuando haya nulos.
- Reusar utils/ops_report.collect/build(days=7,use_ai=False), kpis.py, growth_measurement y export C3 de web. Separar cálculo de envío, alertas y mark_sent. Ninguna salida HTML, logs o facts completa del reporte privado se copia. Lunes después del cierre local, una reserva por semana y versión. Congelar corte, validar, renderizar Markdown desde JSON y publicar conjunto atómico solo tras revisión humana y autorización del mecanismo. Reintento recupera el snapshot congelado. Mismo digest → no-op. Diferente contenido → retener para revisión. Si falla push conciliar SHA remoto antes de repetir. No hay cron, envío ni push de informes en HIGH.
- Comparación de 7/30/90 días contra período anterior disjunto del mismo largo con cobertura, método y madurez idénticos. Sin historia suficiente devolver null, no cero. Semana de publicación y de observación diferenciadas. Para 7d publicar cohortes maduras con desfase indicado. Zona America/Argentina/La_Rioja, intervalo [from,to). No llamar alcance único a sumas entre piezas.

## Esquema weekly.1

Ejemplo sintético previo a habilitación:

    {"schema":"weekly.1","week":"2026-W49","zone":"America/Argentina/La_Rioja","from":"2026-11-30T00:00:00-03:00","to":"2026-12-07T00:00:00-03:00","generatedAt":"2026-12-07T04:00:00Z","versions":{"collector":"1","definition":"1"},"metrics":[{"key":"ig.likes","source":"graph","unit":"count","age":"24h","observed":0,"eligible":100,"value":null,"quality":"unavailable"}],"comparisons":[{"key":"ig.likes","days":7,"previous":null,"delta":null}],"alerts":["missing_metric"]}

Registro de pieza **privado** piece.1 en artefactos existentes, una fila por pieceId, canal, cohorte y revisión, unión privada a articleId y mediaId. Ejemplo:

    {"schema":"piece.1","articleId":"demo-01","pieceId":"demo-01-ig","revision":1,"workflow":"automatic","channel":"ig","category":"sociedad","source":"demo","scope":"local","locality":null,"format":"image","template":"service","version":1,"variant":"control","hook":"consequence","postedAt":null,"mediaId":null,"ageHours":null,"reach":null,"likes":null,"costUsd":null,"outcome":"simulation"}

Conservar versión de reglas, motor y fallback, duración y costo de producción, bucket horario, estado, evidencia terminal y causa de omisión. Sin texto libre, datos personales o identificadores de lectores. Los identificadores internos de pieza nunca pasan a weekly.

**Lista positiva cerrada** en el objeto y todos los niveles. Campos exactamente como el ejemplo, con fechas ISO, conteos no negativos salvo saldo/delta, proporciones con denominador y cobertura explícitos, enum de método/fuente/unidad/edad/calidad y códigos de alerta cerrados. Métricas candidatas permitidas por versión previa revisión:

|Origen|Agregados y límites|
|---|---|
|IG/FB|Saldo de snapshots de cuenta, likes, alcance por pieza p50, participación agregada de La Rioja con población elegible especificada, no seguidores, compartidos, guardados, completitud sobre inicios. Por plataforma, formato y edad comparables si hay muestra|
|WA y web|Envíos confirmados, vencidos, clics de CTA etiquetados, altas solo si verificables. PageView filtrada y sesiones separadas, tráfico orgánico, social y referral por catálogo. Sin UTM cruda|
|Scrapers y editorial|Volumen, fallos, latencia, dedup, actualizaciones, correcciones, cobertura de fuentes, rechazos y recuperación. Sin cuerpos ni títulos|
|Recursos|Llamadas, tokens estimados separados, latencia, render p50/p95, tasa de fallos, por pieza y canal. USD, factura y costo por resultado solo internos salvo autorización agregada específica|
|Monetización|Disponibilidad y método de impresión servida/visible y clic. Sin leads, ingresos ni condiciones comerciales|

No enviar IP ni hashes, teléfonos, claves, IDs, URLs de tracking, texto de error, borradores ni cruces identificables. Suprimir celdas pequeñas (mínimo inicial 10 y supresión complementaria cuando pueda despejarse), sin granularidad de usuarios. Rechazar claves extra, inyección en etiquetas, texto libre, números no finitos, enlaces externos en Markdown y archivos mayores a 256 KiB. Fixtures obligatorias: secreto anidado, campo desconocido, diferencia de subtotales, archivo grande, semana repetida y caída parcial. Fallar cerrado. Retención propuesta 120 días por pieza y 400 de agregados privados diarios según kpis, revisar backups y logs aparte, sin limpieza automática. Repositorio público es persistente.

## Ficha para anunciantes · privada hasta revisión

Período, zona, plataforma y método, cobertura, audiencia agregada de La Rioja cuando disponible, seguidores inicial/final, alcance típico por formato y edad con n e IQR, inventario identificado como publicitario, impresiones servidas y visibles separadas, clics y limitaciones. En el corte HIGH solo se puede respaldar el saldo IG +2249 de 30 días y las estadísticas de muestra del informe, sin alcance único mensual ni geografía demostrada. No inferir retorno ni proponer tarifa con esos datos. Separación comercial/editorial también para pauta institucional.
