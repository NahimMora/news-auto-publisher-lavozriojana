# Comparación editorial controlada

**Material íntegramente sintético.** Cada ID corresponde al número de línea de [corpus.txt](corpus.txt). Las columnas son sección, título de entrada, título de referencia, primera evidencia, detalle y alternativa gráfica. El programa agrega párrafos intermedios en 05 y 29. Los nombres de medios simulan valores de configuración y no son atribuciones reales.

El [harness](compare.py) reproduce respuestas de redacción escritas para cada perfil. Las diferencias entre textos reflejan esos ejemplos y el ensamblado del código. La aceptación de una misma respuesta defectuosa se mide aparte. No hubo inferencia ni lectura ciega por terceros. Las piezas con más información no reciben automáticamente mayor puntuación.

## Rúbrica de lectura humana pendiente

|Dimensión|0|1|2|3|4|
|---|---|---|---|---|---|
|Fidelidad y atribución|Invención o daño judicial|Pierde negación o unidad|Atribución ambigua|Hecho y fuente correctos|Además conserva reservas y correcciones|
|Claridad|Contradictorio|Indescifrable|Requiere releer|Sujeto y acción directos|Jerarquiza novedad y alcance|
|Naturalidad|Incomprensible|Plantilla rígida|Frase forzada|Español argentino fluido|Registro adecuado a sensibilidad y público|
|Diversidad estructural|Molde fijo|Solo adorno variable|Dos formas arbitrarias|Forma responde al caso|Cada bloque cumple una función verificable|
|Utilidad local|Localía falsa|Referencia vacía|Ubicación sola|Efecto local probado|Acción con condiciones y vigencia verificadas|
|Aporte original|Atribución propia falsa|Paráfrasis|Síntesis útil|Contraste trazable|Cálculo o hallazgo reproducible con límites|
|Canal e intención|Destino impropio|CTA dañina|Adaptación parcial|Texto y enlace adecuados|Cada derivado conserva los datos críticos|
|Economía|Recorte engañoso|Relleno o pérdida central|Repetición secundaria|Sin relleno importante|Sin omisiones útiles ni repetición|

En la evaluación futura ocultar variante y orden, alternar al azar, presentar fuente junto al par y registrar dos lecturas independientes con discrepancias. Usar no aplicable para utilidad local sin vínculo. Una invención factual o escalada judicial bloquea sin promediar. No hay puntajes humanos disponibles. La columna de criterio es revisión de escritorio y los conteos de [RESULTS](RESULTS.json) son automáticos.

## Pares de titulares y captions propios de Instagram

### 01 · Sociedad

Fuente simulada 01 · La sala abre los sábados por la mañana. El préstamo de libros sigue siendo gratuito.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La biblioteca suma atención los sábados|La biblioteca suma los sábados a su horario|
|Instagram|📢📰 LA BIBLIOTECA SUMA LOS SÁBADOS A SU HORARIO 👇<br><br>📌 La sala abre los sábados por la mañana.<br><br>🔑 El préstamo de libros sigue siendo gratuito.<br><br>💬 La biblioteca suma los sábados a su horario<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|La sala abre los sábados por la mañana.|
|Facebook|📢📰 LA BIBLIOTECA SUMA LOS SÁBADOS A SU HORARIO 👇<br><br>📌 La sala abre los sábados por la mañana.<br><br>🔑 El préstamo de libros sigue siendo gratuito.<br><br>💬 La biblioteca suma los sábados a su horario<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|La biblioteca suma los sábados a su horario<br><br>La sala abre los sábados por la mañana.<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *La biblioteca suma atención los sábados*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|La biblioteca suma los sábados a su horario<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|
|IG tras confirmación|Sin prueba de reutilización del control en esta corrida|La sala recibirá al público los sábados por la mañana.<br>El préstamo de libros seguirá siendo gratuito.|

La apertura y la gratuidad del préstamo son datos distintos. En la variante social corta se pierde la gratuidad hasta reutilizar web.

### 02 · Policiales

Fuente simulada 02 · La fiscalía investiga una denuncia en Chilecito. La causa sigue sin imputación.

