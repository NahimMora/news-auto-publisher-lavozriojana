# Revisión conjunta · 13 de diciembre de 2026

**APTO para revisión técnica. NO APTO para despliegue coordinado.** La rama base/refactor-editorial-2026-12-m0 reúne las entregas de M1 a M5 y la verificación LOW. Quedan implementaciones parciales y decisiones reservadas a HIGH. No hubo merge, despliegue, reinicio operativo ni publicación. Los resultados locales no identifican la versión que atiende tráfico.

## Cómo auditar

1. Revisar [decisiones](02-ADR.md), [inventario local](03-FILES.md), [QA](03-LOW-REPORT.md) y [contrato](contract.json). Las cifras de LOW corresponden a los commits de QA del pie. El commit posterior solo cierra la documentación.
2. Contrastar [Python](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/02-MEDIUM-REPORT.md) y [web](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/02-WEB-REPORT.md) en orden cronológico. Los dictámenes posteriores prevalecen, en particular reserva local, MySQL y compilación. Ver [resultados Python](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/02-RESULTS.json) y [web](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/02-WEB-RESULTS.json). lowStarted=false describe el corte MEDIUM.
3. Partir de las prioridades de [M0](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/M0-REVIEW.md) y [M0 web](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/M0-WEB.md). Los P0 bloquean la salida afectada. Cada fila distingue cobertura y deuda. Una prueba verde solo alcanza al escenario ensayado.

|Prioridad|ID|Estado comprobado y trabajo pendiente|
|---|---|---|
|P0|A01|M0 aislado. SHA de procesos y hosting pendientes.|
|P0|A02|Reserva en journal bajo flag, sin reintento incierto. Falta recuperación remota de v0 entre hosts.|
|P0|A03|409 retenido. Estado, fecha e identidad. Piloto C2 con hash. Falta lectura canónica para convencionales.|
|P0|A04|Se omiten seis campos internos y cuerpos de errores del evento. Falta auditoría histórica privada.|
|P0|A05|Guarda de localidad y EF, hashtag y rectificación optativos. Faltan licencias por activo y equivalencia judicial amplia.|
|P0|A06|Error de same_event retiene en cola. No ampliar a judicial sin validar política.|
|P0|A07|Siete bases usan safe_get. Falta medir extracción en campo por origen.|
|P0|A08|Huella de entrada y desagregación SDK en SQLite derivado. Faltan conciliación de factura y cobertura por artículo.|
|P0|A09|Caption v3 por contenido con reserva. Ficha en sombra. Falta equivalencia factual y caché de otras etapas.|
|P0|A14|Resultado parcial degraded. Falta recuperación integral por canal tras caída.|
|P0|A16|Kill switch FB probado con cero intentos. Permisos y clientes no oficiales a HIGH.|
|P0|W01|Transacción completa, identidad única solo piloto, dos revisores, rollback y redirecciones A→C. Falta garantía convencional.|
|P0|W02|Proyección explícita y serialización JSON-LD. Verificar alcance histórico y SSR.|
|P0|W03|Roles y cookie 900 s optativos. Parche Next 14.2.35. Falta salto soportado, identidades individuales y revisión HIGH.|
|P1|A10|RSS CRILAR 0 → 10 entradas. Verificar actualización continuada y cuerpo completo.|
|P1|A11|Locks ordenados, cupo opcional por día y URL. Falta cubrir corte entre ficheros con consumo y cambios a igual URL.|
|P1|A12|Reserva 7d opcional sin más consultas. Falta medir sesgo y cobertura.|
|P1|A13|Formato tardío y T02 incorporados. Referencia 1554 + 122 = 1676 en M0. Sin reconstruir alcance.|
|P1|A15|WA revalida destino y caducidad. Grupos FB requieren localidad explícita. Adhesiones ND.|
|P1|A17|Borrador sintético Python → MySQL, veinte notas web contrastadas estructuralmente. Sin serie verificada ni distribución.|
|P1|A18|V5 agota fotos antes de repetir bajo flag. Falta comparación audiovisual final y gestión de voz larga.|
|P1|W04|Sitemap hasta 45000 y fallo explícito. Falta partición y verificación en Search Console.|
|P1|W05|H1 y JSON-LD alineados. Edición solo de flags conserva updatedAt. Pendiente fecha editorial independiente.|
|P1|W06|20 nuevas lecturas, 2 cotejos institucionales parciales. No prueba originalidad ni cumplimiento AdSense.|
|P1|W07|Dos solicitudes simultáneas, una vista. C3 semanal privado limitado por proceso. Falta prueba de carga y cobertura.|
|P1|W08|Clic valida banner vigente, filtra bots conocidos. Sin medición de visibilidad ni certificación de facturación.|
|P1|W09|Consentimiento explícito en API y default false solo en QA. Históricos intactos, política de retención a HIGH.|
|P1|W10|Borrador privado, preview y voto por revisión con claves distintas. Falta edición con revisión posterior y permisos de hosting.|
|P2|A19|Papel, localidad, bloque, PremiumSlide y portada de reel QA. Pendientes contraste premium y revisión con contenidos variados.|
|P2|A20|Brief apagado conservado. No alterado el calendario real.|
|P2|A21|Saldo IG exacto si existen extremos. Atribución local y likes sin datos adecuados.|
|P2|W11|Fuentes a 320/360/768 sin desborde en fixture. Falta página completa, zoom y lector.|
|P3|A22|Avatar y proveedores diferidos por diseño.|
|P3|W12|Diferida nueva plataforma.|

