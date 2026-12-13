# Cierre editorial · 13 de diciembre de 2026

**Implementado y probado en clones aislados. Producción sigue bloqueada.** La salida requiere autorización y los controles del [plan progresivo](DESPLIEGUE.md). No se cambió main, el checkout operativo, los canales, el hosting ni la configuración efectiva. Las únicas llamadas pagas solicitadas fueron pruebas de Gemini con ficción identificada. No se envió contenido al CMS, a Meta ni a WhatsApp.

[Imagen comparativa en tamaño completo](comparacion.jpg) · [Taller](reel0.mp4) · [Senda](reel1.mp4) · [Tango](reel2.mp4) · [Resumen](edicion.mp4)

![Ocho noticias antes y después, tres portadas y trece fotogramas](comparacion.jpg)

## Qué cambió

[Diff del emisor](https://github.com/NahimMora/news-auto-publisher-lavozriojana/compare/05b7681b49016cb8d18844111610301d419362d2...446a18ba8d860557eb2a49a41b20b27edd513bc3) · [Pruebas](https://github.com/NahimMora/news-auto-publisher-lavozriojana/blob/446a18ba8d860557eb2a49a41b20b27edd513bc3/tests/test_release_editorial.py) · [Receptor y reproducción web](https://github.com/NahimMora/lavozriojana-news-app/blob/1ca343f59ccbc6a017c1b8673bcdfe4ea31e7358/docs/refactor/evidence/high-final/release-ready/README.md)

1. Un párrafo de más de 860 caracteres podía quedar reducido a una frase. Ahora se conservan oraciones completas, con prioridad para correcciones, apertura y cierre. Se evitan repeticiones exactas y se mantienen las cotas de 860 por bloque, 12 bloques y 3.200 caracteres. Una rectificación que no cabe bloquea la pieza. La selección sigue siendo parcial si se supera el presupuesto de texto.
2. Los redactores recibieron instrucciones sobre alcance, condiciones y detalle útil. Se exige el catálogo literal para tema y categoría. La web no entrega al modelo el contexto operativo de redacción como si fuera la fecha del hecho. Si el cierre tiene entre 421 y 840 caracteres, se busca una separación en oraciones para pasar una parte al cuerpo. Si no cabe, se rechaza. Ambos fragmentos pasan las mismas validaciones.
3. El caption puede reaprovechar la bajada complementaria de la misma revisión web en todos los perfiles distribuibles. Se verifica procedencia, evidencia, truncamiento y redundancia. Un eco literal de la placa con más de un fragmento ya no basta. Las revisiones reciben orientación según el error sin aumentar el número de intentos. Se controla la introducción de entidades, etapas o calificativos sin respaldo y se distingue una fuente declarada de un actor del hecho.
4. Se conectó la orientación real antes de reservar la plantilla. El selector aprovecha fechas, resultados, citas literales y detalles complementarios. Se conserva el trato sobrio en judiciales, la reserva por revisión y el control de licencia. Una variante incompatible no se reemplaza silenciosamente. Ningún cambio de contrato, almacenamiento, motor o permiso.

## Extensión y contenido

|Caso de un párrafo largo|Caracteres de evidencia E → F|Palabras del cuerpo de Instagram E → F|Información recuperada|
|---|---:|---:|---|
|31 · Biblioteca|39 → 834|41 → 144|Sala infantil, credencial, buzón y excepción para revistas|
|32 · Registro|39 → 826|33 → 138|Cierre a las 13, rampa, conservación del turno y operación excluida|
|33 · Feria|44 → 836|45 → 137|Plazo, cupo, documentación, autorización familiar y transporte|

La mediana de esos tres cuerpos pasó de 41 a 138 palabras. En las 29 entradas principales con redes, muchas de solo dos frases, la mediana cruda bajó de 38 a 26. Los saltos de línea pasaron de 1 a 9 textos. Se priorizó completar hechos disponibles, sin imponer mínimos que favorezcan el relleno. El desarrollo adicional está demostrado en los tres casos largos y no se extrapola a todas las fuentes. Esos casos tienen más datos que sus versiones cortas. La comparación E contra F usa exactamente la misma entrada larga en cada par.

## Resultados con Gemini real

[Titulares](title.md) · [Instagram](ig.md) · [Web](web.md) · [Prompts exactos](prompts.json) · [Respuestas por intento](gemini.json) · [Métricas](results.json) · [Revisión por pieza](review.json)

|Serie|Titular y clasificación|Instagram|Web|
|---|---:|---:|---:|
|A · 05b7681 inmediato anterior|3/30|16/29|0/8|
|B · Primera redacción|5/30|10/29|0/8|
|C · Catálogo y precisión|22/30|18/29|1/8|
|D · Candidato|26/30|18/29|4/8|
|E · Misma base con párrafo largo|—|2/3|0/3|
|F · Candidato con párrafo largo|—|3/3|2/3|
|G · Una revisión de los rechazos D y F de redes y web|—|9/11|5/5|

La tabla cuenta respuestas que pasan los validadores. Un tema fuera de catálogo invalida toda la combinada aunque el título sea legible. Los controles A y E se evaluaron con su checkout. B, C, D, F y G se reprodujeron con los validadores finales. [Controles](scores-AE.json) y [candidatos](scores-BCDFG.json) incluyen errores. En filas donde el parser rechazó el formato antes del conteo, cero palabras indica ausencia de cuerpo validado. Ver el JSON crudo para el texto real. La comparación no es ciega ni atribuye causalidad a un solo cambio.

Tras una revisión como máximo en redes y web se aceptaron **30/32 captions y 11/11 artículos**. Las 11 salidas fueron verificadas contra el esquema y la huella web sin publicarlas. Quedaron fuera los captions 18 y 29. El 18 conserva una negación reformulada que la regla conservadora rechaza. El 29 vuelve a mencionar las 08:00 descartadas. En la combinada se apartaron 4, 18, 19 y 20 por atribución, negación o cambio de modalidad. No se ensayó en vivo el redactor separado de respaldo. No usar los rechazos como textos terminados.

El control también permite ver limitaciones. En el 31 el modelo atribuyó una motivación sin evidencia. En el 3 apareció Registro Civil cuando la fuente decía registro. En el 9 supuso un ganador local. En el 11 confundió sede con organizador. Se corrigieron instrucciones y controles, sin garantía de detección universal. Sigue siendo posible que pasen redundancias, tiempos relativos o inferencias sutiles. El segundo intento web 11 repite el dato del traslado. Requiere lectura humana. El juicio automatizado no acredita calidad editorial, aprobación de AdSense ni seguridad de una publicación real.

## Método y costo

- Se usaron las [30 entradas sintéticas](../editorial-close/corpus.txt), ocho ampliaciones y tres variantes largas de [prepare.py](prepare.py). Se aisló cada tarea con la misma clasificación de fixture para redes y web. No se encadenaron errores del titular a las siguientes muestras. Se excluyó la investigación 6 de distribución social. El ensayo compara con el estado posterior al apartado 8 y anterior a este cierre. El histórico 3718acf permanece en [la comparación anterior](../editorial-close/00-INDEX.md).
- Solicitudes REST de texto a gemini-3.1-flash-lite, JSON, pensamiento mínimo, sin herramientas. Temperatura y salida máxima según tarea, 0,5 y 260 para combinada, 0,6 y 700 para redes, 0,35 y 1.800 para web, 0,55 en revisión web. A y B intercaladas, C y D posteriores, E y F intercaladas. G responde al diagnóstico del primer intento mediante [revision.py](revision.py). Los ensayos usan los mensajes del cliente capturados en cada corte y transporte REST acotado. No se midieron reintentos implícitos del SDK. Se congelaron los pedidos originales, incluidas repeticiones en las muestras 5 y 29 anteriores a la deduplicación final.
- 296 solicitudes con término STOP, 284.441 tokens de entrada y 39.011 de salida, sin tokens de pensamiento reportados. [Tarifa estándar de texto](https://ai.google.dev/gemini-api/docs/pricing) de USD 0,25 y USD 1,50 por millón, respectivamente. **USD 0,12962675 estimados de un tope de USD 0,50**. La factura, impuestos y descuentos no se verificaron. No presupone ahorro.
- Se reservaron antes de cada solicitud los bytes del JSON más 1.024 como cota de entrada y la salida máxima más 512, con holgura adicional sobre el presupuesto. No hubo resultados inciertos ni reintentos automáticos. Se contabilizó cada corrección. En el registro, una unidad equivale a USD 0,00000025. [check.py](check.py) reconstruye el cuerpo y comprueba todas las huellas y costos sin claves. No se incluye ejecutor de gasto automático.

## Evidencia visual y QA

Las 29 fichas del selector con dos ilustraciones disponibles pasan de 25 a 19 en registro, de 1 a 4 en agenda, de 2 a 3 en cifra y mantienen una en territorio. Aparecen documento y cultura con una cada una. [Antes](cards-A.json) y [después](cards-B.json). Las ocho parejas elegidas muestran cambios y controles estables. Se usaron los mismos titulares de fixture y recursos por columna, sin asignar manualmente la familia. En el ejercicio visual no se usaron las respuestas pagas como originales ni se revendican fotos reales. La cifra destacada o la cita pueden reaparecer en el título para sostener el contexto.

Remotion produjo 16 PNG de 1080 × 1350 y cuatro MP4 H.264/AAC de 540 × 960 a 30 fps. Tres reels de 11,83, 12,03 y 11,77 s y un resumen de 32,40 s. Tres portadas y 13 fotogramas en la lámina de 3520 × 6710. Son guiones controlados, arte vectorial original y voz local sintética. Los videos muestran el motor existente y no prueban una mejora de retención. FFmpeg decodificó los cuatro archivos sin detectar negro continuo de 0,25 s con umbral 0,06. Picos de audio entre −2,0 y −1,8 dB. Se evitó elegir la transición del segundo 10 para la comparación. [Huellas de medios](media.sha256).

En Windows pasaron 1.565 pruebas Python con deprecaciones como error y 17 pruebas del dry-run. Doctor core, compileall, seguridad de CI con production_calls=false y sintaxis de WhatsApp dieron código 0. El recorrido aislado desde scraper hasta cola y renderer validó contexto, caché, video, revisión, destinos, expiración y fallo de same_event con red bloqueada. Web pasó 69 pruebas y 11 verificaciones de contrato. No hubo ensayo de publicación, verificación de proveedor en hosting, migración ni despliegue. Ver [reproducción y liberación](DESPLIEGUE.md).