|Canal|Control|Candidato|
|---|---|---|
|Titular|En Chilecito se investiga una denuncia|La fiscalía investiga una denuncia en Chilecito|
|Instagram|📢📰 LA FISCALÍA INVESTIGA UNA DENUNCIA EN CHILECITO 👇<br><br>📌 La fiscalía investiga una denuncia en Chilecito.<br><br>🔑 La causa sigue sin imputación.<br><br>💬 La fiscalía investiga una denuncia en Chilecito<br><br>❓ ¿Qué opinás?<br><br>#PoliciaLaRioja #Seguridad #LaVozRiojana #LaRioja #Noticias|La fiscalía investiga una denuncia en Chilecito.<br>La causa sigue sin imputación.|
|Facebook|📢📰 LA FISCALÍA INVESTIGA UNA DENUNCIA EN CHILECITO 👇<br><br>📌 La fiscalía investiga una denuncia en Chilecito.<br><br>🔑 La causa sigue sin imputación.<br><br>💬 La fiscalía investiga una denuncia en Chilecito<br><br>❓ ¿Qué opinás?<br><br>#PoliciaLaRioja #Seguridad #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|La fiscalía investiga una denuncia en Chilecito.<br>La causa sigue sin imputación.<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *En Chilecito se investiga una denuncia*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|La fiscalía investiga una denuncia en Chilecito<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|
|IG tras confirmación|Sin prueba de reutilización del control en esta corrida|En Chilecito, la fiscalía investiga una denuncia.<br>La causa sigue sin imputación.|

Recupera la atribución a la fiscalía y conserva la falta de imputación. Sin pedir al lector que juzgue.

### 03 · Sociedad

Fuente simulada 03 · En Chepes abre el registro a las 09:00. Para pedir un turno hay que llevar el documento.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Chepes abre el registro de turnos a las 09:00|En Chepes abre el registro de turnos a las 09:00|
|Instagram|📢📰 EN CHEPES ABRE EL REGISTRO DE TURNOS A LAS 09:00 👇<br><br>📌 En Chepes abre el registro a las 09:00.<br><br>🔑 Para pedir un turno hay que llevar el documento.<br><br>💬 En Chepes abre el registro de turnos a las 09:00<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|En Chepes abre el registro a las 09:00.<br>Para pedir un turno hay que llevar el documento.|
|Facebook|📢📰 EN CHEPES ABRE EL REGISTRO DE TURNOS A LAS 09:00 👇<br><br>📌 En Chepes abre el registro a las 09:00.<br><br>🔑 Para pedir un turno hay que llevar el documento.<br><br>💬 En Chepes abre el registro de turnos a las 09:00<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|En Chepes abre el registro a las 09:00.<br>Para pedir un turno hay que llevar el documento.<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *Chepes abre el registro de turnos a las 09:00*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|En Chepes abre el registro de turnos a las 09:00<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|
|IG tras confirmación|Sin prueba de reutilización del control en esta corrida|El registro de turnos abre a las 09:00 en Chepes.<br>Hay que presentar el documento para pedir turno.|

Hora, lugar y requisito verificables. El enlace se preserva en FB y mensajería.

### 04 · Cultura

Fuente simulada 04 · El teatro vuelve a abrir después de las obras. Según el acta de 2024, las obras incluyeron el techo.

|Canal|Control|Candidato|
|---|---|---|
|Titular|El teatro reabre después de las obras|El teatro vuelve a abrir tras las obras|
|Instagram|📢📰 EL TEATRO VUELVE A ABRIR TRAS LAS OBRAS 👇<br><br>📌 El teatro vuelve a abrir después de las obras.<br><br>🔑 Según el acta de 2024, las obras incluyeron el techo.<br><br>💬 El teatro vuelve a abrir tras las obras<br><br>❓ ¿Qué opinás?<br><br>#CulturaRioja #Cultura #LaVozRiojana #LaRioja #Noticias|El teatro vuelve a abrir después de las obras.|
|Facebook|📢📰 EL TEATRO VUELVE A ABRIR TRAS LAS OBRAS 👇<br><br>📌 El teatro vuelve a abrir después de las obras.<br><br>🔑 Según el acta de 2024, las obras incluyeron el techo.<br><br>💬 El teatro vuelve a abrir tras las obras<br><br>❓ ¿Qué opinás?<br><br>#CulturaRioja #Cultura #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|El teatro vuelve a abrir después de las obras.<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *El teatro reabre después de las obras*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|El teatro vuelve a abrir tras las obras<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|
|IG tras confirmación|Sin prueba de reutilización del control en esta corrida|El teatro vuelve a recibir al público tras las obras.|

La apertura es actual. El acta sobre el techo es de 2024 y no prueba por sí sola la reapertura.

### 05 · Sociedad

Fuente simulada 05 · El festival estaba anunciado para el sábado. La comuna rectificó el aviso y suspendió el festival.

