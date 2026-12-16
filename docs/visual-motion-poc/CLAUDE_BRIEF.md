# La Voz Riojana — Rediseño audiovisual y motor gráfico automatizable
## Brief maestro para Claude · 16 de diciembre de 2026

**Mandato:** investigar, diseñar, implementar y demostrar un salto cualitativo real en los videos de La Voz Riojana. Esta es una fase de desarrollo visual experimental, no una autorización de despliegue ni una refactorización integral de la operación.

**Rama de trabajo:** `claude/visual-motion-poc-2026-12-16` (creada desde `main`).  
**Presupuesto máximo acumulado de llamadas a IA para esta fase:** USD 0,50. No es un objetivo de gasto ni una autorización para consumir otros servicios de pago.  
**Entrega principal:** video antes/después con exactamente la misma noticia real, archivos reproducibles en GitHub y actualización del Artifact existente de Claude.  
**Gate de salida:** aprobación audiovisual expresa del propietario. No merge, publicación ni despliegue antes de ella.

---

## 1. Leé esto antes de escribir código

Actuá como un equipo de dirección de arte, motion design, edición de video, diseño de información, ingeniería gráfica y desarrollo de software para medios digitales.

No estamos buscando mejorar un par de bordes, cambiar colores, hacer más tests, producir otro reporte de arquitectura ni sumar un parámetro a una plantilla. Estamos intentando que una persona que está desplazándose por Instagram o Facebook se detenga porque la pieza se ve atractiva, y permanezca mirando porque la edición explica la noticia de una manera visualmente interesante.

El responsable dedicó horas a definir una refactorización anterior con Codex. El resultado visual fue rechazado. Se sintió como una regresión: videos lineales, carteles repetidos, ilustraciones geométricas rudimentarias, voz de demostración desagradable, poca variedad de recursos y prácticamente la misma composición repetida durante todo el video. No queremos volver a hacer un proceso que consuma otra tarde en desarrollar una solución técnicamente correcta pero visualmente pobre.

El foco actual es **qué se ve y qué se escucha en el MP4 final**, no cuántos archivos cambian. La información ya existe. Falta edición audiovisual.

Tenés libertad para replantear las decisiones visuales anteriores, reutilizar lo que realmente sirve y descartar lo que no. No estás obligado a mantener la forma actual de implementar los gráficos, ni a reemplazar todo Remotion por principio. El motor debe servir al diseño.

No respondas sólo con un plan, un listado de tecnologías, un storyboard, mockups o un documento. Implementá un prototipo funcional, ejecutalo, renderizá los videos reales, revisalos y entregá la evidencia. Si alguna capacidad no está disponible, identificá el bloqueo y completá lo que sí sea viable; no inventes resultados.

### Jerarquía de decisiones

1. Calidad gráfica y audiovisual.
2. Capacidad de llamar y sostener la atención, sin deteriorar la fidelidad periodística.
3. Variedad real de recursos, composiciones, movimiento y ritmo.
4. Reproducibilidad automática sin un agente que edite cada video.
5. Viabilidad técnica y protección del sistema productivo.
6. Optimización e integración definitiva (fase posterior).

Los puntos 1–4 son simultáneamente obligatorios: una demo hermosa hecha a medida de una sola noticia no es una solución, y un sistema automatizable que produce videos feos tampoco.

## 2. Contexto del repositorio y diagnóstico de lo anterior

Leé `docs/PRODUCT.md`, `docs/CURRENT_STATE.md`, `docs/ARCHITECTURE.md`, `docs/METRICS.md`, `docs/BACKLOG.md`, `docs/DECISIONS.md`, `docs/KNOWN_ISSUES.md`, `docs/NIGHTLY_NEWSCAST.md`, `README.md` y las instrucciones y skills del repo aplicables (incluida `.claude/skills/lvr-video-qa` si existe). Contrastá documentación con código y estado de ramas. La documentación histórica no prueba qué versión está efectivamente desplegada hoy.

Recuperá tu auditoría anterior y el contexto del Artifact actual. Los requisitos de este brief son la prioridad de esta nueva fase. Si hay discrepancias, registralas, no asumas que una decisión estética previa fue aprobada.

Revisá especialmente:

- `remotion/src/Root.tsx`, `remotion/src/v2/register.tsx`, `remotion/src/v2/EditorialReelV2.tsx`, `remotion/src/v2/newscast5/`, helpers gráficos, componentes, tokens, fuentes, assets y el planificador existente.
- `utils/visual_v2_props.py`, `utils/remotion_renderer.py`, `utils/newscast_v5.py` si corresponde, y la biblioteca de medios/noticias. Identificá las rutas efectivas en tu checkout.
- El commit histórico rechazado `275c2818089591f2c374fb2ff47c268878cdd6fe` y sus archivos en `docs/refactor/evidence/high-final/release-ready/`. Inspeccionalo sin incorporarlo ciegamente a la rama.
- En dicho commit: `remotion/src/v2/Narrative.tsx` contiene `FactPanel`, una caja de 810 px de ancho, posición fija (left 70, top 510), desplazamiento vertical de 36 px y variantes de color/tipo. Las cinco clases narrativas no constituyen cinco lenguajes visuales. `Narrative` muestra la imagen únicamente en la escena inicial y luego reemplaza el contenido por titular, panel y número.
- `art.py` dibuja una ilustración de libro con círculos y paths, otra de paisaje y otra musical. Son simulaciones, no evidencia suficiente de calidad editorial.
- `motion.py` usa una voz sintética local de prueba, `--scale=0.5`, una ilustración por historia y, en el resumen de prueba, `music=None` y `sfx=[]`. No confundas estas decisiones de la demo con todas las capacidades ya existentes en el sistema.
- `results.json` de ese commit registra `approved_by_human=false`, `deployment=false` y pruebas técnicas. Es evidencia de ejecución, no de aceptación artística.
- En la línea base de main existen composiciones que manejan imágenes/videos, mapas, tomas, subtítulos cinéticos, audio y transiciones. Inventariá cuáles están implementadas, cuáles realmente se usan y cuáles son reaprovechables; no digas que se parte de cero.

