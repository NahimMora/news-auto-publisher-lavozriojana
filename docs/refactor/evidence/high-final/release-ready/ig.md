# Instagram · Gemini real

Pruebas con entradas ficticias. A y E son los controles, D y F los candidatos, G la revisión cuando corresponde. Los extractos incluyen también resultados rechazados. Se muestra la salida del modelo antes de adaptarla al destino. Para contrastar cada dato, ver [entradas](prompts.json) y [JSON completos](gemini.json). El conteo técnico no equivale a evaluación humana.

## Caso 31

**E-ig-31 · Pasa validación técnica**

> La biblioteca extiende su horario a los sábados por la mañana
>
> La sala de lectura confirmó que, a partir de ahora, abrirá sus puertas los días sábados durante la mañana. Esta medida busca facilitar el acceso a los usuarios que no pueden acercarse al establecimiento durante los días hábiles de la semana.

**F-ig-31 · Pasa validación técnica**

> La biblioteca abre sus puertas los sábados
>
> La sala funciona los sábados por la mañana, aunque la hemeroteca permanece cerrada. La sala infantil atiende de 9 a 12.
>
> El préstamo de libros continúa siendo gratuito. Para retirar ejemplares a domicilio, es necesario presentar la credencial vigente y completar una ficha en el mostrador de la sala principal. Si aún no tenés la credencial, podés tramitarla en el momento con una constancia de domicilio. Las renovaciones se reciben hasta las 11 y se entrega un comprobante con la nueva fecha de devolución.
>
> El catálogo está disponible para consulta en las computadoras de la sala y las reservas se realizan mediante el número de ejemplar. Los libros pueden devolverse en el buzón de la entrada incluso fuera del horario de atención. La devolución de revistas no está incluida en el sistema de buzón y debe realizarse de forma presencial de lunes a viernes.

## Caso 32

**E-ig-32 · Rechazo técnico · nombre_ajeno, unsupported_number, unsupported_unit**

> Atención: nuevo horario de apertura en el Registro de Chepes
>
> El Registro Civil de Chepes comienza a atender al público a partir de las 09:00 horas. Este cambio en el inicio de la jornada laboral rige desde este 13 de diciembre de 2026.

**F-ig-32 · Pasa validación técnica**

> Atención para trámites en el registro de Chepes
>
> El registro abre en Chepes de 09:00 a 13:00 para la solicitud de turnos. Los interesados deben presentarse con su documento en el centro vecinal, ya que no se aceptan pedidos por teléfono.
>
> La fila para pedir el turno se organiza en el patio cubierto y el ingreso al edificio se realiza por el portón lateral. Las personas con movilidad reducida pueden utilizar la rampa junto a la puerta principal y esperar en la sala de recepción. Quienes ya cuentan con un turno previo mantienen la fecha asignada.
>
> Al finalizar la gestión, se entrega una constancia en papel que debe conservarse para el día del trámite. El personal del centro vecinal brindará asistencia para completar los formularios en caso de ser necesario.
>
> La renovación de credenciales queda excluida de este operativo y continúa realizándose en la oficina habitual.

## Caso 33

**E-ig-33 · Pasa validación técnica**

> Famatina será sede de una nueva feria regional de libros
>
> La localidad de Famatina albergará próximamente una feria regional de libros. El evento, enfocado en la promoción de la cultura y la lectura, reunirá a diversos actores del sector en el departamento. La iniciativa busca fortalecer el acceso a la oferta editorial en la zona.

**F-ig-33 · Pasa validación técnica**

> Feria de libros en Famatina: inscripciones abiertas para escuelas
>
> La feria de libros se realizará en Famatina y las escuelas podrán participar sin costo. La actividad está dirigida a los cursos del último año de primaria, quienes contarán con un espacio de lectura en voz alta y podrán recorrer los puestos de las editoriales.
>
> Las instituciones interesadas tienen tiempo para inscribirse hasta este viernes. Cada escuela puede presentar hasta dos proyectos de lectura, ya sea en papel o en un archivo digital. Para completar el registro, deben entregar en la biblioteca una reseña de la propuesta, el nombre del establecimiento y la cantidad de estudiantes que asistirán.
>
> Es condición que cada grupo sea acompañado por docentes durante la visita. Además, la participación de los menores requiere de una autorización escrita por parte de sus familias. El traslado de los alumnos queda a cargo de cada escuela.

## Caso 1

