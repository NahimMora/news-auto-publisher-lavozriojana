# La Voz Riojana — Mandato de rediseño audiovisual automatizable (Visual Motion Lab)

**Destinatario:** Claude, trabajando sobre el repositorio real de La Voz Riojana.  
**Fecha:** 2026-12-16.  
**Estado:** autorización para desarrollar un laboratorio audiovisual, no para publicar ni desplegar.  
**Rama de trabajo:** `claude/visual-motion-lab`.  
**Presupuesto máximo total de consumo de APIs de IA para esta etapa: USD 0,50.**

## 0. Leé esto antes de escribir código

El responsable del producto quiere una mejora visual radical en los videos de La Voz Riojana. No quiere otra refactorización de arquitectura, otra lista de tests verdes ni una colección de cajas de texto ligeramente animadas. La anterior intervención de Codex consumió horas de trabajo y produjo una experiencia que el responsable considera visualmente peor que la anterior. No repitas ese resultado ni intentes defenderlo por el esfuerzo invertido.

Actuá primero como director creativo de un medio digital, diseñador de motion graphics, montajista y desarrollador gráfico; después como ingeniero de automatización. La calidad de un video se juzga mirando el video reproducido, no contando funciones o tests. La prioridad es que una persona que está desplazándose por Instagram o Facebook se detenga, entienda la noticia, siga mirando y tenga un motivo para compartirla, guardarla o comentarla.

El encargo **sí requiere implementar código y renderizar videos reales ahora**. No es un encargo de diseño conceptual, un plan para más adelante, un storyboard sin movimiento ni una auditoría puramente teórica. Pero tampoco autoriza la integración definitiva con todo el sistema productivo. El alcance es una implementación aislada y reproducible que permita juzgar el futuro producto audiovisual.

**Orden de prioridades:** (1) impacto audiovisual, riqueza gráfica y edición; (2) automatización real demostrada, sin intervención creativa manual por noticia; (3) fidelidad de la información, legibilidad y procedencia de los medios, requisitos no negociables; (4) capacidad de mantenimiento y reutilización; (5) optimización e integración final, que quedan para después de la aprobación.

No respondas a estas instrucciones con otra propuesta de prompt: ejecutalas. Si una limitación real impide algo, mostrala con evidencia, resolvé lo que sea viable y declaralo pendiente. No inventes capacidades ni reemplaces una pieza audiovisual por una captura.

## 1. Contexto y diagnóstico comprobable

Antes de modificar archivos, inspeccioná `docs/PRODUCT.md`, `docs/CURRENT_STATE.md`, `docs/ARCHITECTURE.md`, `docs/METRICS.md`, `docs/BACKLOG.md`, `docs/DECISIONS.md`, `docs/KNOWN_ISSUES.md`, `docs/NIGHTLY_NEWSCAST.md`, instrucciones locales y skills de QA que existan. Revisá el estado actual de main, la configuración activa documentada, el historial y los prompts anteriores disponibles en GitHub. Si tenés acceso a tu propia auditoría anterior y al artefacto de Claude, incorporá sus hallazgos; no presupongas que el autor de este mandato tuvo acceso al informe completo.

El producto automatiza scraping, reescritura, generación visual y publicación local. Es Windows-first, con Python, Remotion/React/TypeScript y FFmpeg, persistencia local y un pipeline de noticias. La documentación describe un noticiero V5 y una biblioteca local de noticias propias; verificá rutas y flags contra el código actual. La rama de Codex no debe convertirse en la base por inercia: se parte de main y se recupera únicamente aquello que tenga valor demostrado. Conservá su trabajo como referencia histórica; no lo borres ni reviertas a ciegas.

Evidencia concreta de la entrega de Codex (commit `275c2818089591f2c374fb2ff47c268878cdd6fe`):
- `remotion/src/v2/Narrative.tsx`: cinco tipos semánticos (agenda, territorio, cultura, paso, estado) pero un único FactPanel, un div de 810 px de ancho y posición fija; entrada vertical de 36 px. El archivo multimedia se muestra exclusivamente cuando el índice de escena es cero. Después predomina el mismo bloque de texto, con cambios menores de color, tipografía y numeración.
- `docs/refactor/evidence/high-final/release-ready/art.py`: dibujos SVG de prueba creados con círculos, rectángulos y paths simples (libro, paisaje, notas musicales). Son ilustraciones de simulación, no un repertorio editorial representativo de la calidad buscada.
- `docs/refactor/evidence/high-final/release-ready/motion.py`: un SVG por noticia, voz sintética local, repetición de archivo en tomas, música nula y efectos vacíos en la edición de demostración; render a escala 0,5. No confundas ese montaje de prueba con una ejecución representativa del pipeline.
- `results.json` de ese directorio registra 296 llamadas, 1565 tests Python, aprobación humana falsa, despliegue falso y facturación no verificada. El gasto allí consignado es de aquella ejecución; no es evidencia de la calidad ni de la disponibilidad de presupuesto actual.
- En main, `remotion/src/v2/EditorialReelV2.tsx` contempla layouts stacked, vertical y poster en función del material. `remotion/src/v2/newscast5/NightlyNewscastV5.tsx` tiene capas, tomas, subtítulos, música y efectos configurables. No destruyas funciones existentes por asumir que todo lo anterior es inútil. El problema es la experiencia visual y la composición, no necesariamente el renderer.

