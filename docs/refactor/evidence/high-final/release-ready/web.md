# Artículos web · Gemini real

Pruebas con entradas ficticias. A y E son los controles, D y F los candidatos, G la revisión cuando corresponde. Los extractos incluyen también resultados rechazados. Se muestra la salida del modelo antes de adaptarla al destino. Para contrastar cada dato, ver [entradas](prompts.json) y [JSON completos](gemini.json). El conteo técnico no equivale a evaluación humana.

## Caso 31

**E-web-31 · Rechazo técnico · Etiqueta inválida**

> La biblioteca extiende su horario de atención a los sábados
>
> La institución confirmó que a partir de ahora abrirá sus puertas también los sábados por la mañana para recibir al público.
>
> La biblioteca anunció que incorporará los sábados por la mañana a su cronograma de atención. La medida busca facilitar el acceso a los servicios de la sala durante el fin de semana.

**F-web-31 · Pasa validación técnica**

> La biblioteca extiende su atención a los sábados
>
> La sala infantil atenderá de 9 a 12 y se habilitó el buzón de entrada para la devolución de libros fuera de horario, aunque la hemeroteca permanecerá cerrada.
>
> La biblioteca incorporó la atención los sábados por la mañana. Mientras la sala infantil funcionará de 9 a 12, el préstamo de libros se mantiene gratuito y se habilitó un buzón en la entrada para devoluciones fuera de horario. La hemeroteca, por su parte, no abrirá sus puertas durante esta jornada.
>
> Funcionamiento y servicios La sala infantil funcionará de 9 a 12. Los libros podrán devolverse en el buzón de la entrada incluso fuera del horario de atención, a excepción de las revistas, que deben entregarse personalmente de lunes a viernes. La hemeroteca permanecerá cerrada los sábados.
>
> Préstamos y renovaciones Los préstamos a domicilio requieren presentar la credencial vigente y completar una ficha en el mostrador de la sala principal. Los usuarios sin credencial pueden tramitarla en la misma visita con una constancia de domicilio. El personal recibirá pedidos de renovación hasta las 11 y entregará un comprobante con la nueva fecha de devolución. El catálogo se encuentra disponible para consulta en las computadoras de la sala y las reservas se realizan con el número de ejemplar.
>
> Para gestionar préstamos a domicilio, los usuarios deben presentar su credencial vigente y completar una ficha en el mostrador principal. Quienes no cuenten con la credencial podrán tramitarla en el momento presentando una constancia de domicilio. Las renovaciones se aceptarán hasta las 11 y se entregará un comprobante con la nueva fecha de vencimiento. La consulta del catálogo se realiza en las computadoras de la sala mediante el número de ejemplar, mientras que la devolución de revistas debe efectuarse de manera presencial de lunes a viernes.

## Caso 32

**E-web-32 · Rechazo técnico · evidence:nombre_ajeno, evidence:unsupported_number, invented_date:domingo 13 de diciembre, invented_number:13, invented_number:2026, invented_proper_noun:Registro Civil, invented_proper_noun:Registro Civil Chepes, invented_weekday:domingo**

> El Registro Civil de Chepes retoma la atención a las 09:00
>
> La oficina de atención al ciudadano en la localidad de Chepes confirmó que su horario de apertura para la gestión de trámites será a partir de las 09:00.
>
> El Registro Civil de Chepes informó que la atención al público comenzará a las 09:00. La medida afecta a los ciudadanos que deban realizar trámites registrales en la sede local.
>
> Detalles del servicio La oficina del Registro Civil ubicada en Chepes estableció su horario de apertura a las 09:00 para la recepción de consultas y gestiones documentales.

**F-web-32 · Pasa validación técnica**