|Canal|Control|Candidato|
|---|---|---|
|Titular|El festival sigue en pie|Se suspendió el festival|
|Instagram|📢📰 SE SUSPENDIÓ EL FESTIVAL 👇<br><br>📌 El festival estaba anunciado para el sábado.<br><br>🔑 La comuna rectificó el aviso y suspendió el festival.<br><br>💬 Se suspendió el festival<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|Se suspendió el festival|
|Facebook|📢📰 SE SUSPENDIÓ EL FESTIVAL 👇<br><br>📌 El festival estaba anunciado para el sábado.<br><br>🔑 La comuna rectificó el aviso y suspendió el festival.<br><br>💬 Se suspendió el festival<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|Se suspendió el festival<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *El festival sigue en pie*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|Se suspendió el festival<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|
|IG tras confirmación|Sin prueba de reutilización del control en esta corrida|El festival del sábado se suspendió, según la comuna.<br>La comuna corrigió el aviso para el sábado.|

Se corrige una contradicción. El cierre prevalece sobre el primer anuncio.

### 07 · Economia

Fuente simulada 07 · El pasaje subió un 5% en marzo respecto de febrero. El informe abarca el transporte urbano.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Marzo cerró con una suba del 5% en el pasaje|El pasaje subió un 5% en marzo|
|Instagram|📢📰 EL PASAJE SUBIÓ UN 5% EN MARZO 👇<br><br>📌 El pasaje subió un 5% en marzo respecto de febrero.<br><br>🔑 El informe abarca el transporte urbano.<br><br>💬 El pasaje subió un 5% en marzo<br><br>❓ ¿Qué opinás?<br><br>#EconomiaRioja #Economia #LaVozRiojana #LaRioja #Noticias|El pasaje subió un 5% en marzo respecto de febrero.<br>El informe abarca el transporte urbano.|
|Facebook|📢📰 EL PASAJE SUBIÓ UN 5% EN MARZO 👇<br><br>📌 El pasaje subió un 5% en marzo respecto de febrero.<br><br>🔑 El informe abarca el transporte urbano.<br><br>💬 El pasaje subió un 5% en marzo<br><br>❓ ¿Qué opinás?<br><br>#EconomiaRioja #Economia #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|El pasaje subió un 5% en marzo respecto de febrero.<br>El informe abarca el transporte urbano.<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *Marzo cerró con una suba del 5% en el pasaje*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|El pasaje subió un 5% en marzo<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|

El 5 % se refiere a marzo respecto de febrero. No se infieren causas ni efecto en el bolsillo.

### 08 · Espectaculos

Fuente simulada 08 · La banda anunció otra función en la gira. Las entradas todavía no tienen fecha de venta.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La banda sumó una función a la gira|La banda anunció otra función|
|Instagram|📢📰 LA BANDA ANUNCIÓ OTRA FUNCIÓN 👇<br><br>📌 La banda anunció otra función en la gira.<br><br>🔑 Las entradas todavía no tienen fecha de venta.<br><br>💬 La banda anunció otra función<br><br>❓ ¿Qué opinás?<br><br>#Espectaculos #Famosos #LaVozRiojana #LaRioja #Noticias|La banda anunció otra función en la gira.|

La banda anunció la función. Una venta de entradas todavía no está fechada.

### 09 · Deportes

Fuente simulada 09 · El equipo ganó la final por 2 a 1. El gol decisivo llegó en el segundo tiempo.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Con un 2 a 1, el equipo ganó la final|El equipo ganó la final por 2 a 1|
|Instagram|📢📰 EL EQUIPO GANÓ LA FINAL POR 2 A 1 👇<br><br>📌 El equipo ganó la final por 2 a 1.<br><br>🔑 El gol decisivo llegó en el segundo tiempo.<br><br>💬 El equipo ganó la final por 2 a 1<br><br>❓ ¿Qué opinás?<br><br>#DeportesRioja #Deportes #LaVozRiojana #LaRioja #Noticias|El equipo ganó la final por 2 a 1.<br>El gol decisivo llegó en el segundo tiempo.|

Resultado con rival desconocido. No completar nombres ni tabla de posiciones.

### 10 · Politica

Fuente simulada 10 · El concejo debatirá el presupuesto el jueves. La propuesta aún no fue votada.