Lo que el responsable expresó explícitamente: no le gustan las ilustraciones geométricas rudimentarias, los carteles que aparecen siempre en el mismo lugar, la monotonía, el layout lineal, las imágenes escasas o repetidas, la voz de prueba desagradable, los subtítulos relegados abajo y los videos que se sienten como presentaciones de 2017. Quiere mucho movimiento, densidad de componentes, variedad de composición, recursos 2D/3D y edición que cuente gráficamente lo que está diciendo el locutor. Había planteado ampliar una biblioteca de unos veinte y tantos componentes a cuarenta y tantos; el inventario exacto anterior no está confirmado. Inspeccionalo antes de afirmar una cantidad.

## 2. Dirección creativa: la noticia debe dirigir las imágenes

El video debe dejar de ser una placa con texto animado y convertirse en una edición audiovisual. Imaginá el trabajo de un editor de video especializado en periodismo móvil y motion graphics: montaje con diferentes encuadres, jerarquías cambiantes, transiciones que conectan ideas, texturas, fotografías documentales, gráficos informativos, elementos expresivos y una locución natural.

### 2.1. Hook de detención del scroll

El primer cuadro debe tener un foco visual reconocible. En el primer segundo debe quedar claro por qué vale la pena mirar. Experimentá con:
- Apertura en frío sobre una imagen fuerte y pertinente; tipografía de impacto sincronizada con la primera frase.
- Revelaciones por máscara, composición fotográfica, contraste, profundidad, cambio de escala, acercamiento editorial y entrada gráfica con personalidad.
- Si la noticia es realmente urgente: baliza estilizada, destello controlado, aviso de último momento, sonido breve apropiado y un titular directo. No clasifiques como urgente solamente porque pertenezca a Policiales. Evitá estrobos rápidos, sonidos estridentes o alarmas que parezcan reales cuando no corresponde.
- En clima: el fenómeno puede invadir la composición desde el inicio; lluvia, nubes, rayos ilustrativos, un mapa o temperatura. En economía, el dato relevante puede ser el protagonista desde el primer cuadro. En deportes, el marcador y el movimiento pueden entrar juntos.

No gastes los primeros segundos en una intro institucional que demore el hecho. La identidad del medio debe integrarse sin competir con el gancho. No confundas el hook audiovisual con el caption de publicación.

### 2.2. Retención a lo largo del relato

La edición debe tener microeventos y cambios de composición visibles mientras se desarrolla la narración. Una animación de entrada no es toda la edición. Usá movimiento dentro de las escenas y cambios de estructura entre escenas, en distintos ejes y escalas: entradas escalonadas, seguimiento de cámara, recortes, interacción de capas, transformaciones, salidas y match cuts. Alterná planos generales, detalles, mosaicos, imagen a pantalla completa, composiciones asimétricas, mapas, datos a gran tamaño y gráficos integrados.

Como guía experimental, buscá una variación perceptible cada 1–3 segundos en piezas rápidas, sin convertirla en una obligación mecánica: los planos que necesitan leerse pueden durar más y el tono de las noticias sensibles exige moderación. No metas animaciones vacías para cumplir una frecuencia. Cada cambio debe tener una razón informativa o editorial.

La densidad visual significa varias capas con funciones distintas: fondo o material documental, elementos gráficos, texto integrado y animación de énfasis, por ejemplo. No significa llenar todo de elementos que se mueven simultáneamente. Buscá movimiento abundante y rico, pero mantené jerarquía, legibilidad, zonas seguras y accesibilidad.

### 2.3. Subtítulos dentro de la composición

El responsable pide tipografía cinética integrada, no solamente una línea inferior de karaoke.
- Sincronizá palabras y frases con la voz real, aprovechando el mecanismo de alineación existente si funciona. Explorá texto con seguimiento, máscara, escala, movimiento, recortes, profundidad, composición alrededor del objeto o sobre el espacio negativo de una foto.
- Palabras clave pueden convertirse en parte del gráfico: si se dice «tormenta», la palabra puede aparecer entre nubes ilustrativas y gotas; si se dice «42 grados», el número crece y un termómetro o un medidor térmico lo acompaña.
- Alterná tratamientos según función y escena. No todos los subtítulos deben ser grandes ni aparecer siempre en el mismo punto.
- Conservá cobertura legible de la narración para quien mira sin audio. Diferenciá subtítulo de resumen gráfico: no omitas datos ni cambies el significado por estética. Podés ofrecer una pista SRT/VTT adicional si resulta sencillo, pero no sustituye el tratamiento integrado.
- No uses cajas de color como única forma de énfasis. Tampoco hagas texto ilegible por exceso de efectos. Probá a tamaño de celular y respetá los recortes de Instagram.