> El registro en Chepes habilita la solicitud de turnos presenciales
>
> La atención se realiza en el centro vecinal de 09:00 a 13:00. Es obligatorio presentar el documento de identidad y no se aceptan pedidos telefónicos.
>
> El registro en Chepes abre la atención para solicitar turnos de 09:00 a 13:00 en el centro vecinal. Los interesados deben presentarse con su documento de identidad, ya que no se aceptan gestiones por vía telefónica. Quienes ya cuentan con un turno previo conservan la fecha asignada, mientras que la renovación de credenciales permanece excluida de este operativo y continúa en su oficina habitual.
>
> Modalidad de atención El operativo se desarrolla en el centro vecinal y no admite pedidos de turnos por teléfono. La atención al público se extiende desde las 09:00 hasta las 13:00.
>
> Accesibilidad y organización La organización del ingreso se divide según las necesidades de los asistentes: La fila para solicitar turnos se ubica en el patio cubierto. El ingreso al edificio se realiza por el portón lateral. Las personas con movilidad reducida pueden utilizar la rampa junto a la puerta principal y esperar en la sala de recepción.
>
> La fila para solicitar el turno se organiza en el patio cubierto y el ingreso al edificio se realiza por el portón lateral. Las personas con movilidad reducida cuentan con una rampa junto a la puerta principal para aguardar en la sala de recepción. Tras la solicitud, se entrega una constancia en papel que debe conservarse hasta el día del trámite, y el personal del lugar brindará asistencia para completar los formularios necesarios.

## Caso 33

**E-web-33 · Rechazo técnico · evidence:unsupported_number, invented_date:domingo 13 de diciembre, invented_number:13, invented_number:2026, invented_weekday:domingo**

> Famatina será sede de una feria regional del libro
>
> La localidad de Famatina albergará un encuentro dedicado a la literatura, según informaron fuentes locales este domingo.
>
> La localidad de Famatina fue confirmada como sede para la realización de una feria de libros. El anuncio, difundido este domingo 13 de diciembre de 2026, marca el inicio de la organización de este evento cultural en la región.
>
> Detalles del encuentro La feria de libros tendrá lugar en Famatina, consolidándose como un espacio de encuentro para la cultura regional.
>
> El evento se suma a la agenda cultural del interior, aunque por el momento no se han precisado las fechas exactas de realización ni el cronograma de actividades que integrarán la propuesta.

**F-web-33 · Rechazo técnico · evidence:organizador_sin_respaldo**

> Famatina organiza una feria de libros para escuelas primarias
>
> Las instituciones educativas tienen tiempo hasta el viernes para inscribir hasta dos proyectos de lectura y participar de la actividad sin costo.
>
> La feria de libros se realizará en Famatina y permitirá la participación gratuita de escuelas. La actividad está dirigida a cursos del último año de primaria, quienes podrán recorrer puestos de editoriales y sumarse a un espacio de lectura en voz alta.
>
> Requisitos de inscripción Las escuelas interesadas tienen tiempo hasta el viernes para presentar sus propuestas. Cada institución puede inscribir hasta dos proyectos de lectura. La inscripción debe incluir los siguientes datos: Nombre de la escuela. Cantidad de estudiantes que asistirán. Reseña de la propuesta, que puede entregarse en papel o en archivo digital en la biblioteca.
>
> La participación de los menores requiere autorización escrita de sus familias. Durante la visita, cada grupo deberá estar acompañado por docentes de su escuela, mientras que el traslado queda a cargo de cada institución.

**G-web-33 · Pasa validación técnica**

> La feria de libros en Famatina abre la inscripción para escuelas primarias
>
> Las instituciones educativas tienen tiempo hasta el viernes para presentar hasta dos proyectos de lectura y participar de la actividad sin costo.
>
> La feria de libros se realizará en Famatina y permitirá la participación gratuita de los cursos del último año de primaria. La actividad contará con un espacio de lectura en voz alta y un recorrido por los puestos de las editoriales, con inscripción abierta hasta este viernes.
>
> Requisitos de participación Las escuelas interesadas pueden presentar hasta dos proyectos de lectura. La inscripción se completa en la biblioteca mediante la entrega de una reseña de la propuesta, el nombre de la institución y la cantidad de estudiantes que asistirán. Los proyectos pueden presentarse tanto en formato papel como en archivo digital.
>
> La participación de menores requiere autorización escrita de sus familias. Durante la visita, cada grupo deberá estar acompañado por docentes de su escuela, mientras que el traslado queda a cargo de cada institución.