**Diagnóstico de trabajo:** el cuello de botella es la escasa capacidad de traducir semánticamente la noticia a una edición gráfica variada. No sabemos todavía cuál es el impacto cuantitativo sobre alcance o retención: no inventes métricas de audiencia ni garantías de viralidad. La evidencia de rechazo es cualitativa del propietario y el código anterior explica parte de la repetición.

La petición histórica era pasar de veinte y tantos componentes a cuarenta y tantos. La cantidad exacta previa y el catálogo completo no se verificaron en esta conversación. Auditá esa base antes de afirmar un número. Lo importante es ampliar la diversidad funcional, no contar cinco colores de la misma tarjeta como cinco componentes.

## 3. Dirección creativa: qué se quiere ver

Buscamos un medio digital local, moderno, con identidad reconocible, energía, contraste, profundidad y acabado profesional. No una presentación PowerPoint, una página web grabada, una sucesión de diapositivas o un fondo estático con textos que entran uno detrás de otro.

### 3.1 Gancho visual (hook)

Los primeros instantes tienen que comunicar la noticia y llamar la atención de alguien que hace scroll, incluso con el audio silenciado. Arrancá con un hecho, una imagen o un movimiento significativo. La marca debe acompañar, no retrasar la información con una intro larga.

El hook debe depender del tema y la relevancia. Una noticia policial realmente urgente puede tener una baliza gráfica, un barrido lumínico y un titular de alto impacto. Una noticia de calor puede comenzar con un termómetro que escala, un sol intenso y una deformación del aire. Una noticia deportiva puede arrancar con marcador y acción. Una noticia de servicio puede empezar mostrando directamente lo que le cambia al ciudadano.

No uses «URGENTE» en noticias rutinarias. No uses sonido o imágenes que simulen un alerta oficial ni atribuyas a los hechos efectos o gravedad que la fuente no respalda. Evitá destellos rápidos o molestos; el efecto de baliza puede resolverse con barridos suaves de luz. El diseño debe ser accesible, no estridente por defecto.

### 3.2 Retención durante el cuerpo

El gráfico tiene que **contar la noticia**, no decorar un cartel. Cuando la narración menciona un dato o fenómeno, la escena lo representa visualmente. Cada unidad de información puede tener su propio tratamiento.

Queremos densidad gráfica alta: varios elementos con movimiento coordinado, diferentes planos, máscaras, recortes, texturas, capas de primer plano y fondo, cámaras, tipografía, datos y objetos. Alta densidad no significa saturar la pantalla ni mover todo al mismo tiempo; organizá la jerarquía con un protagonista claro, recursos secundarios y momentos de descanso.

Que haya cambios de composición dentro de un mismo video: pantalla completa, fotografías recortadas, composición asimétrica, split screen, mosaicos, objetos en primer plano, fondos con profundidad, infografía como protagonista, titular grande, texto integrado sobre la escena, transiciones de espacio y escala. Evitá que todas las escenas tengan el mismo fondo, el mismo rectángulo y el mismo lugar del titular.

El movimiento tiene que existir **dentro** de la escena y **entre** escenas. Movimiento de cámara, paralaje, partículas, deformación, revelado, transformaciones, animación de objetos y datos, transiciones motivadas por la narración. No depender sólo de `opacity`, `translateY` y una entrada con zoom.

Variá ritmos y curvas según la intención. Una transición de datos no necesita ser igual a una transición de fotos. La continuidad gráfica y la identidad de LVR deben mantenerse incluso cuando cambia completamente el layout.

### 3.3 Subtítulos integrados y tipografía cinética

Cuando hablamos de subtítulos, no nos referimos a una barra fija en la parte inferior. Queremos texto narrativo que **forme parte de la composición**, sincronizado razonablemente con la voz.

Una palabra clave puede aparecer junto a un objeto, detrás de un recorte, como una cifra dentro de un instrumento, o revelar una forma animada. Ejemplo: «tormenta» interactúa con una nube; «42°» se integra al medidor de calor; «Chilecito» se ancla al mapa y aparece junto a la fotografía pertinente.

Mantené legibilidad y comprensión sin audio. Diferenciá texto de apoyo, cifras, rótulos y transcripción. No hace falta convertir cada palabra de relleno en un efecto; usá un subtitulado legible de respaldo cuando corresponda. Conservá el sentido literal y las unidades. El sincronismo inicial puede usar alineación y recursos ya disponibles; no conviertas esta fase en una reconstrucción integral del generador de captions sociales o de guiones.