**A-ig-1 · Pasa validación técnica**

> La biblioteca amplía su atención a los sábados
>
> La biblioteca abre sus puertas los sábados por la mañana. Durante esta jornada, la sala infantil funcionará de 9 a 12. El servicio de préstamo de libros continúa siendo gratuito para todos los usuarios. En caso de necesitar devolver material, se puede utilizar el buzón ubicado en la entrada, que permanece disponible incluso fuera del horario de atención. Por otro lado, se informa que la hemeroteca permanecerá cerrada durante los sábados.

**D-ig-1 · Pasa validación técnica**

> La biblioteca abre los sábados por la mañana
>
> La sala de la biblioteca abre sus puertas los sábados durante la mañana. Dentro de este horario, la sala infantil funcionará específicamente de 9 a 12.
>
> El préstamo de libros continúa siendo gratuito para los usuarios. Por otro lado, la hemeroteca permanecerá cerrada durante los sábados.
>
> En cuanto a las entregas, los libros podrán devolverse en el buzón ubicado en la entrada, incluso fuera del horario de atención.

## Caso 2

**A-ig-2 · Rechazo técnico · nombre_ajeno**

> Investigan una denuncia en Chilecito
>
> La fiscalía de Chilecito se encuentra investigando una denuncia radicada en la ciudad. Según informó Nueva Rioja, el expediente se mantiene actualmente en una etapa preliminar. En el marco de las actuaciones, la fiscalía solicitó los registros de un local, aunque hasta el momento las grabaciones correspondientes aún no fueron incorporadas a la causa. Por ahora, el proceso judicial sigue su curso sin que existan imputaciones formales.

**D-ig-2 · Pasa validación técnica**

> Investigan una denuncia en Chilecito
>
> La fiscalía investiga una denuncia en Chilecito. Según informaron, la causa se encuentra en etapa preliminar y permanece sin imputación.
>
> En el marco de la investigación, la fiscalía pidió los registros del local. Hasta el momento, las grabaciones todavía no fueron incorporadas a la causa.

## Caso 3

**A-ig-3 · Rechazo técnico · acción_sin_respaldo**

> Atención en el Registro de Chepes
>
> El Registro de Chepes habilitó la atención al público en el centro vecinal. El horario de funcionamiento es de 09:00 a 13:00. Para solicitar un turno, es requisito obligatorio presentarse de manera presencial con el documento de identidad, ya que no se aceptan pedidos por vía telefónica. Quienes ya contaban con un turno previo mantienen la fecha que les fue asignada originalmente.

**D-ig-3 · Pasa validación técnica**

> Atención en el registro de Chepes
>
> El registro en Chepes abre sus puertas a las 09:00 y atiende al público hasta las 13:00 en el centro vecinal.
>
> Para solicitar un turno es obligatorio presentar el documento de identidad. No se aceptan pedidos realizados por teléfono.
>
> Las personas que ya cuentan con un turno previo conservan la fecha que les fue asignada.

## Caso 4

**A-ig-4 · Pasa validación técnica**

> El teatro reabre sus puertas tras finalizar las obras de refacción
>
> El teatro vuelve a recibir público tras completar los trabajos de mantenimiento. Según consta en el acta de 2024, las tareas de mejora incluyeron la reparación integral del techo del edificio. Esta reapertura marca el retorno de las actividades tras un período de inhabilitación por las obras edilicias mencionadas.

**D-ig-4 · Pasa validación técnica**

> El teatro reabre sus puertas tras finalizar las obras
>
> El teatro vuelve a abrir al público tras la finalización de las obras de refacción. Según el acta de 2024, los trabajos realizados incluyeron la reparación del techo.

## Caso 5

**A-ig-5 · Rechazo técnico · missing_correction**

> Se suspendió el festival
>
> La comuna rectificó el aviso original y confirmó la suspensión del festival que estaba previsto para este sábado. La organización, que había difundido previamente el programa de actividades, dio marcha atrás con el encuentro.

**D-ig-5 · Pasa validación técnica**

> Suspendieron el festival
>
> La comuna rectificó el aviso y suspendió el festival. El encuentro estaba anunciado para el sábado.

## Caso 7

**A-ig-7 · Pasa validación técnica**

> Aumentó el boleto de transporte urbano
>
> El pasaje del transporte urbano registró un incremento del 5% en marzo en comparación con el mes de febrero. El relevamiento, que abarca a cinco líneas, especifica que este ajuste no incluye los recorridos interurbanos. Por otro lado, el valor del boleto estudiantil se mantuvo sin cambios.