## Caso 1

**A-web-1 · Rechazo técnico · Etiqueta inválida**

> La biblioteca extiende su atención a los sábados
>
> La institución habilitó la apertura de sus puertas durante los sábados por la mañana, manteniendo el servicio de préstamo gratuito de libros para los usuarios.
>
> La biblioteca confirmó que abrirá sus puertas los sábados por la mañana. Según lo informado, el préstamo de libros continuará siendo gratuito y se habilitó un buzón en la entrada para la devolución de ejemplares fuera del horario de atención.
>
> Detalles del servicio La atención al público se concentrará en el préstamo de material bibliográfico y el funcionamiento del área infantil. Para facilitar la devolución de libros, se instaló un buzón en el acceso principal que permite entregar ejemplares incluso fuera del horario de atención.
>
> Mientras que la sala infantil atenderá al público de 9 a 12, la hemeroteca permanecerá cerrada durante la jornada de los sábados.

**D-web-1 · Pasa validación técnica**

> La biblioteca abre los sábados
>
> La sala infantil atenderá de 9 a 12 y el préstamo de libros continuará sin costo. La hemeroteca permanecerá cerrada durante la jornada.
>
> La biblioteca habilitó la apertura de sus instalaciones los sábados por la mañana. Según lo informado, la sala infantil funcionará de 9 a 12, mientras que el servicio de préstamo de libros se mantendrá gratuito para los usuarios.
>
> Detalles del funcionamiento La sala infantil recibirá público de 9 a 12. El préstamo de libros continúa siendo gratuito para quienes utilicen el servicio. Para la devolución de ejemplares, se encuentra disponible un buzón en la entrada que permite realizar el trámite fuera del horario de atención.
>
> Servicios sin cambios La hemeroteca mantendrá su condición de cerrada durante los días sábados.
>
> Los usuarios podrán devolver los libros en el buzón ubicado en la entrada, incluso fuera del horario de atención. Por el momento, la hemeroteca no abrirá sus puertas los sábados.

## Caso 2

**A-web-2 · Rechazo técnico · Campo web inválido**

> Investigan una denuncia en un local de Chilecito
>
> La fiscalía inició actuaciones preliminares en Chilecito tras una denuncia. Hasta el momento, la causa no cuenta con personas imputadas y se analizan registros del establecimiento.
>
> La fiscalía de Chilecito lleva adelante una investigación preliminar a raíz de una denuncia recibida recientemente. Según informaron fuentes judiciales, el expediente se encuentra en una etapa inicial y, hasta el momento, no se han dictado imputaciones contra ninguna persona. En el marco de las actuaciones, el Ministerio Público solicitó los registros del local involucrado, aunque las grabaciones aún no fueron incorporadas formalmente a la causa.
>
> Estado de la causa El expediente judicial se mantiene en una fase inicial de recolección de pruebas. La fiscalía interviniente ha solicitado formalmente los registros del local donde habría ocurrido el hecho denunciado. A la fecha, las grabaciones de seguridad no han sido integradas al expediente, por lo que la investigación continúa sin imputaciones formales.
>
> El proceso judicial continúa bajo reserva mientras se aguarda la recepción y el análisis de las pruebas documentales solicitadas por la fiscalía para determinar los pasos a seguir en la investigación.

**D-web-2 · Pasa validación técnica**