### 3.4 Cierre y CTA

El cierre también tiene que tener edición, identidad y movimiento, no el mismo cartel de «seguinos» pegado al final de todos los videos.

Variantes de llamada a la acción: compartir información útil, guardar un aviso, comentar una pregunta pertinente, leer la nota completa o seguir el medio. Selección según tipo de noticia. Visualmente: flechas, iconografía animada, burbujas, tarjetas que se reordenan, una interacción de guardado, una transición desde el último gráfico al cierre. No simules interacciones reales de la plataforma. En tragedias y noticias sensibles evitá CTA frívolos o de engagement oportunista. No inventes notificaciones ni comentarios de usuarios.

### 3.5 Qué NO queremos

- Un conjunto de cajas CSS cuya única variación sea el texto o el color.
- Un componente único para todo el cuerpo del video, repetido en bucle.
- La misma fotografía con cinco zooms presentada como cinco fuentes visuales.
- Una sola ilustración al inicio y luego únicamente texto.
- Dibujos geométricos hechos de círculos, cuadrados y paths improvisados sin calidad artística.
- El mismo titular, la misma ubicación y el mismo cartel en cada escena.
- Ilustraciones que parecen clip art genérico o visuales de 2017.
- Efectos aleatorios que no aportan significado, lluvia de partículas permanente, texto ilegible, transiciones por decorar.
- Voz de sistema operativo ni material ficticio utilizado para aparentar una entrega final.
- Copiar el estilo de otro medio de forma literal o reutilizar material sin autorización.
- Presentar un screenshot bonito, una animación aislada o un test verde como si equivalieran a un video completo satisfactorio.

## 4. Biblioteca gráfica: diversidad semántica, no 48 cajas

Construí una biblioteca reutilizable de recursos gráficos y componentes animados con capacidades realmente distintas. El objetivo de diseño es del orden de cuarenta a cincuenta componentes semánticos (catálogo orientativo de 48 abajo), ampliando lo existente donde aporte valor. No se trata de usar todos en cada video. Un mismo componente puede combinarse con otros y tener variantes funcionales; no cuentes cambios cosméticos como componentes nuevos.

Los componentes pueden ser efectos, objetos, sistemas de datos, tratamientos fotográficos, layouts, transiciones o bloques animados. Cada uno debe tener una función narrativa clara y entradas reutilizables. Podés reformular el catálogo si encontrás recursos existentes mejores. Mostrá inventario de lo que efectivamente implementaste, lo heredado, lo pendiente y por qué. No simules completitud con stubs ni aliases. Priorizá una variedad amplia y acabada por sobre cantidad ficticia.

| Familia | ID | Recurso y propósito |
|---|---|---|
| Clima | 01 | Tormenta: nube multicapa, gotas y relámpago ilustrativo |
| Clima | 02 | Lluvia: intensidad visual parametrizable por el dato disponible |
| Clima | 03 | Viento: partículas, objetos o trazos con dirección y velocidad |
| Clima | 04 | Granizo: partículas con caída y rebote ilustrativo |
| Clima | 05 | Termómetro: escala, nivel animado, cifra y unidad exactas |
| Clima | 06 | Sol/calor: halo, distorsión térmica, rayos y contraste |
| Clima | 07 | Protección solar: pictogramas de sombra, agua, gorra o protector según recomendaciones respaldadas |
| Clima | 08 | Mapa meteorológico: marcadores, regiones, trayectoria o pronóstico respaldado |
| Seguridad/emergencias | 09 | Baliza: barrido de luz y acento de urgencia moderado |
| Seguridad/emergencias | 10 | Incendio: fuego/humo/brasas claramente gráficos, no recreación engañosa |
| Seguridad/emergencias | 11 | Cinta de precaución: revelado y barrido editorial |
| Seguridad/emergencias | 12 | Alerta: símbolo, severidad y texto contextual |
| Geografía | 13 | Mapa: zoom de provincia a localidad real, marcador y etiqueta |
| Geografía | 14 | Ruta: trazado animado de recorrido verificado |
| Geografía | 15 | Mapa a fotografía: transición por foco geográfico sin inventar ubicación |
| Tiempo/servicio | 16 | Reloj: horario y manecillas o dígitos animados |
| Tiempo/servicio | 17 | Calendario: fecha, días y eventos destacados |
| Tiempo/servicio | 18 | Línea temporal: hechos secuenciales con hitos |
| Tiempo/servicio | 19 | Pasos: secuencia de instrucciones con iconos y progreso |
| Tiempo/servicio | 20 | Electricidad/corte: red o icono de energía que se apaga y recupera sólo si consta |
| Tiempo/servicio | 21 | Transporte: icono/vehículo, recorrido y paradas reales |
| Economía | 22 | Monedas o billetes: objetos estilizados, conteo y denominación verificable |
| Economía | 23 | Comparación de precios: dos valores y diferencia calculada |
| Economía | 24 | Evolución de precio: línea o trayectoria con datos y escala correctos |
| Datos | 25 | Contador: número animado con unidad y contexto |
| Datos | 26 | Porcentaje: anillo o medidor proporcional |
| Datos | 27 | Barras comparativas: longitud proporcional, etiquetas y escala |
| Datos | 28 | Distribución: gráfico de composición con denominador explícito |
| Datos | 29 | Indicador de cambio: flechas, valor y período de referencia |
| Datos | 30 | Ranking: filas o posiciones animadas sin fabricar orden ni datos |
| Deportes | 31 | Marcador deportivo: equipos, resultado y estado |
| Deportes | 32 | Cronómetro deportivo: tiempo real informado, no reconstrucción falsa |
| Deportes | 33 | Pizarra táctica: esquemas genéricos ilustrativos o datos verificados |
| Política/documentos | 34 | Documento: páginas que se despliegan y resaltado de fragmento real |
| Política/documentos | 35 | Votación: resultado, votos y proporciones verificadas |
| Fotografía | 36 | Foto hero: revelado por máscara y enfoque automático |
| Fotografía | 37 | Foto con profundidad: paralaje 2.5D, separación automática cuando sea viable |
| Fotografía | 38 | Collage: múltiples fotografías pertinentes con planos independientes |
| Fotografía | 39 | Split screen: contraste o antes/después sólo con imágenes pertinentes |
| Fotografía | 40 | Recorte de sujeto: máscara/contorno, fondo con profundidad y tratamiento seguro |
| Fotografía | 41 | Mosaico de video/foto: montaje con foco cambiante y paneo |
| Tipografía | 42 | Titular hero: tipografía cinética con revelado por letras/palabras |
| Tipografía | 43 | Sello/cinta editorial: rótulo de contexto, no plantilla universal |
| Tipografía | 44 | Texto flotante anclado a objeto o mapa |
| Tipografía | 45 | Panel informativo: varios layouts de cartel, transparente, diagonal, compacto o expandido |
| CTA | 46 | Compartir: iconografía y trayectoria animada |
| CTA | 47 | Guardar: animación de marcador y mensaje útil |
| CTA | 48 | Comentar/seguir: burbuja o cierre de marca con variantes contextuales |