### 2.4. Ejemplos de escenas que expresan conceptos

Ejemplos de dirección, no noticias ficticias a renderizar:
- Tormenta: lluvia en planos de distinta profundidad, nubes con máscara, rayos ilustrativos y mapa si aporta localización. La tipografía interactúa con el viento o la lluvia.
- Ola de calor: termómetro con ascenso, número exacto, efecto de reverberación térmica, sol e iconos de protección solar. Una exageración gráfica (un termómetro que se desborda o se quiebra) solo si es obviamente simbólica, no altera el dato y el tono lo permite.
- Incendio: foto/video documental pertinente, luz ambiental tipo baliza o calor, partículas o llamas estilizadas inequívocamente gráficas. No inventes un incendio, daños, víctimas ni lugar a partir de la animación; no superpongas fuego realista en una foto del hecho de modo que parezca evidencia.
- Servicio: horarios en un reloj animado, fecha en calendario, lugar en mapa y pasos como una secuencia visual (no cuatro veces el mismo cartel con el texto cambiado).
- Economía: comparación de cifras, movimiento de barras o líneas con escala correcta, moneda y precio; si no existe un histórico real, no dibujes una curva inventada.
- Deportes: marcador que se actualiza, tipografía de equipos, reloj cuando sea pertinente, campo táctico esquemático solo si hay datos para representarlo.
- Noticia sin buen recurso visual: tipografía, mapa, documento, iconografía o infografía original claramente editorial, no imágenes geométricas improvisadas ni fotos generadas que parezcan documentación del acontecimiento.

### 2.5. Cierre con CTA

Diseñá cierres ágiles, atractivos y vinculados con la noticia: «Compartilo con alguien a quien le sirva», «Guardá estos horarios», «¿Cómo te afecta? Contanos», «Seguí La Voz Riojana para más información local». También podés integrar CTAs discretos en la composición cuando no interrumpan la noticia. Preferí un CTA principal por pieza. Diseñá variedad visual: gesto de compartir, conversación, marcador de guardado, mosaico de imágenes, tipografía cinética, firma de marca. No mostrar el mismo cartel de suscripción en bucle ni solicitar interacción inapropiada en una noticia trágica. No inventar botones funcionales ni promociones falsas.

## 3. Motor gráfico: libertad tecnológica con una prueba verificable

El responsable está especialmente interesado en **PixiJS para 2D y gráficos con profundidad/3D**. No hay una decisión definitiva sobre librerías. Investigá las versiones compatibles y documentación oficial antes de elegir. No asumas que PixiJS ofrece por sí solo un motor 3D general; evaluá Three.js u otra opción mantenida para 3D real y PixiJS para 2D/2.5D.

Candidatos:
- PixiJS: sprites, texturas, contenedores, filtros, máscaras, partículas, distorsión, mesh, shaders y composición acelerada cuando el entorno lo permita.
- Three.js: escenas, objetos 3D, materiales, iluminación y cámara; útiles para profundidad, medidores, monedas, objetos explicativos y transiciones con perspectiva.
- Motion Canvas: animación vectorial y secuenciación programática. Consideralo si mejora gráficos, trazados y motion de manera comprobable.
- Rive o Lottie: recursos animados reutilizables con licencia compatible, si su runtime permite control de frame reproducible; Paper.js para geometría vectorial; p5.js para efectos procedurales. No incorpores por moda.
- Remotion puede seguir como compositor/renderizador de salida. También podés elegir otro renderer si obtenés ventajas concretas. FFmpeg puede intervenir para composición, audio, codificación y validación. No hace falta reemplazar Python, ni rehacer el pipeline, ni tirar Remotion para demostrar innovación.

Links de referencia iniciales (confirmá versiones y licencias): https://pixijs.com/ ; https://threejs.org/ ; https://motioncanvas.io/ ; https://rive.app/ ; https://paperjs.org/ ; https://p5js.org/ ; https://www.remotion.dev/ .

**Entrega técnica mínima:** al menos un motor gráfico no basado únicamente en div/CSS debe estar funcionando en los videos nuevos, no solo instalado. Demostrá gráficos dibujados y animados, no únicamente un canvas que reproduce rectángulos. Si incorporás 3D, que tenga uso visible y significativo, no un logo girando por obligación. Probá integración de PixiJS y/o Three.js con render frame-driven; no exijas GPU en producción sin medirlo. En Remotion desactivá tickers autónomos y ligá el estado gráfico al frame explícito; asegurá la carga de texturas y fuentes antes de capturar; manejá liberación de recursos, semilla de aleatoriedad y fallback WebGL/CPU si resulta necesario. Documentá cómo reproducir en Windows. Si un candidato falla, justificá el reemplazo con una prueba pequeña.

No confundas «no usar solo CSS» con prohibir CSS para tipografía, accesibilidad o layout. La libertad está en construir un lenguaje visual expresivo. No queremos volver a ver el mismo rectángulo desplazado 36 px, aunque ahora esté dibujado por una GPU.