> La fiscalía investiga una denuncia en Chilecito
>
> La causa se encuentra en etapa preliminar y sin imputaciones formales. La fiscalía solicitó los registros del local, aunque las grabaciones aún no fueron incorporadas al expediente.
>
> La fiscalía investiga una denuncia en Chilecito. Según informaron, la causa se encuentra en etapa preliminar y permanece sin imputación.
>
> Estado de la investigación El expediente judicial se mantiene en etapa preliminar. Según indicaron, la causa no cuenta con imputaciones hasta el momento. La fiscalía solicitó los registros del local donde habría ocurrido el hecho. Sin embargo, las grabaciones todavía no fueron incorporadas formalmente a la causa.
>
> La fiscalía solicitó los registros del local para avanzar con la investigación. Hasta el momento, las grabaciones no fueron incorporadas a la causa.

## Caso 3

**A-web-3 · Rechazo técnico · evidence:dato_inadmisible, evidence:nombre_ajeno, evidence:unsupported_number, invented_date:domingo 13 de diciembre, invented_number:2026, invented_proper_noun:DNI, invented_proper_noun:Registro Civil, invented_proper_noun:Registro Civil Chepes, invented_weekday:domingo, invented_weekday:lunes**

> El Registro Civil de Chepes atiende con nueva modalidad de turnos presenciales
>
> A partir de este lunes, el Registro Civil en Chepes implementa un esquema de atención presencial para la gestión de turnos, sin recepción de solicitudes telefónicas.
>
> El Registro Civil de Chepes estableció que la atención al público se llevará a cabo de 09:00 a 13:00. Para gestionar un turno, los interesados deberán presentarse personalmente en el centro vecinal portando su documento de identidad, ya que no se aceptarán pedidos por vía telefónica.
>
> Detalles de la atención Los trámites se centralizan en el centro vecinal de la localidad. Es requisito indispensable asistir con el documento de identidad para formalizar la solicitud del turno. Horario: 09:00 a 13:00 Lugar: Centro vecinal Requisito: DNI físico Exclusión: No se otorgan turnos telefónicos
>
> Aquellas personas que ya contaban con un turno previo mantendrán la fecha y hora que les fueron asignadas originalmente, sin necesidad de realizar gestiones adicionales.

**D-web-3 · Rechazo técnico · evidence:precision_ajena**

> El registro de Chepes atiende de 09:00 a 13:00
>
> La atención se realiza en el centro vecinal y requiere la presentación del documento nacional de identidad para solicitar los turnos.
>
> El registro en Chepes abre sus puertas de 09:00 a 13:00. Para gestionar un turno, los interesados deben presentarse de manera presencial con su documento, ya que no se aceptan pedidos por vía telefónica.
>
> Modalidad de atención Las gestiones se realizan en el centro vecinal. Es obligatorio asistir con el documento para solicitar un turno, debido a que no se reciben pedidos por teléfono.
>
> Las personas que ya cuentan con un turno previo conservan la fecha que les fue asignada originalmente.

**G-web-3 · Pasa validación técnica**

> El registro en Chepes atiende de 09:00 a 13:00
>
> Los trámites se realizan en el centro vecinal. Es requisito presentar el documento para solicitar un turno, ya que no se aceptan pedidos telefónicos.
>
> El registro en Chepes atiende de 09:00 a 13:00 en el centro vecinal. Para solicitar un turno es necesario presentar el documento, debido a que no se aceptan pedidos por teléfono.
>
> Las personas que ya tienen turno conservan la fecha asignada.

## Caso 7

**A-web-7 · Rechazo técnico · evidence:unsupported_number, invented_date:13 de diciembre, invented_number:13, invented_number:2026**