## Qué cambió y qué se puede medir

- Confirmación incierta del CMS de tres intentos a uno en mocks. La reserva sobrevive a la rotación del journal. No habilitar reintentos por coincidencia de título. Conservar v0 para notas convencionales. C2 v1 queda limitado al piloto con revisión por huella. Roles separados y conflicto explícito antes que sobrescribir una revisión. C3 v1 solo admite semanas cerradas y lectura privada.
- [Prueba a 360 px](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/low-360.png) con bajada obligatoria en papel. [Reel sintético](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/reel-qa.mp4) de 174 cuadros sin audio. En 540×675, p50/p95 en ms de 5838/6010 en frío (3) y 899/997 en caliente (9). Ver [frío](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/cold.json) y [servidor](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/bench.json). Muestras pequeñas con procesos diferentes. No extrapolar a producción.
- [Fuentes antes](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/antes.png) y [después](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/despues.png), 482 a 320 px de ancho de documento a 320 px. Veinte lecturas web con un H1 y una fuente por nota, dos contrastes institucionales parciales. Para evaluar AdSense faltan comprobar originalidad, derechos de imágenes, atribución, rectificaciones, navegación accesible, consentimiento y separación visible de pauta. Sin aprobación acreditada. Una impresión servida no demuestra visibilidad.
- [Scrapers y fuentes](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/SOURCES.md). CRILAR pasó de error de parseo a diez entradas en una lectura. Comparar a futuro entradas válidas, extracción completa y duplicados por origen. La descarga oficial de clima no quedó verificada (404/403). Mantener el borrador sintético fuera de distribución.

## Presupuesto y seguimiento

[Base HIGH](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/01-BASELINE.json), fin exclusivo 12/12/2026 00 h de Argentina. En 30 días, 13.603 llamadas, 12.671 exitosas. Para reproducir el escenario usar ai_by_stage y DEFAULT_PRICES de utils/ai_usage.py por modelo. Multiplicar entrada y salida informadas por sus precios respectivos por millón y sumar los tramos disponibles. 15.373.336 de entrada y 3.941.081 de salida arrojan USD 11,39. Agregar aparte 826.985 de entrada estimados aporta USD 0,21. Proyección conjunta sin redondeos intermedios a idéntico volumen y mezcla, USD 11,59 por 30 días frente al objetivo de 10–15. Factura observada ND. Conciliar faltantes, precios, caché y audio antes de afirmar gasto o ahorro. Sin llamadas nuevas de IA para medir.

[Memoria](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/analytics/INDEX.md) · [simulación](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/week.synthetic.md). Conservar versión, canal y denominador por cohorte. No sumar ventanas superpuestas ni comparar una semana C3 con una ventana móvil desplazada. Diferenciar ausencia de datos de cero y suprimir grupos pequeños y complementos. Evaluar solo después de una activación autorizada.