Este catálogo es una base propuesta, no una lista rígida ni una afirmación de que todo existe. Podés agregar recursos de salud, educación, cultura, turismo, siniestros, agenda y sociedad con criterio editorial. Reutilizá gráficos transversales siempre que no colapsen todas las noticias en el mismo diseño.

### Composición y sinergia

Separá recursos de composición. Los recursos son ladrillos; la escena es el resultado de su combinación. Necesitamos varias gramáticas de layout, varios tratamientos de medios, movimientos de cámara, transiciones y curvas temporales. No hace falta un componente por cada noticia: queremos un espacio combinatorio amplio, controlado y repetible.

Ejemplos de interacción (no hardcodear estos ejemplos en función del artículo):

- El viento modifica la dirección de partículas y arrastra de forma legible parte de la tipografía.
- Un termómetro sube con la cifra, el fondo muestra distorsión térmica y la escena siguiente incorpora medidas de protección mediante objetos animados. Si se usa una ruptura de termómetro como metáfora, no debe falsear la medición.
- El mapa acerca una localidad y pasa a una imagen real pertinente con una transición de escala.
- El titular se revela mediante una máscara vinculada al objeto de la escena, en vez de entrar siempre desde abajo.
- Una cifra se descompone en elementos proporcionales y después se integra en un gráfico comparativo.
- El último elemento de una escena se convierte visualmente en el primero de la siguiente, cuando tiene sentido.

No uses componentes sin datos suficientes. Los gráficos de cifras necesitan números; los mapas requieren ubicaciones respaldadas; una noticia sin fotos suficientes puede usar tipografía e infografía verificable, no fotos inventadas.

## 5. Tecnologías: exploración y libertad de motor

La preferencia expresada es explorar **PixiJS para gráficos 2D** y recursos tridimensionales (3D) que aporten valor visual. PixiJS por sí mismo es principalmente un motor 2D; no asumas que existe una solución 3D nativa equivalente ni prometas compatibilidad sin probarla. Evaluá Three.js u otra tecnología apropiada para 3D real, además de recursos 2.5D.

Investigar con documentación y versiones actuales, y realizar una prueba concreta de capacidades de:

- PixiJS: canvas, sprites, Graphics, texturas, filtros, máscaras, partículas, composición por capas, shaders si corresponde.
- Three.js: objetos, materiales, iluminación, cámara, profundidad, efectos 3D; usar sólo donde haga diferencia.
- Motion Canvas: escenas vectoriales, trazados y composición animada por código, como opción o complemento.
- Paper.js, SVG de calidad, Rive/Lottie o similares: considerar recursos vectoriales/animaciones preconstruidas cuando sus licencias y render determinista lo permitan.
- Remotion: evaluar si conviene mantenerlo como compositor/renderizador de secuencias, voz y exportación, integrado con superficies Canvas/WebGL, o usar otro motor. No descartar su infraestructura estable por prejuicio.
- FFmpeg: mezcla, normalización, ensamblado y exportación cuando corresponda; no convertirlo en una colección de plantillas pobres.
- Assets: utilizar ilustración vectorial de calidad, iconografía autorizada, fotografías/videos pertinentes y objetos/modelos 3D con licencias compatibles. No recrear artesanalmente clip art rudimentario por ahorrar una búsqueda.

No hay obligación de instalar todas estas herramientas. No sumar dependencias sin beneficio real. Elegí una combinación principal y justificá brevemente en base a una prueba visual, disponibilidad del entorno Windows-first, GPU o render headless, licencias, determinismo y capacidad de ejecución futura sin agente. La prioridad de PixiJS es exploratoria, no una orden de casarse con la herramienta.