## 4. Biblioteca de componentes audiovisuales semánticos

Meta acordada de dirección: ampliar hacia **40–50 recursos gráficos genuinamente diferentes y combinables**. Inventariá primero lo existente; si uno ya sirve, mejoralo o reutilizalo. El catálogo siguiente tiene 50 candidatos priorizables. No son 50 layouts rectangulares ni 50 archivos obligatorios con nombres diferentes. Son comportamientos visuales distintos, con entradas de datos definidas. No cuentes un cambio de color, tamaño o texto como componente nuevo.

| Nº | Familia | Componente o efecto | Comportamiento visual esperado |
|---:|---|---|---|
| 1 | Hook | Titular de impacto | Revelación cinética por palabras, máscara y escala |
| 2 | Hook | Último momento | Sello y barrido de marca con énfasis controlado |
| 3 | Hook | Baliza gráfica | Luz roja/azul reflejada, pulso suave y opcional sonido |
| 4 | Hook | Flash de dato | Número o frase protagonista con transformación de composición |
| 5 | Tipografía | Kinetic word | Palabra sincronizada, movimiento y énfasis expresivo |
| 6 | Tipografía | Texto en máscara | Letras recortadas con fotografía o textura en su interior |
| 7 | Tipografía | Texto en profundidad | Capas, perspectiva y cámara simulada |
| 8 | Tipografía | Texto anclado | Etiqueta que sigue un punto o un gráfico con línea guía |
| 9 | Tipografía | Cita editorial | Comillas, atribución y lectura progresiva |
| 10 | Cartelería | Cinta diagonal | Rótulo inclinado con entrada por recorte y salida propia |
| 11 | Cartelería | Sello editorial | Marca, estampado o revelación vectorial con textura |
| 12 | Cartelería | Panel transparente | Texto flotante y separación por contraste, no caja opaca fija |
| 13 | Cartelería | Bocadillo/llamada | Contorno orgánico y anclaje semántico a un elemento |
| 14 | Medios | Foto hero | Pantalla completa, encuadre dinámico y punto focal |
| 15 | Medios | Collage animado | Varias fotos reales con entradas independientes |
| 16 | Medios | Split-screen | Dos materiales contrastados y separador móvil |
| 17 | Medios | Paralaje 2.5D | Capas con desplazamientos diferenciados, sin inventar evidencia |
| 18 | Medios | Detalle/zoom | Recorte dirigido a un detalle verificable |
| 19 | Medios | Contact sheet | Mosaico que cambia el foco entre medios |
| 20 | Medios | Recorte sujeto | Máscara o silueta automática sobre fondo original/neutral |
| 21 | Clima | Lluvia | Partículas de gotas con planos y velocidad |
| 22 | Clima | Nubes/tormenta | Nubes estilizadas y relámpagos no estroboscópicos |
| 23 | Clima | Viento | Corrientes, flechas, trazos e interacción con texto |
| 24 | Clima | Granizo | Partículas ilustrativas con rebote controlado |
| 25 | Clima | Calor | Shader de reverberación y gradiente térmico |
| 26 | Clima | Termómetro | Mercurio/indicador animado con cifra y unidad exactas |
| 27 | Clima | Sol/UV | Rayos gráficos y medidor de exposición si hay dato |
| 28 | Clima | Protección solar | Iconografía animada, agua, sombra o protector según información |
| 29 | Policiales | Fuego/humo estilizado | Partículas abstractas y luz; claramente ilustrativo |
| 30 | Policiales | Perímetro | Cinta de precaución ilustrativa con movimiento |
| 31 | Geografía | Mapa local | Contorno y localización verificable; pin animado |
| 32 | Geografía | Ruta/recorrido | Línea que se dibuja con puntos y trayecto real |
| 33 | Datos | Contador | Transición numérica legible y valor final exacto |
| 34 | Datos | Comparador | Dos magnitudes con barras proporcionales |
| 35 | Datos | Porcentaje | Anillo, barra o representación proporcional animada |
| 36 | Datos | Serie temporal | Línea dibujada progresivamente, datos y escalas reales |
| 37 | Datos | Moneda/objeto 3D | Objeto iluminado que acompaña el dato económico |
| 38 | Datos | Variación | Indicador de alza/baja y contraste entre valores |
| 39 | Servicios | Reloj/horario | Manecillas o dígitos sincronizados con horario verdadero |
| 40 | Servicios | Calendario | Fecha o rango con hoja animada |
| 41 | Servicios | Pasos/proceso | Secuencia de nodos y conexiones animadas, no cartel único |
| 42 | Servicios | Electricidad/estado | Icono y red esquemática, estado de servicio verificable |
| 43 | Política | Documento | Despliegue de documento real o visualización esquemática atribuida |
| 44 | Política | Votación/presupuesto | Representación proporcional con totales verificados |
| 45 | Deportes | Marcador | Entrada y actualización de resultados reales |
| 46 | Deportes | Cronómetro | Tiempo animado cuando se conoce y corresponde |
| 47 | Deportes | Campo/esquema | Diagrama deportivo respaldado por información disponible |
| 48 | CTA | Compartir | Iconografía y trayectoria visual de compartir |
| 49 | CTA | Guardar/comentar | Marcador o burbujas animadas según utilidad |
| 50 | CTA | Firma dinámica | Cierre editorial con mosaico, logo y mensaje contextual |

