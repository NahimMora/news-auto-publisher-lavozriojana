
## M1 · proteger confirmaciones, canales, caché y datos públicos

Desde d2c546d. check.py reproduce 1 POST en vez de 3, localidad ajena detectada y once fuentes rechazadas. m0_check.py con mocks verifica corrección de caption, cero envíos con FB apagado y degraded parcial. Se separó el mock de fallo FB del caso de canal apagado. 409 sin prueba de revisión, 5xx y red incierta requieren conciliación por journal antes de reencolar. Se mantiene 429. No se implementó reserva durable ni índice de idempotencia. Escalar C2 a HIGH con migración aprobada y MySQL aislado. No desplegar.