|Plazo|Referencia e indicador|
|---|---|
|7 días|IG +162 con 8 puntos diarios. Comparar extremos exactos y cobertura contra período previo. Revisar cola, fallos, duplicados y correcciones por canal diariamente.|
|30 días|IG +2249 con 31 puntos. Comparar mediana de likes por pieza a edad fija y likes sobre alcance con pares completos y alcance positivo. Base de likes ND. En M0 1554 + 122 = 1676 registros de referencia. Cobertura madura a siete días 51/1255 (4,1 %). Sin imputación.|
|90 días|70 puntos sin inicio exacto, saldo ND. Pedir geografía agregada oficial con denominador y fecha, separar La Rioja de usuarios sin ubicación conocida. Proporción local, retención y adhesiones WA ND. Clics y hashtags no acreditan residencia ni altas.|

## Orden condicionado y reversión

1. HIGH y operador deben identificar procesos y hosting por SHA, resolver soporte de Next, autorización personal, proveedores, privacidad histórica y derechos. Probar recuperación por canal, idempotencia entre hosts y confirmación canónica de v0. Exigir revisión factual y judicial antes de ampliar las guardas.
2. Aprobar y versionar el DDL del piloto y consentimiento fuera de prisma/qa. Repetir backup y restauración en entorno representativo, validar roles, permisos, compatibilidad v0 y rechazo de duplicados. La prueba local con cuatro migraciones y restauración separada no autoriza migraciones reales.
3. Solo con autorización posterior, receptor web compatible primero y emisor después, flags de [ADR](02-ADR.md) apagados. Verificar respuesta, lectura, preview y rollback por canal antes de habilitar uno por vez. Mantener apagado el brief. El preflight CMS de lectura sigue pendiente. No programar exportación pública.
4. Ante estado ambiguo, filtración, duplicado o pérdida de precisión, suspender nuevos envíos, conservar reservas y journal, conciliar identificadores y estados. Desactivar la función y volver al binario validado sin borrar tablas, retroceder colas ni reemitir automáticamente. La reversión operativa completa no se ensayó.

## Trazabilidad

### Autopublicador

- HIGH [4e217ad1c324af46d33dfbf2cd21f0685db75d45](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/4e217ad1c324af46d33dfbf2cd21f0685db75d45)
- M0 [d2c546dbcd6c62068be65c940c8f486a3661d0fd](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/d2c546dbcd6c62068be65c940c8f486a3661d0fd)
- MEDIUM [533c87f6291468ff6bedf742d60bdad755715869](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/533c87f6291468ff6bedf742d60bdad755715869)
- LOW QA [4332224eb27d1a9897729f0beee0fac7d936a17b](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commit/4332224eb27d1a9897729f0beee0fac7d936a17b)

[Todos los commits](https://github.com/NahimMora/news-auto-publisher-lavozriojana/commits/base/refactor-editorial-2026-12-m0) · [Diff desde M0](https://github.com/NahimMora/news-auto-publisher-lavozriojana/compare/d2c546d...base/refactor-editorial-2026-12-m0)

### Web

- HIGH [c89d0f3adbe4683d1b738d2470ce57f9f400acd4](https://github.com/NahimMora/lavozriojana-news-app/commit/c89d0f3adbe4683d1b738d2470ce57f9f400acd4)
- M0 [89adbf5fd62341c824ac2f67443bd6cb8d650560](https://github.com/NahimMora/lavozriojana-news-app/commit/89adbf5fd62341c824ac2f67443bd6cb8d650560)
- MEDIUM [717adab2747c3a2a0e4f44764fb0949237438300](https://github.com/NahimMora/lavozriojana-news-app/commit/717adab2747c3a2a0e4f44764fb0949237438300)
- LOW QA [0ff1fb6677f9b0de4d06e9f02d519d283c538f75](https://github.com/NahimMora/lavozriojana-news-app/commit/0ff1fb6677f9b0de4d06e9f02d519d283c538f75)

[Todos los commits](https://github.com/NahimMora/lavozriojana-news-app/commits/base/refactor-editorial-2026-12-m0) · [Diff desde M0](https://github.com/NahimMora/lavozriojana-news-app/compare/89adbf5...base/refactor-editorial-2026-12-m0)
