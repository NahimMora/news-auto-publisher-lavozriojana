# Visual Motion Lab

Laboratorio aislado para comparar el Reel de una nota (formatos **UM** "Último
momento" y **DU** "Dato útil") renderizado con el motor vigente (ANTES) y con un
motor nuevo PixiJS + Three.js + Remotion (DESPUÉS), sobre **noticias reales ya
scrapeadas**, con el mismo guion y la misma voz.

No toca producción: no publica, no cambia tareas, colas, flags ni el render
de producción. La composición `MotionLabReel` se registra aparte en `Root.tsx`.

Estado: **pendiente de aprobación visual del responsable**.

## Requisitos

- Python del proyecto (`venv`) con `requirements.txt`; `ffmpeg`/`ffprobe` en el PATH.
- `remotion/`: `npm ci` (incluye `pixi.js` 8 y `three`). Render con `--gl=angle`.
- whisper.cpp para alinear la voz (`NIGHTLY_NEWSCAST_ALIGNER_DIR`).
- Para el paso de preparación: clave de Gemini en el `.env` (sólo guion, voz y
  control de fotos). Con el insumo ya preparado no hay ninguna llamada de IA.
- Lectura (sólo lectura) del estado de producción para ubicar la nota
  (`--prod-data`, por defecto `C:\LVR\data`; el SQLite se abre con `mode=ro`).
  Si la nota ya salió de la cola web reciente, se toma del archivo editorial.

## Comandos

```powershell
# Prepara insumo + ANTES (FormatReel de producción) + DESPUÉS (motor nuevo)
python -m lab.motion.run --kind um --url <url-de-la-nota> --before --after

# Sólo el plan determinista (sin render, sin IA si el insumo existe)
python -m lab.motion.run --kind du --url <url> --plan-only

# Catálogo de recursos (estado + uso real en los planes)
python -m lab.motion.catalog

# Manifiestos técnicos (hashes, versiones, comandos) en docs/refactor/evidence/claude-motion-lab/
python -m lab.motion.evidence

# Minería de patrones en las notas scrapeadas (sólo conteos, base en sólo lectura)
python -m lab.motion.corpus

# Tabla de rendimiento ANTES/DESPUÉS (renderiza los casos y mide; --no-render sólo mide)
python -m lab.motion.bench

# Galería: un clip por componente con datos reales (escena real de su caso o ejemplo del archivo)
python -m lab.motion.gallery --render

# Pruebas del planificador y de los detectores
python -m unittest tests.test_motion_lab_planner tests.test_motion_detect -v
```

El proceso se aísla solo: `LVR_DATA_DIR`, `LVR_LOGS_DIR`, `LVR_OUTPUT_DIR` y
`LVR_FOTOS_DIR` apuntan a `lab/motion/out/state`, y se quitan del entorno las
credenciales de publicación (FB, IG, Meta, R2, web, WhatsApp, TikTok).

## Salidas

| Ruta | Contenido | ¿En git? |
|---|---|---|
| `remotion/public/lab/<caso>/input.json` | insumo: nota, fotos, guion, voz, alineación, tramos | no (medios de terceros) |
| `lab/motion/out/<caso>/before.mp4` | ANTES: `FormatReel` de producción, mismo guion y voz | no |
| `lab/motion/out/<caso>/after.mp4` | DESPUÉS: `MotionLabReel`, loudnorm −14 LUFS | no |
| `lab/motion/out/<caso>/after_plan.json` | plan del motor (escenas, recursos, semilla, hash) | copia en `docs/refactor/evidence` |
| `lab/motion/out/budget.json` | libro de gasto de IA | copia en `docs/refactor/evidence` |
| `docs/refactor/evidence/claude-motion-lab/<caso>/manifest.json` | hashes de insumo, medios, voz, plan y MP4; versiones; comandos | sí |

Los MP4 y las fotos no se suben al repositorio público: se ven en el artefacto
privado de comparación.

## Cómo decide el motor

`planner.py` es determinista (misma entrada + semilla ⇒ mismo `plan_hash`) y no
tiene reglas por ID ni por título. Lee la semántica de cada tramo del guion
validado y elige una familia de recursos:

| Señal del tramo | Recurso |
|---|---|
| localidad del nomenclador o alcance provincial | mapa 3D (Three.js) + rótulos anclados al pin |
| lugar sin nomenclador (calle, barrio) | foto con cortes + rótulos; **nunca mapa** |
| tormenta | lluvia en 3 planos, nubes, rayo en la palabra "eléctrica", granizo con rebote (PixiJS) |
| temperatura | termómetro con la cifra exacta + calor por desplazamiento |
| porcentaje | anillo |
| monto (primero) | contador con relieve + monedas 3D |
| dos montos de cosas distintas | etiquetas de precio colgantes, cada una con su rótulo |
| dos montos "antes/ahora" | comparador proporcional |
| cantidad chica (≤ 12) | íconos que caen uno por uno |
| "de 8 a 18" con horario | reloj de franja (agujas de 8 a 18, sector pintado, barra de 24 h) |
| palabra con objeto concreto (tormenta, bomberos, patrullero, escuela…) | sticker 3D al decirla, una vez por video |
| negación narrativa ("no hubo heridos") | cartel "SIN HERIDOS" |
| remate "tomá nota" | libreta 3D con mano que escribe |
| hora / fecha | reloj / calendario |
| lista o 3+ ítems | pasos conectados |
| "baja"/"sube" sin cifra | indicador de variación, sin números inventados |
| tarjeta de texto | ficha destacada |
| UM policial o incendio | baliza gráfica suave (sin estrobo) en el gancho; brasas sólo sobre fondos gráficos |

Rotaciones con semilla evitan repetir transición, estilo de subtítulo o fondo
en escenas seguidas. Ver `CATALOG.md` para los recursos y su estado.

### Identidad por sección y capa PixiJS (motion-lab/3 y 4)

`style.py` da a cada sección su paleta, patrón de fondo y energía (policiales
rojo y cinta de peligro con más golpes; sociedad verde agua y plano técnico,
calmo; economía verde y ticket; educación azul y cuaderno; clima amarillo y
cielo). En notas sensibles no hay stickers ni efectos.

Todos los gráficos del plan se dibujan en PixiJS (`engine/overlay.ts` y
`engine/pgraphics.ts`), con íconos Fluent Emoji 3D (MIT, `@lobehub/fluent-emoji-3d`,
copiados a `public/lab/_emoji` al renderizar). En DOM quedan sólo el titular,
los subtítulos y la marca: texto que tiene que leerse nítido palabra por palabra.

### Casos de dato con forma propia (motion-lab/5)

`detect.py` lee cada tramo del guion y reconoce 19 formas de dato que antes
caían en un contador, un anillo o una ficha genérica: proporción ("3 de cada
10"), variación con verbo ("cayó 10,9 %"), avance de obra, resultado deportivo,
puesto, teléfono útil, requisitos, días de la semana, máxima y mínima, viento en
km/h, milímetros de lluvia, distancia, ruta y kilómetro, años, duración, varios
precios, nivel de alerta, sitio web y cita con verbo de habla. Cada detector
copia el dato tal como está escrito y no dispara si falta una parte (máxima sin
mínima, comillas sin "dijo", días con mayúscula que son nombre propio). Nunca
muestra sitios de apuestas.

Los dibuja `engine/pgraphics2.ts`. Cuántas notas reales activan cada uno queda
en `docs/refactor/evidence/claude-motion-lab/gallery_coverage.json` (sólo
conteos).

### El dato manda, una vez, y la voz nunca desaparece (motion-lab/5.1)

- **Formas naturales.** "El 19 % de los alumnos" es una proporción (el rótulo
  conserva "19 %"); "durante cuatro jornadas" es una duración (número en
  letras); "campeón del…", "lograron el título" y "triunfó en el campeonato"
  son un podio.
- **El dato gana a los rótulos.** En los tramos de lugar o de relato, un dato
  con forma propia reemplaza las fichas sobre la foto, salvo que haya una
  localidad del nomenclador o la provincia que mostrar: entonces va el mapa.
- **Del gancho al primer tramo.** Si el dato sólo está en el gancho ("¡Alerta
  naranja…!", "¡… campeón del TC 2000!"), lo muestra el primer tramo que no
  tiene uno propio.
- **Una vez por video.** Cada componente de dato aparece una sola vez.
- **Provincia.** "Provincia" no es La Rioja cuando el título o el tramo nombran
  otra provincia y no a La Rioja ("Ruta 118, provincia de Corrientes" nunca
  dibuja el mapa riojano).
- **Subtítulo eco.** Cuando un gráfico escribe el dato, el subtítulo grande se
  apaga (no se repite), pero la voz sigue en pantalla: una franja compacta
  (y 1300–1400) palabra por palabra, con un bloque de acento que salta a la
  palabra que se está diciendo (`EcoCaptions`, `captions.eco` en el plan).

## Costos de IA

Tope duro USD 0,50; límite operativo USD 0,45 (`MOTION_LAB_SAFE_LIMIT_USD`).
Cada llamada se bloquea antes de hacerse si el gasto acumulado más el peor caso
estimado supera el límite, y luego se registra con los tokens reales.