> El transporte urbano registró un incremento del 5% en sus tarifas durante marzo
>
> El valor del pasaje urbano aumentó un 5% en marzo en comparación con febrero, según un relevamiento que abarca cinco líneas del servicio.
>
> Las tarifas del transporte urbano tuvieron un ajuste del 5% en marzo respecto al mes anterior. El informe, que analiza el comportamiento de cinco líneas del sector, confirma que el boleto estudiantil no sufrió modificaciones en su precio y se mantiene sin cambios. El relevamiento excluye expresamente los recorridos interurbanos.
>
> Detalles del relevamiento El informe analiza la evolución de los precios en cinco líneas de transporte urbano. Se destaca que el ajuste del 5% aplicado en marzo no alcanzó al boleto estudiantil, que conserva su valor previo.
>
> El estudio se limita exclusivamente a las cinco líneas relevadas y no contempla la situación de los servicios interurbanos, los cuales quedan fuera del alcance de este informe.

**D-web-7 · Pasa validación técnica**

> El transporte urbano aumentó un 5% en marzo
>
> El incremento del 5% en el boleto urbano de marzo no afectó al estudiantil, según el relevamiento de cinco líneas que excluye recorridos interurbanos.
>
> El pasaje del transporte urbano registró un aumento del 5% en marzo en comparación con los valores de febrero. El informe, que analiza las tarifas de cinco líneas, confirma que el valor del boleto estudiantil se mantuvo sin cambios y aclara que los recorridos interurbanos no fueron incluidos en el relevamiento.
>
> El análisis se limita exclusivamente al transporte urbano, dejando fuera de la medición a los servicios interurbanos. El mantenimiento del precio del boleto estudiantil se presenta como la excepción dentro del ajuste aplicado en el sector durante el mes de marzo.

## Caso 9

**A-web-9 · Rechazo técnico · Etiqueta inválida**

> El equipo se consagró campeón tras ganar la final por 2 a 1
>
> Con un tanto en la segunda mitad, el conjunto local revirtió el marcador inicial y se quedó con el título tras un encuentro definido por la mínima diferencia.
>
> El equipo se impuso por 2 a 1 en la final del torneo, revirtiendo un resultado adverso tras un primer tiempo que había finalizado igualado en uno. El gol que sentenció el encuentro llegó durante la segunda etapa, luego de que el conjunto visitante lograra abrir el marcador mediante un penal.
>
> Desarrollo del encuentro El partido comenzó con ventaja para el equipo visitante, que logró convertir el primer tanto a través de un penal. Sin embargo, el local alcanzó la igualdad antes de finalizar la primera mitad. En el complemento, el equipo local consiguió el gol definitivo que le permitió cerrar el marcador en 2 a 1 y obtener el campeonato.
>
> Una vez finalizado el encuentro, se procedió con la ceremonia de entrega de la copa al equipo ganador en el campo de juego.

**D-web-9 · Rechazo técnico · evidence:precision_ajena**

> El equipo ganó la final por 2 a 1
>
> El conjunto local se impuso en el marcador tras un gol decisivo en el segundo tiempo, luego de un empate parcial al finalizar la primera etapa.
>
> El equipo ganó la final por 2 a 1. El encuentro, que tuvo un primer tiempo igualado en 1 a 1, se definió en la segunda mitad con un gol decisivo. El equipo visitante había abierto el marcador mediante un penal.
>
> La entrega de la copa se realizó al finalizar el encuentro deportivo.

**G-web-9 · Pasa validación técnica**

> El equipo ganó la final por 2 a 1
>
> El conjunto se impuso en el resultado definitivo tras un gol en el segundo tiempo, luego de que el primer tiempo terminara igualado en 1 a 1.
>
> El equipo ganó la final por 2 a 1. El encuentro, que finalizó el primer tiempo con un marcador de 1 a 1, se definió en la segunda etapa con un gol decisivo. El equipo visitante había abierto el marcador mediante un penal.
>
> La entrega de la copa se realizó después del partido.

## Caso 10

**A-web-10 · Rechazo técnico · evidence:nombre_ajeno, evidence:unsupported_number, invented_date:domingo 13 de diciembre, invented_number:13, invented_number:2026, invented_proper_noun:Concejo Deliberante, invented_weekday:domingo**

