# Titulares · Gemini real

Pruebas con entradas ficticias. A y E son los controles, D y F los candidatos, G la revisión cuando corresponde. Los extractos incluyen también resultados rechazados. Se muestra la salida del modelo antes de adaptarla al destino. Para contrastar cada dato, ver [entradas](prompts.json) y [JSON completos](gemini.json). El conteo técnico no equivale a evaluación humana.

## Caso 1

**A-title-1 · Pasa validación técnica**

> La biblioteca extiende su atención a los sábados por la mañana

**D-title-1 · Pasa validación técnica**

> La sala de la biblioteca abre los sábados por la mañana

## Caso 2

**A-title-2 · Rechazo técnico · Etiqueta sin respaldo**

> La fiscalía investiga una denuncia en Chilecito y solicitó registros de un local

**D-title-2 · Pasa validación técnica**

> La fiscalía investiga una denuncia en Chilecito sin imputaciones

## Caso 3

**A-title-3 · Rechazo técnico · Titular sin respaldo**

> El Registro de Chepes atiende de 9 a 13 y requiere DNI para solicitar turnos

**D-title-3 · Pasa validación técnica**

> El registro en Chepes atiende de 09:00 a 13:00 y requiere documento

## Caso 4

**A-title-4 · Rechazo técnico · Titular sin respaldo**

> Reabren el teatro tras finalizar las obras de refacción en el techo

**D-title-4 · Rechazo técnico · Titular sin respaldo**

> Reabre el teatro tras finalizar las obras en el techo

## Caso 5

**A-title-5 · Pasa validación técnica**

> La comuna suspendió el festival que estaba programado para este sábado

**D-title-5 · Pasa validación técnica**

> La comuna suspendió el festival

## Caso 6

**A-title-6 · Rechazo técnico · Tema inválido**

> Dos de los cuatro centros registrados en el padrón 2026 abrirán los sábados

**D-title-6 · Pasa validación técnica**

> Dos de los cuatro centros registrados en el padrón de 2026 abren los sábados

## Caso 7

**A-title-7 · Rechazo técnico · Tema inválido**

> El boleto del transporte urbano aumentó un 5% en marzo

**D-title-7 · Pasa validación técnica**

> El pasaje de transporte urbano subió un 5% en marzo

## Caso 8

**A-title-8 · Rechazo técnico · Tema inválido**

> La banda sumó una nueva función a su gira

**D-title-8 · Pasa validación técnica**

> La banda anunció una nueva función en su gira

## Caso 9

**A-title-9 · Rechazo técnico · Tema inválido**

> Un equipo ganó la final del torneo por 2 a 1 con un gol en el segundo tiempo

**D-title-9 · Pasa validación técnica**

> El equipo ganó la final del torneo por 2 a 1

## Caso 10

**A-title-10 · Rechazo técnico · Etiqueta sin respaldo**

> El Concejo debatirá el presupuesto y los fondos para obras en una sesión pública

**D-title-10 · Pasa validación técnica**

> El concejo debatirá el jueves el presupuesto presentado por la comisión de Hacienda

## Caso 11

**A-title-11 · Rechazo técnico · Etiqueta sin respaldo**

> Famatina será sede de una feria regional de libros con participación escolar

**D-title-11 · Pasa validación técnica**

> Feria de libros en Famatina: escuelas pueden inscribir proyectos hasta el viernes

## Caso 12

**A-title-12 · Rechazo técnico · Tema inválido**

> Inició la campaña nacional de vacunación para personal de salud

**D-title-12 · Pasa validación técnica**

> La campaña de vacunación tiene alcance nacional y prioriza al personal de salud

## Caso 13

**A-title-13 · Rechazo técnico · Etiqueta sin respaldo**

> Cortes de tránsito en Chepes y Chamical por obras en la red de agua

**D-title-13 · Pasa validación técnica**

> Registran cortes en Chepes y Chamical por obras en la red de agua

## Caso 14

**A-title-14 · Rechazo técnico · Titular sin respaldo**

> Una entidad abrió una nueva oficina en Mendoza y mantiene su sede en Chilecito

**D-title-14 · Pasa validación técnica**