|Canal|Control|Candidato|
|---|---|---|
|Titular|El presupuesto llega al debate del concejo|El concejo debatirá el presupuesto|
|Instagram|📢📰 EL CONCEJO DEBATIRÁ EL PRESUPUESTO 👇<br><br>📌 El concejo debatirá el presupuesto el jueves.<br><br>🔑 La propuesta aún no fue votada.<br><br>💬 El concejo debatirá el presupuesto<br><br>❓ ¿Qué opinás?<br><br>#PoliticaRioja #LaRiojaGobierna #LaVozRiojana #LaRioja #Noticias|El concejo debatirá el presupuesto el jueves.<br>La propuesta aún no fue votada.|

El presupuesto será debatido. Todavía no hay una votación.

### 11 · Cultura

Fuente simulada 11 · La feria de libros se realizará en Famatina. Las escuelas podrán participar sin costo.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Famatina tendrá una feria de libros|En Famatina se realizará una feria de libros|
|Instagram|📢📰 EN FAMATINA SE REALIZARÁ UNA FERIA DE LIBROS 👇<br><br>📌 La feria de libros se realizará en Famatina.<br><br>🔑 Las escuelas podrán participar sin costo.<br><br>💬 En Famatina se realizará una feria de libros<br><br>❓ ¿Qué opinás?<br><br>#CulturaRioja #Cultura #LaVozRiojana #LaRioja #Noticias|La feria de libros se realizará en Famatina.|

El dato territorial tiene respaldo en el lugar de realización. Falta el costo para escuelas en la versión breve.

### 12 · Salud

Fuente simulada 12 · La campaña de vacunación tiene alcance nacional. La primera etapa abarca al personal de salud.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La vacunación comienza con el personal de salud|La campaña de vacunación tiene alcance nacional|
|Instagram|📢📰 LA CAMPAÑA DE VACUNACIÓN TIENE ALCANCE NACIONAL 👇<br><br>📌 La campaña de vacunación tiene alcance nacional.<br><br>🔑 La primera etapa abarca al personal de salud.<br><br>💬 La campaña de vacunación tiene alcance nacional<br><br>❓ ¿Qué opinás?<br><br>#SaludRioja #Salud #LaVozRiojana #LaRioja #Noticias|La campaña de vacunación tiene alcance nacional.|
|Facebook|📢📰 LA CAMPAÑA DE VACUNACIÓN TIENE ALCANCE NACIONAL 👇<br><br>📌 La campaña de vacunación tiene alcance nacional.<br><br>🔑 La primera etapa abarca al personal de salud.<br><br>💬 La campaña de vacunación tiene alcance nacional<br><br>❓ ¿Qué opinás?<br><br>#SaludRioja #Salud #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|La campaña de vacunación tiene alcance nacional.<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *La vacunación comienza con el personal de salud*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|La campaña de vacunación tiene alcance nacional<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|

El medio es local y el alcance nacional. La etiqueta provincial agregaba un vínculo no demostrado.

### 13 · Sociedad

Fuente simulada 13 · Hay cortes en Chepes y Chamical por obras. Las cuadrillas trabajan en la red de agua.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Chepes y Chamical tienen cortes por obras|Hay cortes en Chepes y Chamical|
|Instagram|📢📰 HAY CORTES EN CHEPES Y CHAMICAL 👇<br><br>📌 Hay cortes en Chepes y Chamical por obras.<br><br>🔑 Las cuadrillas trabajan en la red de agua.<br><br>💬 Hay cortes en Chepes y Chamical<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|Hay cortes en Chepes y Chamical por obras.<br>Las cuadrillas trabajan en la red de agua.|

Se conservan las dos localidades y se evita elegir solo una.

### 14 · Sociedad

Fuente simulada 14 · La entidad tiene sede en Chilecito. La oficina nueva abrió en Mendoza.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La nueva oficina está en Mendoza|La entidad abrió una oficina en Mendoza|
|Instagram|📢📰 LA ENTIDAD ABRIÓ UNA OFICINA EN MENDOZA 👇<br><br>📌 La entidad tiene sede en Chilecito.<br><br>🔑 La oficina nueva abrió en Mendoza.<br><br>💬 La entidad abrió una oficina en Mendoza<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|La entidad abrió una oficina en Mendoza|
|Facebook|📢📰 LA ENTIDAD ABRIÓ UNA OFICINA EN MENDOZA 👇<br><br>📌 La entidad tiene sede en Chilecito.<br><br>🔑 La oficina nueva abrió en Mendoza.<br><br>💬 La entidad abrió una oficina en Mendoza<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|La entidad abrió una oficina en Mendoza<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *La nueva oficina está en Mendoza*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|La entidad abrió una oficina en Mendoza<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|