Si hay problemas de WebGL/headless, documentá y resolvé con alternativa viable: render a texturas, secuencia de frames, software rendering u otra ruta. No escondas el fallo con un video editado manualmente. El motor debe poder exportar MP4 por código, con assets locales y tiempos controlados; no depender de requestAnimationFrame o reloj real para la captura.

La tecnología no sustituye dirección artística. Antes de consolidarla, mirá referencias actuales de motion design editorial y video informativo de redes, identificá qué recursos concretos funcionan y utilizá referencias como inspiración, no como contenido apropiado. Registrá fuentes y enlaces. No hace falta implementar un editor visual, una plataforma 3D general ni un motor de física completo.

## 6. Datos reales: la comparación debe representar un producto real

Usá exclusivamente noticias reales ya scrapeadas/almacenadas por La Voz Riojana. Aprovechá la biblioteca local, artículos procesados, guiones existentes y material multimedia legítimamente disponible. Revisá dónde están las fuentes en tu entorno (por ejemplo `data/newscast_library.json`, biblioteca multimedia y archivos de notas que documenta el repo). Leé de forma segura y trabajá sobre copias aisladas. No ejecutes el ciclo productivo ni vuelvas a scrapear indiscriminadamente si ya hay material.

- Seleccioná una noticia real con suficientes datos y medios que permita demostrar un hook, cambios visuales, cifras o información útil y CTA. El mismo artículo y los mismos hechos serán la base del antes y después.
- Utilizá fotografías y videos reales pertinentes a esa noticia, con derechos de uso adecuados también para una publicación pública de evidencia en GitHub. No asumir que haber scrapeado una imagen concede derecho a redistribuirla.
- Usá el audio/locución de producción existente cuando esté disponible, o generá una locución natural con el proveedor aprobado dentro del presupuesto. Conservá el acento español argentino/riojano del medio si ya está configurado. Para comparar lo gráfico, idealmente exactamente el mismo archivo de voz, guion y conjunto de recursos fuente en ambos renders. Si la línea base no admite la misma voz, o hay otra diferencia inevitable, documentala y no la ocultes.
- Una mejora de tratamiento gráfico puede usar más recursos reales del mismo conjunto de entrada; no obligues a mostrar exactamente los mismos planos si eso impide demostrar el motor. No cambies los hechos.
- Si necesitás gráficos generativos, que sean reconocibles como recursos ilustrativos, no falsas imágenes documentales. No inventes escena de incendio, personas, víctimas, horarios, ubicación, cifras ni detalles de los hechos.
- Evitá contenido sensible en las demos cuando no sea necesario. No expongas datos personales privados, credenciales, metadatos sensibles ni información interna en el repo público.
- No uses noticias ficticias, fotos genéricas sin relación, voz de Windows de prueba, sustitutos engañosos o placeholders como entrega audiovisual.
- Si no tenés acceso a noticias reales o a medios con autorización, registrá el bloqueo; buscá otra noticia real accesible y segura antes de pedir datos. No declares éxito con material ficticio.

No estamos encargando todavía la refactorización de títulos, copies, captions de publicación, contratos Gemini, selección editorial general, scraping, CMS o Meta. Podés usar un plan visual derivado de datos reales con la interfaz mínima para ejecutar el prototipo. Más adelante se integra al pipeline. En esta fase importa que el camino de datos sea viable y que el resultado sea real.

## 7. Automatización real: restricción crítica contra la demo hecha a mano

No queremos que Claude actúe como editor manual por noticia para producir el video de muestra. Queremos que desarrolle un motor que después pueda producir videos equivalentes con código.

### Permitido

Diseñar manualmente recursos gráficos reutilizables, modelos, shaders, presets de cámara, tipografías, reglas, algoritmos y componentes. Definir un catálogo y una gramática visual general. Seleccionar un conjunto de noticias reales para evaluación. Definir un pequeño contrato intermedio si es necesario y usar un proveedor programático de IA autorizado con salida validada, si la selección semántica no se puede resolver razonablemente por reglas.

### Prohibido

- Hardcodear posiciones, palabras, fotos, tiempos de corte, coordenadas de encuadre, escenas o efectos específicos del artículo de la demo dentro del código de render.
- Recortar a mano cada foto, crear máscaras especiales para la noticia de muestra, reconstruir manualmente el montaje en otro editor, o corregir el MP4 individualmente después de renderizar.
- Usar un plan JSON construido a mano exclusivamente para la noticia de muestra y presentarlo como plan automático. Guardar el plan generado por el motor para reproducirlo sí es correcto.
- Depender de Claude, Codex, acceso interactivo a un agente o una sesión humana para cada nueva noticia.
- Usar valores especiales basados en ID, título, nombre de archivo o fecha para que sólo el ejemplo elegido quede bien.
- Seleccionar la mejor salida entre decenas de renders manualmente ajustados y ocultar las demás.

### Ruta mínima automatizable

