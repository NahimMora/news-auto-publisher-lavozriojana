
## M1 · proteger confirmaciones, canales, caché y datos públicos

Desde d2c546d. check.py reproduce 1 POST en vez de 3, localidad ajena detectada y once fuentes rechazadas. m0_check.py con mocks verifica corrección de caption, cero envíos con FB apagado y degraded parcial. Se separó el mock de fallo FB del caso de canal apagado. 409 sin prueba de revisión, 5xx y red incierta requieren conciliación por journal antes de reencolar. Se mantiene 429. No se implementó reserva durable ni índice de idempotencia. Escalar C2 a HIGH con migración aprobada y MySQL aislado. No desplegar.

## M2 · recuperar RSS, inventario de formatos y trazabilidad

CRILAR, GET público acotado 200. XML con espacios iniciales produjo ParseError y al quitar prefijo se leyeron 10 ítems. Se conservan fallos de XML inválido. safe_get en índices y notas de siete bases. 43 pruebas focalizadas OK tras corregir dos regresiones de aclaración provincial. Ficha derivada en sombra EDITORIAL_CARD_SHADOW apagada, sin inferir geografía. Golden valida procedencia, no calidad de modelo. Contexto de artículo durante processor e intento en caption y web. Faltan correlación global, precio real, revisión semántica y caché transversal. Se incorporan reels con marca preenvío y variante T02 prospectiva, sin imputar alcance pasado.

## M3 · revalidar destino, vigencia y localidad antes de distribuir

WhatsApp vuelve a verificar edad y horario tras pausa y miniatura. Invitación por defecto al canal, grupo solo con WA_JOIN_DESTINATION=group. Grupos FB ya no deducen Capital solo por provincia. Primer ensayo 112/113, una fixture dependía de esa inferencia. Ahora comprueba exclusión y utiliza ciudad explícita para cupos. 113/113 OK (test_whatsapp, test_fb_groups, test_social_formats, test_format_reels). No se probó envío ni se cambió endpoint. Mantener IDs, pausas y bloqueo ante resultado ambiguo. Revisión de permisos y estado nativo queda en HIGH.