**D-ig-7 · Pasa validación técnica**

> Aumentó un 5% el boleto del transporte urbano
>
> El pasaje del transporte urbano registró una suba del 5% en marzo en comparación con febrero. Este relevamiento, que analiza las tarifas de cinco líneas, no incluye los recorridos interurbanos.
>
> Por otro lado, el boleto estudiantil mantuvo su valor.

## Caso 8

**A-ig-8 · Pasa validación técnica**

> Nueva fecha confirmada para la gira de la banda
>
> La banda anunció que sumará una nueva función a su gira actual. Por el momento, no se informaron detalles sobre la fecha en la que comenzará la venta de las entradas para este show.

**D-ig-8 · Rechazo técnico · anuncio_como_hecho, estado_sin_respaldo**

> La banda sumó una nueva fecha a su gira
>
> La banda confirmó una función adicional en el marco de su gira actual. Por el momento, no se informó la fecha en la que comenzará la venta de entradas.

**G-ig-8 · Pasa validación técnica**

> La banda anunció una nueva función para su gira
>
> La banda anunció otra función en el marco de su gira. Por el momento, las entradas todavía no tienen fecha de venta.

## Caso 9

**A-ig-9 · Pasa validación técnica**

> El equipo se consagró campeón tras ganar la final
>
> El equipo se quedó con el título tras imponerse por 2 a 1 en la final del torneo. El marcador se abrió inicialmente a favor del conjunto visitante, que convirtió a través de un penal. Antes del descanso, el encuentro se igualó y el primer tiempo cerró 1 a 1. Finalmente, el gol que definió el resultado a favor del ganador llegó durante el transcurso del segundo tiempo. Tras el pitazo final, se realizó la ceremonia de entrega de la copa.

**D-ig-9 · Rechazo técnico · estado_sin_respaldo**

> El equipo se consagró campeón tras ganar la final por 2 a 1
>
> El equipo ganó la final por 2 a 1. El marcador comenzó con el equipo visitante, que abrió el resultado mediante un penal.
>
> Al finalizar el primer tiempo, el encuentro estaba empatado 1 a 1. El gol decisivo llegó durante el segundo tiempo, lo que permitió cerrar el marcador a favor del equipo ganador.
>
> La entrega de la copa se realizó una vez finalizado el partido.

**G-ig-9 · Pasa validación técnica**

> El equipo ganó la final del torneo por 2 a 1
>
> El equipo ganó la final por 2 a 1. El visitante abrió el marcador de penal, pero el primer tiempo terminó 1 a 1. El gol decisivo llegó en el segundo tiempo. La entrega de la copa fue después del partido.

## Caso 10

**A-ig-10 · Pasa validación técnica**

> El Concejo debatirá el presupuesto municipal este jueves
>
> La comisión de Hacienda presentó formalmente el proyecto de presupuesto que será debatido este jueves en el Concejo. La sesión, que tendrá carácter público, estará centrada en la discusión sobre la asignación de fondos destinados a obras. Según lo informado, el texto no será sometido a votación durante esta jornada, por lo que la propuesta continúa sin ser aprobada.

**D-ig-10 · Pasa validación técnica**

> El concejo debatirá el presupuesto este jueves
>
> El concejo debatirá el presupuesto el próximo jueves en una sesión pública. El proyecto fue presentado por la comisión de Hacienda y la discusión se centrará en los fondos destinados a obras.
>
> La propuesta aún no fue votada y el texto no se someterá a votación durante dicha jornada.

## Caso 11

**A-ig-11 · Rechazo técnico · acción_sin_respaldo**

> Feria de libros en Famatina: convocatoria abierta para escuelas
>
> Se confirmó la realización de la feria de libros en Famatina. Las instituciones educativas interesadas en participar podrán hacerlo sin costo, con un límite de hasta dos proyectos de lectura por establecimiento.
>
> Para formar parte del evento, las escuelas deben presentar sus propuestas en la biblioteca local. Es importante tener en cuenta que el cierre de las inscripciones está previsto para este viernes y que el traslado de los participantes y materiales quedará bajo responsabilidad de cada institución.

**D-ig-11 · Pasa validación técnica**