1. Leer un artículo real por ID/ruta desde una fuente existente en una copia de datos.
2. Identificar hechos y tipos semánticos, usando reglas o un planificador programático con datos validados. La IA puede sugerir selección y composición, no fabricar hechos.
3. Resolver medios automáticamente: orden de prioridad por pertinencia, dimensiones, disponibilidad, procedencia y permisos. Recorte/encuadre con reglas de aspect ratio, foco automático, detección de sujeto si conviene y fallback seguro; no recortar personas de manera engañosa.
4. Elegir recursos y layouts compatibles con esos hechos, duración y medios, con diversidad de familias y prevención de repetición. No seleccionar animaciones al azar sin pertinencia.
5. Construir un plan temporal derivado de guion/voz/duración, con zonas de seguridad, ajuste automático de texto y capas. Usar un reloj de frames y semilla controlada si hay aleatoriedad.
6. Renderizar y exportar desde un comando sin interacción humana. Normalizar audio, validar existencia, duración, códecs y dimensiones.
7. Emitir un manifiesto reproducible con input, recursos, decisiones, seed, versión, coste y advertencias. Asegurar que el plan generado pueda reproducirse sin volver a consultar IA cuando se disponga del plan y assets.

No exigimos ya un contrato de producción definitivo. Sí una CLI o script real que acepte cualquier artículo elegible de la misma fuente y ejecute esta ruta. Documentá el comando exacto y las dependencias. Mantenerlo separado del publicador productivo.

### Prueba fuera de muestra (decisión de validación propuesta)

Además de la pareja principal, ejecutá el mismo comando con al menos dos noticias reales de categorías o geometrías de medios distintas, que no hayan servido para ajustar el diseño de la primera. Idealmente una de clima/servicio y otra policial/economía/local, según disponibilidad. No modificar código, valores específicos del artículo ni el plan a mano entre ejecuciones. Seleccionar de antemano criterios de elegibilidad y registrar IDs antes de renderizar; no esconder muestras fallidas.

Mostrá los renders adicionales aunque sólo sean ejemplos secundarios del motor, o explica concretamente un bloqueo de acceso/derechos/presupuesto. Si el motor se rompe con otro aspecto de imagen, texto largo, falta de foto o dato opcional, arreglá la regla general y volvé a ejecutar sin editar la noticia individual. Si un caso no tiene datos suficientes para una animación, el fallback debe ser editorialmente digno.

No confundas una prueba de estabilidad con aprobar automáticamente la estética. Los videos adicionales demuestran que el motor es reutilizable, no que ya está listo para todas las categorías.

## 8. Criterios de diseño y operación del prototipo

- Formato vertical 9:16, 1080×1920 como evidencia final, 30 fps o configuración equivalente coherente con la línea base. MP4 H.264/AAC compatible con reproducción habitual. Renders de media resolución son válidos sólo como borradores, no como entregable final.
- Legibilidad móvil: revisar safe areas reales, recorte de feed y superposiciones de redes, sin dejar contenido importante debajo de la interfaz. Contraste suficiente y auto-fit probado con textos cortos/largos.
- Fotos y video: preservar aspecto y sentido informativo, evitar recortes destructivos, elegir tratamiento automático según orientación. Incorporar múltiples imágenes y tomas cuando estén disponibles, no forzar fotos ajenas para cumplir un número.
- Motion: cada movimiento con función narrativa. Variación de escala, profundidad, encuadre, curvas y duración; preferir cortes y transiciones que acompañen el contenido. No hacer que toda cifra aparezca con idéntico panel.
- Audio: locución natural, inteligibilidad, música y efectos si aportan y tienen licencia. No tapar la voz, no usar sonidos de alarma engañosos, no obligar a la misma música en toda categoría. Para aislar la mejora gráfica mantené voz y guion comparables; reportá diferencias de sonido.
- Veracidad: las cifras, unidades, localidades, fechas, causas, estados y cronología tienen que corresponder al artículo. No fabricar estadísticas ni atribuir efectos gráficos a sucesos no constatados. No sensacionalizar hechos sensibles.
- Performance: medí duración de render, uso de memoria y recursos relevantes en el entorno real disponible. No optimizar prematuramente a costa de calidad, pero tampoco elegir una arquitectura imposible de operar automáticamente. Informá resultados, no prometas ratios no medidos.
- Presupuesto: antes de cada llamada a IA estimá su coste máximo y controlá gasto acumulado (incluidos reintentos y voz si corresponde). Máximo USD 0,50 para esta etapa, utilizar caché y material ya existente. Al alcanzar el límite, detener llamadas pagas y continuar con recursos locales. Registrar proveedor/modelo, llamadas, tokens/unidades, precios aplicados, estimación y si el cargo pudo verificarse. No confundas estimación con facturación confirmada. No exponer claves.
- Aislamiento: no modificar `main`, producción, flags activos, tareas programadas, credenciales, colas, historiales, ni disparar publicaciones a Meta/CMS. Trabajar en la rama indicada, directorios de QA aislados, datos en copia y salida experimental. No desplegar, iniciar el supervisor ni ejecutar canary externo. Mantener el motor anterior disponible como comparación/rollback.
- El repo es público: nunca commitear .env, tokens, dumps operativos, fotos privadas o assets sin derechos de redistribución. Sólo manifiestos sanitizados y medios autorizados. Revisar tamaños y política de GitHub antes de subir videos; si exceden límites, usar una alternativa de GitHub accesible como release/artefacto según permisos, conservando MP4 reproducibles y enlaces efectivos. No afirmar que subiste algo si no está accesible.

## 9. Plan de ejecución: hacer, no sólo proponer