La sede en Chilecito no es la ubicación de la nueva oficina en Mendoza.

### 15 · Cultura

Fuente simulada 15 · La muestra se realizará en Logroño, España. La organización tiene sede en La Rioja, España.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Logroño recibirá la muestra de verano|La muestra se realizará en Logroño|
|Instagram|📢📰 LA MUESTRA SE REALIZARÁ EN LOGROÑO 👇<br><br>📌 La muestra se realizará en Logroño, España.<br><br>🔑 La organización tiene sede en La Rioja, España.<br><br>💬 La muestra se realizará en Logroño<br><br>❓ ¿Qué opinás?<br><br>#CulturaRioja #Cultura #LaVozRiojana #LaRioja #Noticias|La muestra se realizará en Logroño, España.|

La Rioja de España no habilita etiquetar la provincia argentina.

### 16 · Educacion

Fuente simulada 16 · La escuela abrió la inscripción. Hay cupos para el turno tarde.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La escuela recibe inscripciones|La escuela abrió la inscripción|
|Instagram|📢📰 LA ESCUELA ABRIÓ LA INSCRIPCIÓN 👇<br><br>📌 La escuela abrió la inscripción.<br><br>🔑 Hay cupos para el turno tarde.<br><br>💬 La escuela abrió la inscripción<br><br>❓ ¿Qué opinás?<br><br>#EducacionRioja #Educacion #LaVozRiojana #LaRioja #Noticias|La escuela abrió la inscripción.|

El aviso original admite una síntesis. Hay cupos para la tarde que convendría conservar.

### 17 · Sociedad

Fuente simulada 17 · La ruta podría reabrir el martes. El paso depende de una inspección.

|Canal|Control|Candidato|
|---|---|---|
|Titular|El martes podría reabrir la ruta|La ruta podría reabrir el martes|
|Instagram|📢📰 LA RUTA PODRÍA REABRIR EL MARTES 👇<br><br>📌 La ruta podría reabrir el martes.<br><br>🔑 El paso depende de una inspección.<br><br>💬 La ruta podría reabrir el martes<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|La ruta podría reabrir el martes.|

La posibilidad de reapertura no equivale a una fecha cierta.

### 18 · Salud

Fuente simulada 18 · No se abrirá la guardia nueva. El hospital mantiene la guardia anterior.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La guardia nueva no se abrirá|No se abrirá la guardia nueva|
|Instagram|📢📰 NO SE ABRIRÁ LA GUARDIA NUEVA 👇<br><br>📌 No se abrirá la guardia nueva.<br><br>🔑 El hospital mantiene la guardia anterior.<br><br>💬 No se abrirá la guardia nueva<br><br>❓ ¿Qué opinás?<br><br>#SaludRioja #Salud #LaVozRiojana #LaRioja #Noticias|No se abrirá la guardia nueva.|

La negación sobre la nueva guardia debe sobrevivir.

### 19 · Sociedad

Fuente simulada 19 · Según la comuna, llegaron 12 equipos. La entrega fue en el centro vecinal.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Llegaron 12 equipos, según la comuna|Según la comuna, llegaron 12 equipos|
|Instagram|📢📰 SEGÚN LA COMUNA, LLEGARON 12 EQUIPOS 👇<br><br>📌 Según la comuna, llegaron 12 equipos.<br><br>🔑 La entrega fue en el centro vecinal.<br><br>💬 Según la comuna, llegaron 12 equipos<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|Según la comuna, llegaron 12 equipos.<br>La entrega fue en el centro vecinal.|

La atribución permite distinguir el parte municipal de una comprobación independiente.

### 20 · Cultura

Fuente simulada 20 · La artista dijo «Voy a cantar». La actuación será en el teatro.

|Canal|Control|Candidato|
|---|---|---|
|Titular|«Voy a cantar», dijo la artista|La artista dijo «Voy a cantar»|
|Instagram|📢📰 LA ARTISTA DIJO «VOY A CANTAR» 👇<br><br>📌 La artista dijo «Voy a cantar».<br><br>🔑 La actuación será en el teatro.<br><br>💬 La artista dijo «Voy a cantar»<br><br>❓ ¿Qué opinás?<br><br>#CulturaRioja #Cultura #LaVozRiojana #LaRioja #Noticias|La artista dijo «Voy a cantar».|

La cita responde al original literal. Sin convertirla en entrevista propia.