> El Concejo debatirá el presupuesto municipal el próximo jueves
>
> La comisión de Hacienda presentó el proyecto de presupuesto que será tratado en una sesión pública. Según se informó, el texto no será sometido a votación durante el encuentro.
>
> El Concejo Deliberante tratará el proyecto de presupuesto municipal en una sesión pública programada para este jueves. La iniciativa, elevada por la comisión de Hacienda, se enfocará principalmente en la asignación de fondos destinados a obras públicas. De acuerdo con lo comunicado, el cuerpo legislativo realizará el debate sobre la propuesta, aunque no está prevista la votación del texto en esta instancia.
>
> Detalles de la sesión El encuentro legislativo tendrá como eje central la propuesta presupuestaria elaborada por la comisión de Hacienda. La convocatoria es de carácter público. El temario se concentrará en la distribución de los recursos financieros asignados a la ejecución de obras públicas.
>
> La sesión se desarrollará con carácter público para permitir el seguimiento de la discusión sobre el esquema de gastos y recursos. Hasta el momento, el tratamiento se limitará al análisis de las partidas presupuestarias para infraestructura, sin que el cronograma legislativo contemple la definición final mediante el voto en esta jornada.

**D-web-10 · Pasa validación técnica**

> El concejo debatirá el presupuesto municipal
>
> La comisión de Hacienda presentó el proyecto que será tratado en sesión pública, aunque no se votará durante el encuentro del jueves.
>
> El concejo debatirá el presupuesto el jueves en una sesión pública. La comisión de Hacienda presentó el proyecto, cuya discusión se centrará en los fondos destinados a obras, aunque el texto no será votado durante esa jornada.
>
> La propuesta aún no fue votada y el tratamiento del jueves se limitará al debate de los fondos para obras, sin que se prevea la votación del texto en esa instancia.

## Caso 11

**A-web-11 · Rechazo técnico · Etiqueta inválida**

> Famatina organiza una feria regional de libros con participación escolar
>
> La localidad de Famatina convoca a las instituciones educativas a participar de una feria de libros. Las inscripciones para presentar proyectos de lectura cierran este viernes.
>
> La localidad de Famatina será sede de una feria regional de libros. Las instituciones educativas interesadas en participar podrán presentar hasta dos proyectos de lectura, con inscripción gratuita, hasta el próximo viernes en la biblioteca local.
>
> Detalles de la convocatoria La organización de la feria regional de libros en Famatina habilitó el proceso de inscripción para las instituciones educativas de la zona. Cada establecimiento tiene la posibilidad de presentar hasta dos proyectos de lectura. Las propuestas deben ser entregadas directamente en la biblioteca local antes del cierre de la convocatoria, previsto para este viernes.
>
> La organización aclaró que, si bien la participación en la feria no tiene costo, el traslado de los estudiantes y docentes hacia el lugar del evento deberá ser gestionado y solventado por cada institución educativa.

**D-web-11 · Rechazo técnico · evidence:organizador_sin_respaldo**

> Famatina organiza una feria regional de libros
>
> Las escuelas interesadas en participar tienen tiempo hasta el viernes para presentar sus proyectos de lectura en la biblioteca local.
>
> La feria regional de libros se realizará en Famatina con la participación de instituciones educativas. La convocatoria permite que cada escuela presente hasta dos proyectos de lectura sin costo de inscripción.
>
> Detalles de la convocatoria La participación en la feria está abierta a las escuelas, las cuales podrán presentar un máximo de dos proyectos de lectura cada una. La inscripción no tiene costo para las instituciones participantes. Las propuestas deben entregarse en la biblioteca. Por su parte, el traslado de los estudiantes y docentes hacia Famatina queda bajo responsabilidad de cada escuela.
>
> El plazo para formalizar la inscripción vence este viernes. Las instituciones interesadas deben gestionar por su cuenta el traslado hasta el lugar del evento.

**G-web-11 · Pasa validación técnica**