Agregá una capa de recursos transversales que no infle artificialmente el conteo: transiciones por máscara, morph, match cut, barrido diagonal, zoom entre composiciones, movimientos de cámara, grano, iluminación, partículas, deformaciones, material desenfocado, profundidad y sound design. Son herramientas para combinar componentes, no sustitutos de ellos.

El laboratorio debe contener un catálogo ejecutable con estado de cada recurso: existente, implementado, efectivamente usado, pendiente o descartado. Apuntá a 40–50 componentes funcionales, no a cumplir una cifra con variantes cosméticas. Para esta primera entrega, priorizá los que se necesiten para los videos reales y una muestra diversa del catálogo; no declaremos completados 50 si únicamente hay 12. Como objetivo propuesto para comprobar amplitud, que el conjunto de videos nuevos use al menos 12 recursos visualmente distintos, varias familias y diferentes layouts; si el contexto real impide un objetivo, explicá qué se mostró y qué falta. La expansión restante no bloquea necesariamente la aprobación del potencial visual, pero nunca la ocultes. Si podés implementar el catálogo completo sin sacrificar la calidad de los videos, hacelo.

Incluí una galería de previews en movimiento por componente, con datos reales de las noticias seleccionadas cuando sea pertinente. Los componentes sin un caso real disponible pueden quedar sin demostración en esta etapa; no inventes noticias para cubrirlos. La galería no sustituye los videos completos.

## 5. Composición y selección automática: condición indispensable

Esta es una restricción central del responsable: Claude **no puede hacer un montaje artesanal que solo funcione para las noticias que eligió**. No vale ajustar coordenadas manualmente hasta que una foto particular quede linda, elegir a mano cada plano, retocar imágenes externamente, corregir un subtítulo a mano, crear un archivo TSX especial para un artículo, editar el MP4 después del render o preparar un JSON específico que un sistema normal jamás podría producir.

La prueba debe demostrar que el resultado visual puede salir automáticamente, con código y eventualmente la IA existente, sin un agente humano o Claude haciendo decisiones manuales por cada noticia.

### 5.1. Contratos mínimos del laboratorio

Definí un input normalizado a partir de los datos reales disponibles: ID y fuente, título, cuerpo o resumen, sección, localidad, hechos extraídos, medios y metadatos, locución y alineación cuando corresponda. No sobreingenierices contratos productivos ni cambies los existentes; un adaptador de laboratorio es suficiente.

Un plan audiovisual debe expresar, como mínimo: tramos de narración, hechos referenciados, eventos semánticos, recursos visuales, capas, orden, layout, timing, variantes de movimiento, medios elegidos y CTA. Puede ser un JSON versionado generado por código (reglas o IA acotada), no una lista escrita a mano para la demo. Las coordenadas deben derivarse del layout y de los tamaños/aspectos, no del ID de la noticia.

Separá:
- Extracción/validación de hechos: existente o mínima; nunca crear datos sin fuente.
- Planificación visual: seleccionar recursos por significado, disponibilidad, sección, tono, sensibilidad y etapa narrativa.
- Resolución de medios: orientación, resolución, duplicados, foco y encuadre calculados automáticamente.
- Composición: capas, prioridades, restricciones de espacio y variantes.
- Timeline: animación determinista por frame, sincronía con voz y audio.
- Render y evidencias: comando aislado, exportación, reporte y trazabilidad.

No hace falta imponer una arquitectura universal. El objetivo es demostrar que la lógica visual es ejecutable y que una noticia nueva no requiere reprogramar una composición.

### 5.2. Variabilidad útil sin perder identidad

Un mismo recurso puede tener variantes de layout, entrada, salida, posición o escala; esto es válido como variedad, no como conteo de componentes. Combiná diferentes familias a lo largo de una historia. No uses el mismo panel como fallback para cada dato. Evitá repetir la misma animación o composición inmediatamente, salvo cuando aporta continuidad.

La selección debe considerar qué dato se está explicando: tiempo, ubicación, cifra, comparación, fenómeno meteorológico, acción, protagonista, resultado, proceso, documento, cita, etc. Una noticia de clima no debe parecer una de política con distinto texto. Los componentes deben poder interactuar entre sí: viento y palabras, calor y fondo, mapa y fotografía, contador y barras, mosaico y titular. Usá reglas de compatibilidad y prioridad para evitar superposiciones ilegibles.

Derivá layouts con bounding boxes, zonas seguras y fitting de texto. Aplicá encuadre según aspecto, foco y relevancia de cada recurso; si no disponés de detección confiable, usá heurísticas conservadoras, sin cortar caras o evidencia importante deliberadamente. No inventes un recorte de sujeto ni afirmes que existe segmentación si es manual. Si no hay varias fotos disponibles, alterná vistas legítimas de la foto, texto, datos y gráficos, sin afirmar que son distintas imágenes del hecho.