> Famatina será sede de una nueva feria de libros
>
> La feria de libros se desarrollará en Famatina y las escuelas interesadas en participar podrán hacerlo sin costo alguno.
>
> Cada institución tiene la posibilidad de presentar hasta dos proyectos de lectura. Las propuestas deben entregarse en la biblioteca, teniendo en cuenta que el cierre de las inscripciones será este viernes.
>
> El traslado hacia el lugar del evento queda bajo responsabilidad de cada escuela.

## Caso 12

**A-ig-12 · Pasa validación técnica**

> Lanzan la campaña nacional de vacunación
>
> Comenzó la campaña de vacunación con alcance en todo el territorio nacional. En esta primera etapa, la aplicación de las dosis está destinada exclusivamente al personal de salud.

**D-ig-12 · Rechazo técnico · estado_sin_respaldo**

> Comenzó la campaña nacional de vacunación
>
> La campaña de vacunación tiene alcance nacional. En esta primera etapa, la aplicación está destinada al personal de salud.

**G-ig-12 · Pasa validación técnica**

> Campaña de vacunación con alcance nacional
>
> La campaña de vacunación tiene alcance nacional. En esta primera etapa, la aplicación abarca al personal de salud.

## Caso 13

**A-ig-13 · Pasa validación técnica**

> Cortes de tránsito por obras en la red de agua
>
> Se registran cortes de tránsito en las ciudades de Chepes y Chamical debido a la ejecución de obras en la red de agua. Las cuadrillas se encuentran trabajando en el lugar para realizar las tareas de mantenimiento y mejora del servicio.

**D-ig-13 · Pasa validación técnica**

> Cortes por obras en la red de agua en Chepes y Chamical
>
> Se registran cortes en las ciudades de Chepes y Chamical debido a la ejecución de obras. Las cuadrillas trabajan actualmente en la red de agua.

## Caso 14

**A-ig-14 · Rechazo técnico · lugar_sin_respaldo:Chilecito**

> Abrió una nueva oficina de la entidad en Mendoza
>
> La entidad, que cuenta con su sede central en Chilecito, inauguró una nueva oficina de atención en la provincia de Mendoza.

**D-ig-14 · Rechazo técnico · estado_sin_respaldo, lugar_sin_respaldo:Chilecito**

> Abrió una nueva oficina en Mendoza
>
> La entidad, que tiene su sede central en Chilecito, inauguró una nueva oficina en Mendoza.

**G-ig-14 · Pasa validación técnica**

> Abrió una oficina nueva en Mendoza
>
> La entidad cuenta con una oficina nueva que abrió en Mendoza.

## Caso 15

**A-ig-15 · Rechazo técnico · lugar_sin_respaldo:La Rioja**

> Logroño será sede de la muestra de verano
>
> La ciudad de Logroño, en España, albergará próximamente la muestra de verano. La organización a cargo del evento tiene su sede en La Rioja, España. Por el momento no se han confirmado fechas específicas para su realización.

**D-ig-15 · Rechazo técnico · lugar_sin_respaldo:La Rioja**

> La muestra de verano se realizará en Logroño
>
> La muestra de verano tendrá lugar en Logroño, España. La organización a cargo del evento tiene su sede en La Rioja, España.

**G-ig-15 · Pasa validación técnica**

> Se realizará la muestra de verano
>
> La muestra de verano tendrá lugar en Logroño, España.

## Caso 16

**A-ig-16 · Rechazo técnico · acción_sin_respaldo**

> Abrieron las inscripciones para el turno tarde
>
> La escuela informó que ya se encuentra abierta la convocatoria para nuevos estudiantes. Actualmente, hay cupos disponibles específicamente para el turno tarde. Quienes tengan interés en sumarse a la institución pueden acercarse para realizar el trámite de inscripción.

**D-ig-16 · Pasa validación técnica**

> La escuela abrió la inscripción para el turno tarde
>
> La escuela abrió la inscripción para nuevos estudiantes. Según se informó, hay cupos disponibles específicamente para el turno tarde.

## Caso 17

**A-ig-17 · Rechazo técnico · possibility_lost**

> La reapertura de la ruta está prevista para el martes
>
> El personal vial realizará una inspección técnica en el puente este lunes para evaluar su estado. De los resultados de esta revisión dependerá la habilitación del tránsito. Mientras tanto, se mantiene el desvío obligatorio por el camino viejo, el cual está disponible exclusivamente para vehículos livianos.

**D-ig-17 · Pasa validación técnica**