### A. Baseline y exploración
- Verificá rama, worktree y estado. Si hay cambios locales ajenos, preservalos; no hagas reset destructivo. Identificá commit base y qué motor se considera el actual por evidencia. No adoptes el prototipo de Codex como baseline productivo sólo porque fue el último en una rama aparte.
- Identificá recursos existentes, motivos del rechazo y mecanismos que merecen conservarse. Consultá tu auditoría. Seleccioná noticias reales, revisá permisos y guardá manifiesto.
- Renderizá el ANTES usando el motor vigente sin modificaciones estéticas, con la noticia elegida y la voz/medios comparables. Si existe un render auténtico equivalente, podés reutilizarlo sólo si demostrablemente cumple la comparación; preferimos regenerarlo.
- Explorá referencias y motores, con pruebas visuales pequeñas para decidir. No entregar solamente esas pruebas.

### B. Motor nuevo
- Definí una dirección visual suficientemente rica y una biblioteca con componentes verdaderamente distintos. Implementá el motor/registro de recursos y composición en la rama experimental. Reutilizá componentes útiles, agregá los faltantes y mantené una API pequeña.
- Desarrollá hooks, gráficos semánticos, layouts, transiciones, tipografía integrada, tratamiento de fotos, efectos y CTA. Implementá selección/combinación automática, control de repetición y parámetros que representen los datos.
- Completá una ruta ejecutable de extremo a extremo en QA para renderizar una noticia real, sin agentes ni retoques por noticia. Permitido guardar el plan generado; no editarlo manualmente.
- Renderizá el DESPUÉS de la misma noticia a calidad final. Revisión audiovisual, no sólo inspección de código.
- Realizá prueba fuera de muestra con el mismo comando.

### C. Revisión visual y evidencia
- Mirá los videos completos, incluido audio, inicio, cuerpo y cierre. Revisá frames críticos y safe areas. Si tu entorno no permite escuchar o visualizar realmente, reconocé esa limitación y no afirmes que la revisión audiovisual fue realizada.
- Compará si se observa una diferencia evidente en calidad gráfica, semántica, densidad, variedad, ritmo y legibilidad. Identificá escenas todavía repetitivas y corregí reglas/componentes generales. No diseñes una excepción a medida de la noticia de demo.
- Verificá que los videos se reproduzcan, resolución y duración, audio y manifiestos. Los tests y ffprobe son necesarios para integridad, no prueba de atractivo.
- Generá contact sheet representativo con momentos equivalentes, lista de componentes utilizados por escena y diferencias de antes/después. No reemplaza los videos.
- Commiteá y pusheá sólo la rama de trabajo. Confirmá commit final y disponibilidad de archivos.

## 10. Entrega audiovisual obligatoria: GitHub y Artifact de Claude

### GitHub
Usá una carpeta de evidencia nueva y clara, por ejemplo `docs/visual-motion-poc/evidence/` (podés adoptar otra ruta documentada). Entregá:

- `antes.mp4` y `despues.mp4`: pareja principal con la misma noticia.
- Renders secundarios fuera de muestra, identificados por tema o ID sanitizado.
- Comparativa de frames/contact sheet.
- README de reproducción con comandos exactos, versión/commit, fuentes permitidas, licencias/atribuciones, manifiestos sanitizados, coste y limitaciones.
- Inventario de componentes y layouts implementados, reutilizados y pendientes; demostración en qué video aparecen.
- Informe corto de validación audiovisual, fidelidad factual, selección automática y reproducibilidad. Estado explícito: pendiente de aprobación humana.
- Código y dependencias realmente usados, no pseudo-implementación desconectada.

Verificá enlaces a GitHub y, cuando el tamaño/infraestructura lo permita, descarga/reproducción. Dejá enlaces a los MP4 en la respuesta final, junto con rama y commit. GitHub es necesario para que el propietario pueda compartir el trabajo con otro asistente y revisarlo más adelante. Si no podés subir un medio por derechos, tamaño o permisos, explica y ofrece una alternativa autorizada real; no fabriques URLs ni sustituyas el MP4 por un screenshot.

### Artifact de Claude (la interfaz de revisión del propietario)

El propietario ya está trabajando con un Artifact tuyo. Reemplazá el contenido anterior de comparación/auditoría visual en ese Artifact por la nueva comparativa; no crear una página de informe interminable que oculte los videos. Guardá el histórico necesario en la rama, no hace falta mantenerlo como contenido principal del Artifact.

Diseño de la nueva interfaz:

- Dos reproductores claramente rotulados **ANTES — motor vigente** y **DESPUÉS — nuevo motor gráfico**, lado a lado cuando haya ancho y apilados en móvil.
- Misma noticia en ambos; mostrar título real, duración y fuente/fecha si procede. Permitir reproducir, pausar, buscar en el tiempo, activar audio y ampliar. No iniciar ambos audios a la vez.
- Si es viable, comparación sincronizada para examinar momentos equivalentes, sin que impida reproducir cada video completo.
- Debajo, muestras fuera de prueba y un contacto visual corto con momentos comparables, no decenas de pantallas estáticas.
- Enlaces directos comprobados al MP4, repo, rama/commit y documentación de reproducción. Identificación clara del motor y versión, sin fingir que está desplegado.
- La prioridad es ver los videos. No hace falta hacer un dashboard complejo ni convertir este Artifact en un editor.