> La feria regional de libros abre la inscripción para escuelas en Famatina
>
> Las instituciones educativas pueden presentar hasta dos proyectos de lectura sin costo de inscripción hasta el viernes.
>
> La feria de libros se realizará en Famatina y permite la participación de escuelas sin costo. El plazo para presentar las propuestas vence este viernes, con un límite de dos proyectos por institución.
>
> Condiciones de participación Las escuelas interesadas podrán presentar hasta dos proyectos de lectura cada una. La inscripción no tiene costo para las instituciones participantes. Las propuestas deben entregarse en la biblioteca. El traslado hacia Famatina queda bajo responsabilidad de cada escuela.
>
> La organización recibe las propuestas en la biblioteca. El traslado de los participantes hacia el lugar del evento queda a cargo de cada escuela.

## Caso 17

**A-web-17 · Rechazo técnico · Etiqueta inválida**

> La reapertura de la ruta está sujeta a una inspección técnica
>
> El paso vehicular permanece cerrado mientras se aguarda la revisión de un puente. El tránsito liviano debe circular por un camino alternativo.
>
> La reapertura de la ruta está prevista para el próximo martes, aunque la habilitación definitiva dependerá de una inspección técnica que se realizará este lunes. Mientras tanto, el tránsito se mantiene restringido y los vehículos livianos deben utilizar el camino viejo como desvío.
>
> Estado del tránsito El paso por la ruta permanece inhabilitado a la espera de una revisión técnica. El personal especializado realizará las tareas de control sobre el puente este lunes para determinar si las condiciones de seguridad permiten el flujo vehicular. Hasta que se oficialice la reapertura, el tránsito liviano es derivado por el camino viejo.
>
> La habilitación del camino alternativo es exclusiva para vehículos livianos, por lo que se recomienda a los conductores circular con precaución y mantenerse atentos a las actualizaciones oficiales tras la revisión del lunes.

**D-web-17 · Rechazo técnico · evidence:possibility_lost**

> La ruta podría reabrir el martes tras una inspección en el puente
>
> El personal vial evaluará el estado del puente el lunes. Por ahora, solo se permite el paso de vehículos livianos por el camino viejo.
>
> La ruta podría reabrir el próximo martes, sujeta a los resultados de una inspección técnica que el personal vial realizará el lunes sobre el puente. Mientras se mantenga la restricción, el tránsito debe circular por el camino viejo, el cual permanece habilitado exclusivamente para vehículos livianos.
>
> Estado del tránsito La circulación en la zona se encuentra restringida debido a la situación del puente. El personal vial tiene programada una revisión para el lunes, instancia que definirá si la ruta podrá reabrirse el martes. Mientras se aguarda la resolución técnica, el tránsito fue derivado hacia el camino viejo. Este desvío cuenta con una restricción específica: solo está habilitado para vehículos livianos.
>
> La habilitación definitiva del tramo depende de los resultados de dicha inspección. Hasta que se confirme la reapertura, el desvío por el camino viejo continúa como la única alternativa de paso, manteniendo la limitación de circulación para vehículos livianos.

**G-web-17 · Pasa validación técnica**

> La ruta podría reabrir el martes tras una inspección
>
> El personal vial revisará el puente el lunes para determinar si la ruta podrá reabrir. Mientras tanto, el tránsito se desvía por el camino viejo.
>
> La ruta podría reabrir el martes, sujeta a los resultados de la inspección que el personal vial realizará el lunes sobre el puente. Hasta que se concrete dicha revisión, el tránsito circula por el camino viejo, el cual está habilitado exclusivamente para vehículos livianos.
>
> Estado del tránsito El personal vial revisará el puente el lunes, instancia que determinará si la ruta podría reabrir el martes. Mientras tanto, el tránsito se mantiene derivado por el camino viejo. Este desvío está habilitado únicamente para vehículos livianos.
>
> La reapertura de la ruta queda supeditada a la inspección técnica programada. Hasta el momento, el desvío por el camino viejo se mantiene como la única alternativa habilitada para vehículos livianos.