> La ruta podría reabrir el martes tras una inspección
>
> La ruta podría quedar habilitada nuevamente el martes, aunque la reapertura está sujeta a una inspección que realizará el personal vial este lunes sobre el puente.
>
> Mientras se aguarda el resultado de la revisión, se mantiene vigente el desvío por el camino viejo. Es importante tener en cuenta que este camino alternativo solo está habilitado para vehículos livianos.

## Caso 18

**A-ig-18 · Rechazo técnico · negation_lost**

> Cambios en la atención de guardia hospitalaria
>
> La guardia nueva del hospital no abrirá sus puertas según lo previsto. Por este motivo, la institución mantendrá el funcionamiento de su guardia anterior para la atención de los pacientes.

**D-ig-18 · Rechazo técnico · negation_lost**

> Cambios en la atención de guardia hospitalaria
>
> La guardia nueva del hospital no abrirá sus puertas. Ante esta situación, el centro de salud mantiene el funcionamiento de la guardia anterior para la atención de los pacientes.

**G-ig-18 · Rechazo técnico · negation_lost**

> La guardia nueva del hospital no abrirá
>
> El hospital no abrirá la guardia nueva. La atención de urgencias se mantiene en la guardia anterior.

## Caso 19

**A-ig-19 · Rechazo técnico · attribution_lost**

> Entrega de nuevos equipos en el centro vecinal
>
> La comuna informó la recepción de 12 equipos, los cuales fueron entregados en las instalaciones del centro vecinal.

**D-ig-19 · Rechazo técnico · attribution_lost**

> Entregaron 12 equipos en un centro vecinal
>
> Según la comuna, se realizó la entrega de 12 equipos. La actividad tuvo lugar en el centro vecinal.

**G-ig-19 · Pasa validación técnica**

> Según la comuna, llegaron 12 equipos
>
> Según la comuna, llegaron 12 equipos. La entrega de los mismos se realizó en el centro vecinal.

## Caso 20

**A-ig-20 · Pasa validación técnica**

> Una artista confirmó su presentación en el teatro
>
> La artista anunció que volverá a los escenarios con una función confirmada en el teatro. Durante un breve mensaje, la protagonista declaró: «Voy a cantar». Por el momento no se brindaron más detalles sobre la fecha exacta ni el repertorio que integrará la presentación.

**D-ig-20 · Rechazo técnico · cita_ajena, estado_sin_respaldo**

> La artista confirmó que brindará un espectáculo en el teatro
>
> La artista anunció su presentación al declarar que "voy a cantar". El show se llevará a cabo en el teatro.

**G-ig-20 · Pasa validación técnica**

> Una artista anunció su presentación en el teatro
>
> La artista manifestó «Voy a cantar» en relación a una futura presentación. El evento se realizará en el teatro.

## Caso 21

**A-ig-21 · Pasa validación técnica**

> El museo mantiene sus puertas abiertas al público
>
> El museo se encuentra recibiendo visitas. El acceso a las instalaciones es libre para toda la comunidad.

**D-ig-21 · Pasa validación técnica**

> El museo se encuentra abierto para visitas
>
> El museo recibe visitas con entrada libre.

## Caso 22

**A-ig-22 · Rechazo técnico · nombre_ajeno, unsupported_place**

> El precio del pan en abril
>
> Durante el mes de abril, el valor del kilo de pan se ubicó en 900 pesos, de acuerdo con la información publicada por el medio Nueva Rioja.

**D-ig-22 · Pasa validación técnica**

> El kilo de pan alcanzó los 900 pesos
>
> El precio del kilo de pan se ubicó en 900 pesos. Esta medición corresponde al mes de abril.

## Caso 23

**A-ig-23 · Pasa validación técnica**

> La comisión postergó el debate legislativo para este viernes
>
> La comisión parlamentaria confirmó el cambio de fecha para el tratamiento del debate, que finalmente tendrá lugar el próximo viernes. Según informaron desde la sede legislativa, a pesar de la modificación en el cronograma, el temario original de la sesión se mantiene sin alteraciones. Por el momento, esta es la única actualización confirmada sobre el proceso.

**D-ig-23 · Pasa validación técnica**

> Cambio de fecha para el debate
>
> La comisión pasó el debate para el viernes. El temario previsto se mantiene sin modificaciones.

## Caso 24

**A-ig-24 · Pasa validación técnica**

> El club habilitó la pileta para los socios
>
> La institución informó que la pileta ya se encuentra habilitada. Los socios podrán utilizar las instalaciones durante el horario de la tarde.