Actualizá el Artifact existente desde tu sesión si tenés capacidad de editarlo. Si la plataforma no permite reproducir MP4 por CORS, tamaño, permisos o acceso al archivo, resolvé con una fuente autorizada compatible o enlaces que funcionen y advertí la limitación. No declares que el Artifact está actualizado si sólo generaste instrucciones o un HTML que no abriste. No borres evidencia histórica del repositorio al sustituir la presentación del Artifact.

## 11. Aceptación visual y técnica: cómo sabemos si sirve

La aceptación humana es una decisión posterior del dueño; no es una evaluación que Claude se pueda otorgar a sí mismo. Usá una autoevaluación orientativa de 1–5 con observaciones concretas y momentos del video, no números arbitrarios:

| Criterio | Pregunta de revisión |
|---|---|
| Hook | ¿La apertura comunica el hecho y atrae sin esperar una intro? |
| Densidad y riqueza | ¿Hay capas, objetos y tratamientos interesantes sin tapar lo principal? |
| Diversidad | ¿Cambian layouts y tipos de recursos de verdad, incluso dentro de una noticia? |
| Movimiento | ¿Los elementos interactúan, la cámara y las transiciones tienen intención? |
| Semántica | ¿Los gráficos explican lo que se dice y representan hechos reales? |
| Texto | ¿Los subtítulos/palabras clave están integrados, sincronizados y son legibles sin audio? |
| Fotografía y acabado | ¿Los medios son pertinentes y el resultado se ve profesional, no como clip art o slides? |
| CTA | ¿El cierre es atractivo, contextual y respetuoso? |
| Identidad y ritmo | ¿Se reconoce el medio sin que todas las escenas parezcan clonadas? |
| Automatización | ¿La salida puede repetirse por código con noticias nuevas sin intervención por pieza? |

Criterios verificables mínimos de entrega:
- Antes y después reales, completos y comparables, resolución de entrega 1080×1920, audio funcional, no escenas falsas ni material de demostración usado para simular calidad.
- Recursos de varias familias semánticas efectivamente visibles, cambios sustanciales de composición y tratamientos fotográficos, no sólo recoloraciones. Reportar cobertura real del catálogo y componentes que no aparecen por falta de pertinencia.
- Fuente/guion/voz/conjunto de medios de comparación controlados y diferencias inevitables documentadas.
- Comando automático verificable, con ejecución de al menos dos noticias reales adicionales sin edición individual, o bloqueo claramente declarado que impida aceptar la automatización.
- Evidencia en GitHub y Artifact actualizado o limitación de plataforma identificada y alternativa verificable.
- Gasto de IA dentro de USD 0,50; no publicación ni despliegue.
- Estado del trabajo y limitaciones explícitos. No usar palabras «release-ready», «aprobado» o «listo para producción» para la fase actual.

El éxito principal no es alcanzar un número de tests, sino que el propietario vea una mejora convincente y compruebe que no depende de una edición a mano. No afirmes que mejoró retención, CTR, alcance o compartidos sin experimento de audiencia posterior. El objetivo es mejorar esas variables, pero no hay autorización de publicación para medirlas aún.

## 12. Qué se pospone y siguiente decisión

No reescribir ahora la totalidad de Python, los scrapers, las colas, las políticas de publicación, el CMS, los captions de redes, prompts generales, contratos de Gemini, costos de producción, dashboard ni arquitectura operativa. No desplegar un servicio nuevo. No eliminar los caminos de rollback.

Sí resolver durante esta fase lo indispensable para demostrar que el motor visual recibe información real de forma automatizable y genera el video. La integración definitiva, refinamiento de contratos, optimización, hardening, observabilidad, pruebas de volumen y despliegue son una fase posterior, autorizada sólo si el propietario aprueba la estética y la prueba de viabilidad.

Cuando termines, proponé las actualizaciones correspondientes para `docs/CURRENT_STATE.md`, `docs/BACKLOG.md` y `docs/DECISIONS.md` en la rama experimental, sin registrar una decisión de adopción que aún no se tomó. Distinguir hechos, inferencias y desconocidos; preservar documentación histórica.

## 13. Respuesta final a la persona que encargó esto

Dá primero lo que permite evaluar:
1. Artifact actualizado (o limitación y alternativa real).
2. Links verificables a ANTES y DESPUÉS, renders fuera de muestra, rama y commit.
3. Qué cambió visualmente, con ejemplos concretos del video.
4. Qué motor y recursos implementaste realmente, cuántos por familia, qué quedó pendiente.
5. Cómo reproducir el render sin Claude, comandos y evidencia de otras noticias.
6. Coste acumulado de IA, restricciones de derechos/acceso y bloqueos.
7. Estado: **pendiente de aprobación audiovisual; sin merge ni deploy**.

No priorices la cantidad de pruebas sobre los videos ni conviertas la entrega en un informe de arquitectura. No esperes una segunda instrucción para comenzar la implementación de esta fase; sí esperá una aprobación expresa antes de iniciar la fase productiva.

**Resumen del mandato:** que la noticia determine la edición; que los recursos gráficos se combinen con diversidad real; que la animación explique la información y frene el scroll; que el resultado se pueda generar automáticamente y comprobar con noticias reales; que el usuario pueda verlo antes de decidir si se integra en producción.
