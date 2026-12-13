# Mesa de diseño HIGH · evidencia y reglas

[Comparar control y ocho prototipos](galeria.html) descargando el HTML. Sin imágenes de terceros, guiones de publicación ni llamadas externas. Wireframes, no renders aprobados. Adaptaciones de temas vistos en OG, web y noticiero, ejemplos simulados. La comparación de lectura y tiempos de las familias queda para MEDIUM.

## Evidencia observada

- Tres OG recientes por LastWriteTime en output/web_media el 12/12 antes del diseño. Pronóstico, paso nevado y búsqueda urgente comparten mitad tipográfica a izquierda, foto a derecha, firma y resaltado azul. El primero enfatiza palabras funcionales, el último destaca edad en un caso sensible. Revisión visual local sin exportar identidades. OG no prueba el aspecto del feed IG. No había serie de imágenes finales en FotosLVR. Reconstrucción de control IG local: AutomaticInstagramCardV2 default a 0,33, sin foto. Póster con categoría duplicada en textura, gran vacío central y CTA fijo. AutomaticInstagramCardV2.tsx:73–77,299,411–414 papel y tinta comparten PhotoTop. PremiumSlide.tsx:126–146,340–393 ya aporta HeroMedia enmarcado y pleno. No duplicar renderizadores.
- EditorialReelV2.tsx:4–11,48,299,538–541 mantiene titular y usa drift en foto. hookStyle compatible sin variantes efectivas. No atribuir un experimento al flag. Revisar portada y reel juntos. ReelCoverV2, StoryV2, ServiceCardV2, WeeklyRecapV2 y NewscastCoverV5 registrados en v2/register.tsx. Galería de comparación existente scripts/visual_v2_gallery.py.
- Noticiero real del 11/12, scripts/newscast_inspect.py y hojas privadas apertura, movil_ui, fronteras y hoja_1fps, visual_plan V5. H264 de prueba aparte. 77,1 s, 7 historias, 27 tomas (4/4/4/4/5/4/2), decode OK, sin intervalos negros, congelados, silencios o estáticos detectados. −14,8 LUFS, pico −2 dBFS. Titular ya completo a 0,25 s, HUD compite brevemente con subtítulos que repiten el arranque. A 3 s cambia encuadre sin cambiar sustancialmente información. Historias 2–7 con un medio por bloque. En la quinta cinco tomas en modo card del mismo medio, revisar identificabilidad de personas antes de reutilizar. Una locución redondea a 154 ppm bajo guía 155–170. No equivale a aprobación.
- 30 días, 29 planes con voz, 27 con tiempo de render. 158 de 175 historias de tres tomas o más usan un único valor serializado de media. Es proxy por campo, no igualdad perceptual ni prueba de foto estática. p50/p95 en segundos render 139,12/382,02, locución 82,14/116,68, alineación 44,23/135,90, portada 6,94/187,33. Revisar outliers de portada antes de comprar CPU. Ppm p95 177,2 en 193 registros. No hay serie de retención identificada. No apagar por likes.

## ADR V1 · seleccionar composición por contenido

Registro puro {id,version,ratios,requires,forbids,safeZones,measure,render,fallback}. Respetar firma, paleta de tinta/papel/rojo y un solo acento. Diferenciar silueta al reducir a 90 px. Sin adornos de mapa ni relleno obligatorio.
1. Alerta verificada vigente → franja de hora y consecuencia enorme, contraste, acción y vencimiento. Sin dato horario seguro no parece alerta.
2. Revista → retrato protagonista autorizado y eje lateral, serif expresiva. Sin rostro utilizable, tipografía editorial. No usar archivo como actualidad.
3. Territorio → cabecera geográfica solo si distingue el hecho y foto panorámica local. Mapa con fuente y precisión explícita, sin pin inferido.
4. Datos → cifra con denominador, unidad y período, gráfico fiel y fuente. Sin comparabilidad usar dos filas explícitas.
5. Servicio → pasos o agenda tabular, beneficiario y plazo primero.
6. Cita → bloque tipográfico, atribución y contexto. Exige literal corroborado y permiso cuando corresponda.
7. Seguimiento → secuencia de hitos con diferencia destacada o díptico de dos assets distintos fechados.
8. Policial → fondo neutro, jerarquía baja y atribución visible, sin exposición de menores, rostros sensibles o culpabilidad inferida.