**D-ig-24 · Pasa validación técnica**

> El club habilitó el uso de la pileta
>
> El club habilitó la pileta para sus socios. El uso de las instalaciones está permitido durante la tarde.

## Caso 25

**A-ig-25 · Rechazo técnico · nombre_ajeno**

> Investigan presuntas irregularidades tras denuncia judicial
>
> La fiscalía recibió documentación vinculada a una investigación por presuntas irregularidades. Según informó el medio Nuevarioja, el material ya se encuentra bajo análisis del Ministerio Público Fiscal para determinar si existen elementos que configuren un delito. Por el momento, la causa se encuentra en la etapa inicial de recepción de pruebas, sin que se hayan determinado responsabilidades hasta el momento.

**D-ig-25 · Rechazo técnico · detalle_judicial_ajeno**

> Investigan presuntas irregularidades
>
> La fiscalía recibió documentación vinculada a una causa en la que se investigan presuntas irregularidades. Según informó la fuente, el material ya se encuentra bajo análisis de las autoridades competentes.

**G-ig-25 · Pasa validación técnica**

> Investigan presuntas irregularidades
>
> La fiscalía recibió documentación en el marco de una investigación por presuntas irregularidades.

## Caso 26

**A-ig-26 · Pasa validación técnica**

> Horarios y reglas de ingreso en el parque
>
> El parque se encuentra habilitado para recibir visitantes los días domingo. Se recuerda a la comunidad que, por disposición vigente, no está permitido el ingreso de mascotas al predio.

**D-ig-26 · Pasa validación técnica**

> El parque abre los domingos con restricciones de acceso
>
> El parque se encuentra habilitado para el público los días domingo.
>
> Al respecto, se informó que no se permite el ingreso de mascotas en el predio.

## Caso 27

**A-ig-27 · Pasa validación técnica**

> Abren un taller de lectura en Villa Unión
>
> Se organiza un taller abierto a la comunidad en Villa Unión. La propuesta se centra en actividades de lectura para los interesados en participar de este espacio cultural.

**D-ig-27 · Pasa validación técnica**

> Villa Unión será sede de un taller abierto de lectura
>
> Villa Unión contará con un taller abierto que incluye actividades de lectura.

## Caso 28

**A-ig-28 · Pasa validación técnica**

> Confirmaron la fecha para la final del torneo
>
> Se oficializó que el partido que definirá el campeonato se disputará en la ciudad de Chilecito. El encuentro será decisivo para conocer al ganador del torneo.

**D-ig-28 · Rechazo técnico · estado_sin_respaldo**

> Se confirmó la nueva fecha para la definición del torneo
>
> El partido que define el torneo se jugará en Chilecito.

**G-ig-28 · Pasa validación técnica**

> El partido que define el torneo se juega en Chilecito
>
> El encuentro que define el torneo se juega en Chilecito.

## Caso 29

**A-ig-29 · Rechazo técnico · horario_superado**

> Cambio de horario para el registro
>
> La organización comunicó una rectificación sobre el cronograma del encuentro. El registro, que inicialmente estaba previsto para las 08:00, finalmente abrirá sus puertas a las 11:00. Esta información fue difundida de manera oficial por los responsables del evento.

**D-ig-29 · Rechazo técnico · horario_superado**

> Cambió el horario de apertura del registro
>
> La organización difundió el programa del encuentro y rectificó el horario de inicio. El registro, que originalmente iba a abrir a las 08:00, finalmente lo hará a las 11:00.

**G-ig-29 · Rechazo técnico · horario_superado**

> Cambio en el horario de apertura del registro
>
> El registro abrirá a las 11:00. Esta información rectifica el horario previsto originalmente para las 08:00, según el programa difundido por la organización.

## Caso 30

**A-ig-30 · Pasa validación técnica**

> Aviso sin confirmación oficial
>
> Circula un aviso sobre un evento de carácter social, pero la información no cuenta con confirmación oficial hasta el momento. No se estableció una fecha precisa para su realización ni se identificó una localidad específica donde tendría lugar. Se recomienda aguardar por comunicaciones de fuentes oficiales para evitar confusiones.

**D-ig-30 · Pasa validación técnica**

> Aviso sin fecha confirmada
>
> El aviso difundido no cuenta con una fecha confirmada para el evento. Además, la información disponible no identifica una localidad específica donde se llevaría a cabo.