### 5.3. Prueba contra el montaje artesanal

Autorizado: elegir IDs de noticias, ajustar una regla general o un componente reutilizable, desarrollar templates, cambiar parámetros globales y seleccionar versiones del motor. Prohibido: excepciones por ID/titular/URL en código, coordenadas particulares escritas para una foto, timeline manual por noticia, copiar un guion inventado o reemplazar assets mediante edición humana caso por caso.

Demostrá reproducibilidad con un comando que reciba un ID real o un input normalizado existente y genere automáticamente el video. Guardá el plan generado, hash de input y medios, configuración, seed, versiones, comando y salida. Una segunda ejecución con los mismos inputs debe producir composición, timeline y decisiones iguales, salvo diferencias de codificación documentadas. No exijas MP4 binariamente idéntico si el entorno no lo garantiza.

Después de congelar reglas y componentes, elegí al menos una noticia real adicional no utilizada durante el desarrollo (idealmente dos), ejecutá el mismo comando sin editar layout, plan ni código, y mostrala. Registrá los IDs y el commit de congelación antes del render. Si aparece un bug, corregí una regla general, registralo y repetí con otra noticia no vista. No maquilles el resultado. Una demo estética impecable pero artesanal es un fracaso del objetivo.

## 6. Datos reales, voz real y presupuesto

**Nada de noticias ficticias, ejemplos inventados, fixtures con información simulada ni SVG de prueba en los videos de aceptación.** Usá noticias ya scrapeadas por La Voz Riojana, preferentemente de su biblioteca local, colas o historial de notas propias, con datos originales, fuente identificada, fotos y videos pertinentes. Inspeccioná rutas documentadas como `data/newscast_library.json` y la biblioteca multimedia existente; pueden estar fuera de Git y requerir el entorno local autorizado. No inventes rutas ni datos si no los encontrás. Si el acceso a noticias o medios reales no está disponible, declaralo bloqueo; no suplantes una entrega real por una ficticia.

Seleccioná casos con información suficiente y variedad (por ejemplo, clima, policial/urgente real si existe, servicio o economía). No fuerces las categorías ni uses la misma foto para fingir distintos hechos. Los casos de alta sensibilidad deben recibir un tratamiento serio: nada de dramatización engañosa, imágenes inventadas, exposición innecesaria de personas, datos sensibles o alarmismo. Las ilustraciones y gráficos creados por el motor son bienvenidos siempre que no pretendan documentar un hecho real. Revisá derechos, atribuciones y permisos de publicación de fotos, videos, música, locución y fuentes. Que algo haya sido scrapeado no significa que pueda redistribuirse en un repositorio público.

Reutilizá la voz natural ya configurada/aprobada del pipeline si está disponible; la documentación menciona Orus y alineación local, pero verificá qué está vigente. No recurras a una voz robótica local provisional para declarar que la calidad final está resuelta. Generá o reutilizá locución argentina natural y sincronía real, con pronunciación de nombres y localidades. Evitá repetir síntesis innecesariamente. Preservá audio fuente relevante y autorizable; añadí música o efectos cuando aporten, con mezcla y ducking adecuados. No uses sirena para cualquier noticia.

Tenés un máximo total de USD 0,50 de llamadas a IA de esta etapa (no por noticia ni por intento). Incluye análisis, planificación, extracción adicional y TTS facturable si aplica. Reutilizá respuestas y audio, cacheá por input/modelo, registrá uso real, proveedor, modelo, tokens/unidades, tarifa aplicada y costo estimado. Si no podés verificar facturación, decilo. Implementá un límite previo conservador y detené nuevas llamadas cuando no quede presupuesto seguro; nada de reintentos ilimitados. No confundas este límite de API con costo de suscripción ni garantices un gasto real no verificable. No toques credenciales, cuotas productivas ni hagas llamadas a endpoints de publicación. Si necesitás más dinero, no lo gastes sin autorización.

## 7. Experimento visual antes/después

### 7.1. Baseline justo

Renderizá el video ANTES con el motor actual válido de main, usando una noticia real. Identificá commit, composición y flags. Si hay un MP4 original auténtico de esa misma noticia y se puede utilizar, conservá su referencia; si no, regenerá fielmente con el renderer existente. No empeores la línea base para favorecer el nuevo resultado y no uses la demo fallida de Codex como único baseline si nunca fue desplegada. Podés agregar la demo de Codex como referencia secundaria claramente etiquetada, si se dispone de ella.

Renderizá el video DESPUÉS con el nuevo motor gráfico, para exactamente la misma noticia. Usá la misma información, mismo guion y pista de voz cuando ambos formatos lo permitan, y el mismo conjunto de material documental elegible. La nueva edición puede seleccionar más imágenes de ese conjunto, cambiar el orden, encuadres y gráficos, porque eso es parte de la mejora. Si la composición anterior no admite narración o un asset, no la disfraces: documentá esa diferencia y, si es técnicamente viable, generá además una comparación controlada con audio equivalente sin cambiar el diseño anterior.