> Abrió una nueva oficina de la entidad en Mendoza

## Caso 15

**A-title-15 · Rechazo técnico · Etiqueta sin respaldo**

> Realizarán la muestra de verano en la ciudad de Logroño

**D-title-15 · Pasa validación técnica**

> Realizarán la muestra de verano en Logroño

## Caso 16

**A-title-16 · Pasa validación técnica**

> Abrieron las inscripciones escolares con cupos disponibles para el turno tarde

**D-title-16 · Pasa validación técnica**

> La escuela abrió la inscripción con cupos para el turno tarde

## Caso 17

**A-title-17 · Rechazo técnico · Tema inválido**

> La ruta podría reabrir el martes tras una inspección en el puente

**D-title-17 · Pasa validación técnica**

> La ruta podría reabrir el martes tras la inspección del puente

## Caso 18

**A-title-18 · Rechazo técnico · Titular sin respaldo**

> El hospital mantiene la guardia anterior y no abrirá el nuevo sector

**D-title-18 · Rechazo técnico · Titular sin respaldo**

> El hospital mantiene la guardia anterior y no abrirá la nueva

## Caso 19

**A-title-19 · Rechazo técnico · Titular sin respaldo**

> La comuna recibió 12 equipos en el centro vecinal

**D-title-19 · Rechazo técnico · Titular sin respaldo**

> La comuna entregó 12 equipos en el centro vecinal

## Caso 20

**A-title-20 · Rechazo técnico · Tema inválido**

> Una artista confirmó que brindará un show en el teatro

**D-title-20 · Rechazo técnico · Titular sin respaldo**

> La artista confirmó que cantará en el teatro

## Caso 21

**A-title-21 · Rechazo técnico · Etiqueta sin respaldo**

> El museo mantiene sus puertas abiertas con entrada gratuita

**D-title-21 · Pasa validación técnica**

> El museo recibe visitas con entrada libre

## Caso 22

**A-title-22 · Rechazo técnico · Tema inválido**

> El kilo de pan alcanzó los 900 pesos en abril

**D-title-22 · Pasa validación técnica**

> El kilo de pan cuesta 900 pesos según la medición de abril

## Caso 23

**A-title-23 · Rechazo técnico · Tema inválido**

> La comisión postergó el debate para el próximo viernes manteniendo el temario

**D-title-23 · Pasa validación técnica**

> La comisión postergó el debate para el viernes y mantiene el temario

## Caso 24

**A-title-24 · Rechazo técnico · Tema inválido**

> El club habilitó la pileta para el uso de sus socios por la tarde

**D-title-24 · Pasa validación técnica**

> El club habilitó la pileta para el uso de los socios por la tarde

## Caso 25

**A-title-25 · Rechazo técnico · Tema inválido**

> La fiscalía investiga presuntas irregularidades tras recibir documentación

**D-title-25 · Pasa validación técnica**

> Investigan presuntas irregularidades tras la recepción de documentación en la fiscalía

## Caso 26

**A-title-26 · Rechazo técnico · Tema inválido**

> El parque abre los domingos y prohíbe el ingreso de mascotas

**D-title-26 · Pasa validación técnica**

> El parque abre los domingos y no se permite el ingreso de mascotas

## Caso 27

**A-title-27 · Rechazo técnico · Etiqueta sin respaldo**

> Realizarán un taller abierto con actividades de lectura en Villa Unión

**D-title-27 · Pasa validación técnica**

> Realizarán un taller abierto con lectura en Villa Unión

## Caso 28

**A-title-28 · Rechazo técnico · Etiqueta sin respaldo**

> El partido definitorio del torneo se jugará en Chilecito

**D-title-28 · Pasa validación técnica**

> El partido que define el torneo se juega en Chilecito

## Caso 29

**A-title-29 · Rechazo técnico · Tema inválido**

> El registro modificó su horario de apertura y abrirá a las 11:00

**D-title-29 · Pasa validación técnica**

> El registro abre a las 11:00

## Caso 30

**A-title-30 · Rechazo técnico · Tema inválido**

> Aviso sin confirmación de fecha ni lugar

**D-title-30 · Pasa validación técnica**

> Aviso sin fecha confirmada