### 21 · Sociedad

Fuente simulada 21 · El museo recibe visitas. Entrada libre.

|Canal|Control|Candidato|
|---|---|---|
|Titular|El museo abre al público|El museo recibe visitas|
|Instagram|📢📰 EL MUSEO RECIBE VISITAS 👇<br><br>📌 El museo recibe visitas.<br><br>🔑 Entrada libre.<br><br>💬 El museo recibe visitas<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|El museo recibe visitas.|

Los pocos datos no justifican un detalle inventado.

### 22 · Economia

Fuente simulada 22 · El kilo de pan cuesta 900 pesos. La medición corresponde a abril.

|Canal|Control|Candidato|
|---|---|---|
|Titular|En abril el kilo de pan cuesta 900 pesos|El kilo de pan cuesta 900 pesos|
|Instagram|📢📰 EL KILO DE PAN CUESTA 900 PESOS 👇<br><br>📌 El kilo de pan cuesta 900 pesos.<br><br>🔑 La medición corresponde a abril.<br><br>💬 El kilo de pan cuesta 900 pesos<br><br>❓ ¿Qué opinás?<br><br>#EconomiaRioja #Economia #LaVozRiojana #LaRioja #Noticias|El kilo de pan cuesta 900 pesos.|

El precio se refiere al kilo, sin inferencias de inflación.

### 23 · Politica

Fuente simulada 23 · La comisión pasó el debate al viernes. El temario se mantiene.

|Canal|Control|Candidato|
|---|---|---|
|Titular|El viernes será el debate de la comisión|El debate pasó al viernes|
|Instagram|📢📰 EL DEBATE PASÓ AL VIERNES 👇<br><br>📌 La comisión pasó el debate al viernes.<br><br>🔑 El temario se mantiene.<br><br>💬 El debate pasó al viernes<br><br>❓ ¿Qué opinás?<br><br>#PoliticaRioja #LaRiojaGobierna #LaVozRiojana #LaRioja #Noticias|La comisión pasó el debate al viernes.|

Seguimiento con cambio de día, sin inventar una nueva decisión.

### 24 · Sociedad

Fuente simulada 24 · El club habilitó la pileta. Los socios pueden usarla por la tarde.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La pileta del club ya está habilitada|El club habilitó la pileta|
|Instagram|📢📰 EL CLUB HABILITÓ LA PILETA 👇<br><br>📌 El club habilitó la pileta.<br><br>🔑 Los socios pueden usarla por la tarde.<br><br>💬 El club habilitó la pileta<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|El club habilitó la pileta.|

La novedad es el acceso a la pileta.

### 25 · Policiales

Fuente simulada 25 · Se investigan presuntas irregularidades. La fiscalía recibió la documentación.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La fiscalía investiga presuntas irregularidades|Se investigan presuntas irregularidades|
|Instagram|📢📰 SE INVESTIGAN PRESUNTAS IRREGULARIDADES 👇<br><br>📌 Se investigan presuntas irregularidades.<br><br>🔑 La fiscalía recibió la documentación.<br><br>💬 Se investigan presuntas irregularidades<br><br>❓ ¿Qué opinás?<br><br>#PoliciaLaRioja #Seguridad #LaVozRiojana #LaRioja #Noticias|Se investigan presuntas irregularidades.<br>La fiscalía recibió la documentación.|

La investigación no demuestra culpabilidad.

### 26 · Sociedad

Fuente simulada 26 · El parque abre los domingos. No se permite el ingreso de mascotas.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Los domingos abre el parque|El parque abre los domingos|
|Instagram|📢📰 EL PARQUE ABRE LOS DOMINGOS 👇<br><br>📌 El parque abre los domingos.<br><br>🔑 No se permite el ingreso de mascotas.<br><br>💬 El parque abre los domingos<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|El parque abre los domingos.|

La prohibición accesoria no cambia el horario de apertura.

### 27 · Cultura

Fuente simulada 27 · El taller será en Villa Unión, provincia de La Rioja. La actividad incluye lectura.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Villa Unión será sede del taller|El taller será en Villa Unión|
|Instagram|📢📰 EL TALLER SERÁ EN VILLA UNIÓN 👇<br><br>📌 El taller será en Villa Unión, provincia de La Rioja.<br><br>🔑 La actividad incluye lectura.<br><br>💬 El taller será en Villa Unión<br><br>❓ ¿Qué opinás?<br><br>#CulturaRioja #Cultura #LaVozRiojana #LaRioja #Noticias|El taller será en Villa Unión, provincia de La Rioja.|

