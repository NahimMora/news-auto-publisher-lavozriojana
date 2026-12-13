# Dictamen del apartado 8

**APTO PARA REVISIÓN / NO APTO PARA DESPLIEGUE.** El cambio editorial está integrado y probado con respuestas sintéticas. No se evaluó Gemini en vivo. La [matriz de bloqueos](../FINAL-HIGH-REVIEW.md) permanece vigente. Sin cambios en main, perfiles efectivos, cron, servicios operativos o permisos. Cero publicaciones externas, mensajes, llamadas pagas o solicitudes de revisión a Google.

## Qué cambió en código

El [diff del emisor](https://github.com/NahimMora/news-auto-publisher-lavozriojana/compare/3718acfbcc274c7992eb3aed14db2ead38737b33...0c56e47210ef8f62ee6f132466561b78939fffef) modifica las instrucciones que realmente llegan al modelo, JSON, límites, selección de fragmentos, validación, caché, transferencia, composición por destino y renderer. [Detalle de prompts](PROMPTS-BEFORE-AFTER.md) y [recorrido](FLOW.md). Se descartaron un redactor por red, otra base, hashtags por dominio y el score del propio generador como pase de calidad. Se mantuvieron clasificación legacy, fuentes, validadores, reserva y revisión humana de investigaciones. El [ajuste web](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/editorial-close/WEB-REVIEW.md) evita perder información útil en la bajada. Los materiales internos no integran el DTO público.

## Comparación controlada

|Medida|3718acf|0c56e47|
|---|---:|---:|
|Respuestas defectuosas rechazadas por el parser combinado|1/16|16/16|
|Mismo conjunto sin el nuevo requisito topic|1/15|15/15|
|Controles válidos aceptados|2/2|2/2|
|Titular desactualizado en dos cierres largos|2/2|0/2|
|Etiqueta local injustificada en cuatro casos de riesgo|4/4|0/4|
|Pregunta genérica en captions propios simulados|29/29|0/29|
|Secuencia fija de los tres emojis de párrafo|29/29|0/29|
|Mediana de caracteres de titular|36,5|31,5|
|Mediana de caracteres IG|234|39|
|Terminación con puntos suspensivos en salida social o titular|0/29|0/29|
|Llamadas simuladas de contenido por 30 entradas|65|65|
|Tokens aproximados de entrada y salida|34.965 y 4.616|34.855 y 2.583|
|USD de escenario por lote|0,015665|0,012588|

Los ensayos de rechazo usan la misma salida para cada parser. Que el anterior admitiera una entrada no demuestra que se hubiera publicado. Se rechazaron las mutaciones de cifra, cita, atribución, negación, lugar, estado judicial, modalidad y rectificación. Se probaron también el tope de 100, la validación gráfica de 80 y el corpus histórico de 30 controles de reglas. No se identificó una escalada en los ejemplos candidatos probados. Ningún filtro léxico garantiza fidelidad universal. Los puntos suspensivos son un indicador parcial de truncamiento, no detectan todo corte.

En [las piezas](SAMPLES.md) se dieron las mismas fuentes a ambos programas y respuestas escritas a mano para ilustrar cada perfil. Para las correcciones la respuesta simulada depende de que llegue el último párrafo. En control el molde, el CTA y parte de la repetición están introducidos deliberadamente por el fixture. Por eso la caída de esos porcentajes no es una mejora demostrada del modelo. La nueva versión también tiene límites visibles. 21/29 captions de una sola línea y 26/29 planes de registro sin foto. En 01, 11 y 16 un texto corto dejó fuera un beneficio o condición de interés. La reutilización de la bajada recupera la gratuidad en 01. El servicio y la actualización deben juzgarse con su vigencia y fuente. El aporte original del ejemplo de datos es solo un ejercicio de recuento. No se puntúa autoría ni se promete AdSense.

El lote fuerza 30 combinadas, 29 respuestas sociales y seis artículos para poder comparar. No es la mezcla de un ciclo real. En un recorrido independiente una noticia con web confirmada usó dos respuestas y ninguna adicional para derivados. El video sí redactó caption anticipado. En [RESULTS](RESULTS.json), por llamada se aproxima cada lado con caracteres divididos por cuatro y redondeados hacia arriba. Las salidas JSON simuladas incluyen escapes. Escenario de lista del repositorio en [ai_usage.py](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/utils/ai_usage.py), Gemini 3.1 Flash Lite, USD 0,25 y 1,50 por millón. No hay conteo del SDK, factura, costos de hosting, pensamiento ni ahorro acreditado. Se mantiene el objetivo conjunto de USD 10–15 al mes.

## Fallos observados y corrección

- El compactador quitaba eventPlaces vacío. Se conserva la forma interna completa de la ficha. La cola también perdía caption_deferred, lo que impedía la llamada bajo demanda. Ahora se verifica tras dos normalizaciones.
- Un antecedente atribuido forzaba la misma atribución para un hecho independiente y la preposición delante de un lugar parecía un nombre propio. Se ajustaron ambos falsos positivos. La fuente de una oficina en Mendoza con sede en Chilecito exigió evitar la sede como lugar del hecho.
- El primer SSR omitía el préstamo gratuito. Los doce renders corregidos conservaron el contenido, sin elementos vacíos detectados ni desborde a 360 px. La primera placa de servicio repetía el horario en la bajada. El [render final](agenda.png) conserva el requisito del documento. La deduplicación de WhatsApp se verifica por hora, localidad, requisito y enlace.
- La cola recupera same_event indeterminado como fallo controlado antes de redactar. En el ejercicio se agotaron tres intentos para esa entrada, sin afectar la noticia ya confirmada. Los dobles de proveedor y transporte no habilitan destinos.

## Pruebas reproducibles

Usar clones limpios de la rama y un clon adicional del control fijado en 3718acfbcc274c7992eb3aed14db2ead38737b33, sin archivos de credenciales. Python 3.10, dependencias del proyecto y Remotion instalado. Mantener observe con canales apagados y directorios LVR temporales. Ejecutar desde la raíz del autopublicador.

~~~powershell
$dir = "docs/refactor/evidence/high-final/editorial-close"
python "$dir/compare.py" control RUTA_CLON_3718ACF
python "$dir/compare.py" candidate
python "$dir/measure.py"
python "$dir/journey.py" --render
python -m unittest tests.test_editorial_close tests.test_final_editorial
python -W error::DeprecationWarning -m unittest discover tests -v
python -m compileall -q .
python cli.py doctor --scope core --json
python cli.py run-once --dry-run --json | Out-File -Encoding utf8 "$env:TEMP/lvr-cierre-qa.json"
python scripts/verify_ci_safety.py --dry-run-json "$env:TEMP/lvr-cierre-qa.json"
~~~

Resultado Windows · 1.556 pruebas en 60,247 s, 17/17 E2E, doctor core y compilación código 0, production_calls=false. [Pruebas dirigidas](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/0c56e47210ef8f62ee6f132466561b78939fffef/tests/test_editorial_close.py). Node local con Prisma y MySQL descartable, 69/69, build 32/32, tipos y lint OK. [Reproducción web](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/editorial-close/WEB-REVIEW.md). La hora, la fecha mostrada y los identificadores efímeros de QA pueden variar.

## Límites y reversión

Una autorización futura específica para un ensayo de modelo permitiría congelar parámetros y tarifa, intercalar los mismos 30 casos, guardar respuestas privadas y metadatos de tokens por intento, y aplicar la rúbrica ciega de [SAMPLES](SAMPLES.md). Someter a editor humano cualquier discrepancia, revisar especialmente negaciones, topónimos homónimos, acusaciones y omisiones útiles. No se solicitaron servicios externos para este corte.

Ante un desvío, pausar nuevas altas de la variante, inventariar piezas por ID y revisión y conciliar reservas sin repetir envíos. Conservar las fichas y la caché separada. Desactivar EDITORIAL_INTENT_V2, EDITORIAL_DESIGN_V3 y EDITORIAL_BLOCKS_ENABLED en el candidato según corresponda. No degradar una investigación a envío legacy, no borrar votos ni descartar revisiones. Las credenciales, SHA de hosting, derechos y aceptación productiva siguen bloqueados.