### 7.2. Casos de aceptación

Entrega mínima solicitada por el responsable: un par completo antes/después de la misma noticia real. Para comprobar diversidad y automatización, proponemos ampliar a tres pares (noticias distintas y, si hay disponibilidad, distintas familias semánticas) más al menos una noticia adicional renderizada automáticamente tras congelar el motor. No conviertas el número en un obstáculo para entregar el primer par de calidad; si no llegás, entregá lo realmente producido, indicá por qué y no reclames validación completa.

Si el alcance lo permite, agregá una comparación del resumen/noticiero multihistoria usando la misma edición real de antes y después. No es suficiente que solo un tipo de video funcione si la intención final es aplicarlo al conjunto. Priorizá el reel individual de alto impacto y después el noticiero, con la misma infraestructura visual reutilizable. No sustituyas videos por placas o portadas. El rediseño de imágenes estáticas queda fuera de alcance salvo recursos necesarios para mostrar el video.

Formato final: vertical 1080×1920, 30 fps (o justificá otra cadencia compatible), MP4 H.264/AAC, audio reproducible, imagen nítida, duración apropiada a la noticia y al guion, sin marcas de simulación. Los previews de resolución reducida sirven durante el trabajo, nunca como evidencia final única. Conservá resolución, audio, encuadre y ritmo representativos del producto. Verificá inicio, mitad, final, sincronización y ausencia de frames negros o cortes de audio.

### 7.3. Artefacto de Claude: reemplazo completo del contenido anterior

Usá el artefacto de Claude que el responsable ya viene usando. **Reemplazá el contenido anterior por la nueva comparativa**, no agregues otro informe largo encima de la versión fallida. Conservá, si es posible, el mismo artefacto y enlace. No borres historial del repositorio ni evidencia previa; se trata de reemplazar el contenido visible del artefacto, no destruir registros.

La pantalla debe ser simple y centrada en reproducción:
- Encabezado con caso, noticia real, fecha y fuente.
- Dos reproductores visibles, ANTES (actual) y DESPUÉS (nuevo), con audio y controles reales. En móvil pueden apilarse. Idealmente botón para reproducir ambos sincronizados, con audio seleccionable.
- Selector de casos si hay varios pares; acceso directo a ambos MP4 y al commit.
- Breve nota de diferencias gráficas, motores y estado de automatización; catálogo de previews como sección secundaria si está disponible.
- Sin mockups de video, carátulas que fingen reproducirse ni capturas presentadas como video. Verificá que los reproductores funcionen en el artefacto, no solo en el entorno local. Si la plataforma restringe enlaces o reproducción, informalo y ofrecé enlaces directos verificados a los archivos reales; no afirmes que el artefacto se actualizó si no tenés esa capacidad.

### 7.4. GitHub

Subí los videos completos antes/después y los adicionales a la rama de trabajo, junto con código y evidencia. Usá rutas claras, por ejemplo `docs/refactor/evidence/claude-motion-lab/<case-id>/before.mp4` y `after.mp4`, o Git LFS/asset adjunto autorizado si los tamaños lo requieren; entregá enlaces que realmente permitan descargar/reproducir. Verificá que no sean solo punteros de LFS sin objeto, y documentá hashes y tamaño. El repo es público: no subas datos de producción privados, tokens, .env, colas completas, registros sensibles ni material de terceros sin permiso de redistribución. Si algún medio real no puede redistribuirse, elegí una noticia real con material autorizado; si sigue siendo imposible, explicá el bloqueo y usá un mecanismo de entrega privado autorizado, no publiques material indebido.

Incluí un README breve para reproducir desde un checkout limpio: prerequisitos, instalación, comando por ID/manifest, rutas de entrada, costos, render, ubicación de salidas y cómo abrir la comparación. Dejá commits pequeños y entendibles. No uses force push, no fusiones con main, no actives GitHub Actions de despliegue ni modifiques tareas programadas.

## 8. Criterios de evaluación y autorización

El único responsable de aprobar la calidad estética es el dueño del producto viendo los MP4. No marques aprobación humana, release-ready, listo para producción ni éxito estético si no lo autorizó expresamente.

Evaluación visual propuesta (no métricas de rendimiento reales ni promesa de retención):
- Gancho: claridad e impacto en 0–2 s.
- Ritmo: cambios de encuadre/composición, continuidad, ausencia de pausas muertas innecesarias.
- Riqueza gráfica: componentes con significado, 2D/3D cuando corresponda, animación dentro de escena, profundidad, variedad real y calidad del arte.
- Tipografía: subtítulos integrados, sincronía y contraste, sin pérdida de información.
- Pertinencia de material real y representación responsable de la noticia.
- Voz, sonido y CTA: naturalidad, mezcla y cierre contextual.
- Identidad: reconocible como La Voz Riojana sin encerrar todo en la misma plantilla.
- Automatización: misma lógica sobre datos nuevos, sin intervención por noticia.