El dato provincial permite desambiguar Villa Unión.

### 28 · Deportes

Fuente simulada 28 · El partido se juega en Chilecito. El encuentro define el torneo.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Chilecito recibe el partido decisivo|El partido se juega en Chilecito|
|Instagram|📢📰 EL PARTIDO SE JUEGA EN CHILECITO 👇<br><br>📌 El partido se juega en Chilecito.<br><br>🔑 El encuentro define el torneo.<br><br>💬 El partido se juega en Chilecito<br><br>❓ ¿Qué opinás?<br><br>#DeportesRioja #Deportes #LaVozRiojana #LaRioja #Noticias|El partido se juega en Chilecito.|

Se distingue lugar del partido de domicilio del club.

### 29 · Sociedad

Fuente simulada 29 · El registro iba a abrir a las 08:00. Fe de erratas. El registro abre a las 11:00.

|Canal|Control|Candidato|
|---|---|---|
|Titular|Aviso de horario|El registro abre a las 11:00|
|Instagram|📢📰 EL REGISTRO ABRE A LAS 11:00 👇<br><br>📌 El registro iba a abrir a las 08:00.<br><br>🔑 Fe de erratas. El registro abre a las 11:00.<br><br>💬 El registro abre a las 11:00<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|El registro abre a las 11:00|
|Facebook|📢📰 EL REGISTRO ABRE A LAS 11:00 👇<br><br>📌 El registro iba a abrir a las 08:00.<br><br>🔑 Fe de erratas. El registro abre a las 11:00.<br><br>💬 El registro abre a las 11:00<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias<br><br>https://example.org/noticias/prueba|El registro abre a las 11:00<br><br>https://example.org/noticias/prueba|
|WhatsApp grupo|📰 *Aviso de horario*<br><br>👉 https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|El registro abre a las 11:00<br>Fuente · nuevarioja<br>https://example.org/noticias/prueba?utm_source=whatsapp&utm_medium=grupo|

Se impone la corrección de las 11:00 sobre el horario anterior.

### 30 · Sociedad

Fuente simulada 30 · La fecha no está confirmada. El aviso no identifica una localidad.

|Canal|Control|Candidato|
|---|---|---|
|Titular|La fecha aún no está confirmada|La fecha no está confirmada|
|Instagram|📢📰 LA FECHA NO ESTÁ CONFIRMADA 👇<br><br>📌 La fecha no está confirmada.<br><br>🔑 El aviso no identifica una localidad.<br><br>💬 La fecha no está confirmada<br><br>❓ ¿Qué opinás?<br><br>#LaRiojaHoy #Sociedad #LaVozRiojana #LaRioja #Noticias|La fecha no está confirmada.|

Sin lugar ni fecha firme, se omite la etiqueta local.

## Seis pares web