Filtrar por evidencia, legibilidad y relación de aspecto. Entre aptas, priorizar función y penalizar repetición de composición, activo y frase de apertura en las últimas cinco confirmadas del canal. Resolver empates por hash de pieza. Congelar plan al reservar, no rotar en retry. Una única opción válida gana aunque se repita. Sin aptas usar póster factual o no publicar. Mantener motores por workflow, sin override global. Comparar mismo caso y misma foto contra control, a 360 px, con máscara de feed, cuadrado y 9:16. Refluir líneas antes de bajar cuerpo, nunca cortar negaciones o sujetos.

## ADR V2 · video solo si explica

Antes de TTS, validar derechos, sensibilidad, resolución y aporte temporal (secuencia real, comparación o dos hitos con evidencia). Si solo repite título, elegir estática. “¿Sos de Chilecito?” solo con identificación visual válida y función concreta. Un recuento de paquetes sin desarrollo no justifica reel. Robos de motos agrupados requieren dedup y período, sin afirmar tendencia. Mostrar vigencia y zona en pronóstico. Apertura significativa 1–3 s, silencio intencional o voz, cortes ligados a pausas y duración del relato. Sin hook obligatorio. Sustituir bloque repetido por dato o frase cinética y ofrecer subtitulado accesible sin superponer texto idéntico.

Biblioteca candidata, con función de cada grupo. Reusar componentes solo cuando esa función corresponda:

- Orientar: contorno departamental, ruta validada, detalle de tramo, radio de cobertura, leyenda de escala.
- Situar en el tiempo: reloj de vigencia, calendario, eje de hitos, antes/después, sello de corrección.
- Comparar: barras desde cero, curva temporal, matriz de unidades, fracción del total, banda de faltantes.
- Probar: recorte documental con licencia, resaltado de fragmento, crédito, cita literal, rótulo de ilustración.
- Narrar: plano general, detalle sin interpolar evidencia, díptico, tarjeta de baja resolución, extensión desenfocada, parallax solo en ilustración.
- Guiar: paso numerado, pictograma de servicio, palabra clave sincronizada, transición por cambio de historia, cierre con acción. Evitar contador genérico.

Noticiero 21 h separado. Conservar build_plan_v5, validación, voz cacheada, control de duración y mapa de nomenclador. Una foto hasta dos encuadres informativos (general y detalle) como hipótesis de diseño, luego documento, tiempo o recortar guion. No simular tomas nuevas del hecho. Guardar huella visual y análisis por hash, modelo y versión. Movimiento no prueba diversidad. Usar habilidades lvr-motion-director y lvr-video-qa: zona esencial 200–1500 y x≤930 en 1080×1920, revisar también UI más conservadora, full ≤2×, detalle ≤2,35×, título fuera de subtítulos, música y SFX con licencia, true peak ≤−1,5 dBFS, −14±1 LUFS, sin solapes. Revisión humana de sensibilidad, precisión y sincronía dudosa. Portada con núcleo en 1:1 y firma en 3:4. Si falla render reintentar solo local con plan congelado, si falla factualidad retener. Alternativa de mascota low-poly propia con poses y sincronía de amplitud solo en servicio cultural, comparar contra narración sola sin otra voz. Diferida por costo, distracción y tono policial.

Remotion 4.0.501 y React locales, [licencia por elegibilidad](https://www.remotion.dev/license) verificar tamaño de equipo y uso, no dar gratuidad por sentada. FFmpeg [según build y componentes](https://ffmpeg.org/legal.html), Pillow y SVG local para gráficos, sin añadir SDK, IA por escena, paquetes de mapas, fuentes o música sin licencia. Medir cinco repeticiones frías y calientes con mismos assets y concurrencia, p50/p95 descriptivos, RAM pico de árbol y CPU, incluidos fallos y fallback. No confundir servidor persistente de estáticas con bundle propio de noticiero. No cambiar prioridad del supervisor.