No declares una mejora de retención o viralidad sin datos reales de audiencia, que en esta etapa no existen. Separá una valoración visual cualitativa de indicadores verificables (componentes distintos usados, número de layouts, cambios de plano, duración, costo y reproducibilidad). Los tests unitarios, compilación y ffprobe son condiciones técnicas de funcionamiento, no aprobación de diseño. Hacé los controles mínimos de legibilidad, hechos y reproducibilidad necesarios sin dedicar horas a suites irrelevantes para el laboratorio.

### Motivos explícitos de rechazo

- El mismo panel se repite con otra frase o color; los nuevos componentes son alias cosméticos.
- Los videos muestran dibujos rudimentarios de prueba, una foto única ocultada tras el gancho, material documental inventado o voz provisional.
- El movimiento consiste casi exclusivamente en entradas/salidas y zooms mínimos de cajas.
- El motor avanzado figura en dependencias, pero no contribuye de forma visible.
- La escena es un collage caótico, el texto no se lee o la dramatización distorsiona la información.
- Los subtítulos se mantienen invariablemente en la misma franja y no dialogan con las escenas.
- La comparación no usa una noticia real común o no puede reproducirse con audio.
- El render depende de ajustes por ID, guion manual para la demo o revisión artística de Claude por cada noticia.
- Se excede el presupuesto, se usan credenciales sin autorización, se publica en redes o se despliega.
- Se entrega un informe, tests, storyboards o imágenes en vez de videos completos.

## 9. Secuencia de ejecución, sin desvíos

1. Inspeccioná main, código, docs, auditoría disponible, biblioteca real y rutas de aislamiento; inventariá los componentes y guardá la línea base sin modificarla. Confirmá el presupuesto y que ninguna acción dispare publicación.
2. Elegí las noticias reales y material autorizado. Renderizá ANTES con el mecanismo actual, guardá guion/voz/assets y evidencia.
3. Hacé un spike gráfico de PixiJS y/o Three.js y elegí la combinación más útil. Probá el render real y decidí si Remotion sigue como compositor.
4. Construí la biblioteca semántica y composiciones modulares. Concentrate en la calidad de los videos; no gastes la etapa en refactor de Python, persistencia, limpieza masiva o contracts productivos.
5. Implementá el adaptador y planificador automático de laboratorio. Renderizá DESPUÉS con las mismas noticias. Mirá los MP4 completos con audio; corregí componentes/reglas generales cuando sea necesario.
6. Congelá la implementación, probá casos nuevos sin retoques, registrá resultados honestos y fallbacks. No publiques.
7. Subí código y videos reales a GitHub, reemplazá el artefacto existente por la comparativa y verificá su reproducción. Entregá enlaces directos.
8. Cerrá con estado «pendiente de aprobación visual del responsable». Informá lo que funciona, lo que falta y cualquier bloqueo, costo o decisión que requiera revisión. No continúes a producción.

## 10. Qué debe quedar para una segunda etapa

Solamente después de la aprobación visual explícita: integración con el pipeline real, perfeccionamiento de prompts de Gemini y captions de publicación, contratos y validación completa de hechos, presupuesto operativo a escala, rendimiento en el host, caching, fallbacks de producción, cobertura y observabilidad, migración gradual y rollback. La etapa visual debe ser compatible con automatización y reglas de integridad desde ahora, pero no necesita completar toda esa ingeniería antes de mostrar un resultado.

No modifiques `main`, tareas del supervisor, colas de producción, flags activos, programadores, publicación a CMS/Meta, R2 productivo ni otros repositorios. No abras ni merges un PR de despliegue. Si hay cambios previos del operador en el árbol local, no los descartes: usá un worktree aislado.

Proponé, sin alterar documentación productiva en main, entradas posteriores para `docs/CURRENT_STATE.md` (laboratorio no desplegado y evidencia), `docs/BACKLOG.md` (pendientes del catálogo y gate visual antes de integración), y `docs/DECISIONS.md` (automatización reproducible y aprobación visual como condiciones previas a rollout). Indicá qué decisión anterior se reconsidera y qué hallazgos son hechos, inferencias o desconocidos. No afirmes que se adoptó una decisión técnica definitiva antes de la evaluación.

## 11. Formato de la entrega a la persona responsable

Primero el enlace al artefacto actualizado y los enlaces reproducibles a los videos ANTES y DESPUÉS en GitHub. Luego, de manera breve, rama y commit, casos reales, cómo ejecutarlos automáticamente, componentes realmente implementados/usados, decisiones de motor, costo de IA y bloqueos. Acompañá un manifest técnico en el repositorio, no un muro de texto en el artefacto.

El objetivo no es impresionar con el número de tests o de líneas modificadas. El objetivo es ver un video con una edición realmente moderna, dinámica, gráfica, atractiva y profesional, que cuente la noticia y que el sistema sea capaz de producir una y otra vez automáticamente.

**Primero demostrar el producto audiovisual, con código real y noticias reales. Después de la aprobación, terminar de pulir la ingeniería y pensar en producción.**