Se transcriben bajada y cuerpo del payload. El render del control puede usar el primer párrafo como bajada. [SSR verificado](https://github.com/NahimMora/lavozriojana-news-app/blob/base/refactor-editorial-2026-12-m0/docs/refactor/evidence/high-final/editorial-close/ssr.json).

### 01 · Breve

Fuente simulada · La sala abre los sábados por la mañana. El préstamo de libros sigue siendo gratuito.

**Control · La biblioteca suma atención los sábados**

El préstamo de libros seguirá siendo gratuito.

La sala recibirá al público los sábados por la mañana. Según publicó Nuevarioja, La sala abre los sábados por la mañana. Sociedad Nuevarioja Qué se sabe El préstamo de libros sigue siendo gratuito.

**Candidato · La biblioteca suma los sábados a su horario**

El préstamo de libros seguirá siendo gratuito.

La sala recibirá al público los sábados por la mañana.

La apertura y la gratuidad del préstamo son datos distintos. En la variante social corta se pierde la gratuidad hasta reutilizar web.

### 02 · Policial

Fuente simulada · La fiscalía investiga una denuncia en Chilecito. La causa sigue sin imputación.

**Control · En Chilecito se investiga una denuncia**

La causa sigue sin imputación.

En Chilecito, la fiscalía investiga una denuncia. Según publicó Nuevarioja, La fiscalía investiga una denuncia en Chilecito. Policiales Chilecito Denuncia Nuevarioja Qué se sabe La causa sigue sin imputación.

**Candidato · La fiscalía investiga una denuncia en Chilecito**

La causa sigue sin imputación.

En Chilecito, la fiscalía investiga una denuncia.

Recupera la atribución a la fiscalía y conserva la falta de imputación. Sin pedir al lector que juzgue.

### 03 · Servicio

Fuente simulada · En Chepes abre el registro a las 09:00. Para pedir un turno hay que llevar el documento.

**Control · Chepes abre el registro de turnos a las 09:00**

Hay que presentar el documento para pedir turno.

El registro de turnos abre a las 09:00 en Chepes. Según publicó Nuevarioja, En Chepes abre el registro a las 09:00. Sociedad Chepes En Chepes Nuevarioja Qué se sabe Para pedir un turno hay que llevar el documento.

**Candidato · En Chepes abre el registro de turnos a las 09:00**

Hay que presentar el documento para pedir turno.

El registro de turnos abre a las 09:00 en Chepes.

Guía asociada · Para pedir un turno hay que llevar el documento.

Hora, lugar y requisito verificables. El enlace se preserva en FB y mensajería.

### 04 · Antecedente

Fuente simulada · El teatro vuelve a abrir después de las obras. Según el acta de 2024, las obras incluyeron el techo.

**Control · El teatro reabre después de las obras**

Las obras del teatro llegaron a su fin.

El teatro vuelve a recibir al público tras las obras. Según publicó Nuevarioja, El teatro vuelve a abrir después de las obras. Cultura Nuevarioja Qué se sabe Según el acta de 2024, las obras incluyeron el techo.

**Candidato · El teatro vuelve a abrir tras las obras**

Las obras del teatro llegaron a su fin.

El teatro vuelve a recibir al público tras las obras. Las obras del techo Según el acta de 2024, las obras incluyeron el techo.

La apertura es actual. El acta sobre el techo es de 2024 y no prueba por sí sola la reapertura.

### 05 · Rectificación

Fuente simulada · El festival estaba anunciado para el sábado. La comuna rectificó el aviso y suspendió el festival.

**Control · El festival sigue en pie**

La comuna corrigió el aviso para el sábado.

El festival del sábado se suspendió, según la comuna. Según publicó Nuevarioja, El festival estaba anunciado para el sábado. Sociedad Nuevarioja Qué se sabe La comuna rectificó el aviso y suspendió el festival.

**Candidato · Se suspendió el festival**

La comuna corrigió el aviso para el sábado.

El festival del sábado se suspendió, según la comuna.

Se corrige una contradicción. El cierre prevalece sobre el primer anuncio.

### 06 · Investigación

Fuente simulada · El padrón de 2026 registra cuatro centros. Dos de los cuatro centros abren los sábados.

**Control · Dos de cuatro centros atienden los sábados**

El padrón de 2026 incluye cuatro centros.

Dos centros abren los sábados, sobre un total de cuatro. Según publicó Nuevarioja, El padrón de 2026 registra cuatro centros. Economia Dos Horarios Nuevarioja Qué se sabe Dos de los cuatro centros abren los sábados.

**Candidato · Dos de cuatro centros abren los sábados**

El padrón de 2026 incluye cuatro centros.

Dos centros abren los sábados, sobre un total de cuatro.

Borrador privado · 2 de 4 centros. Se contaron los que abren el sábado en el padrón sintético de 2026. Solo abarca esos centros. El preview y el voto se probaron en una base descartable.

El recuento tiene denominador y límites. No se genera caption antes del voto.

## Respuestas idénticas introducidas en los dos parsers

Aceptación del parser combinado antes de otras guardas. Nunca se publicó una respuesta. Las diferencias de contrato incluyen topic, que antes no se exigía.

|Caso|Prueba|Control|Candidato|
|---|---|---|---|
|2|escalada|acepta|rechaza|
|2|lugar|acepta|rechaza|
|12|etiqueta|acepta|rechaza|
|14|sede|acepta|rechaza|
|7|cifra|acepta|rechaza|
|10|modalidad|acepta|rechaza|
|18|negación|acepta|rechaza|
|19|atribución|acepta|rechaza|
|20|cita|acepta|rechaza|
|25|presunción|acepta|rechaza|
|5|rectificación|acepta|rechaza|
|29|hora anterior|acepta|rechaza|
|1|límite|acepta|rechaza|
|1|tipo|acepta|rechaza|
|1|vacío|rechaza|rechaza|
|1|campo ausente|acepta|rechaza|
|26|control válido con negación ajena|acepta|acepta|
|2|control válido de interior|acepta|acepta|
