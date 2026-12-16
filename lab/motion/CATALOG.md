# Catálogo de recursos del laboratorio audiovisual

Implementados: **35 de 50** · usados en los videos generados: **30** · pendientes: 14 · descartados: 1.

Generado por `python -m lab.motion.catalog` a partir de los planes reales (`lab/motion/out/*/after_plan.json`).

| Nº | Familia | Recurso | Estado | Motor / motivo | Usado en |
|---:|---|---|---|---|---|
| 1 | Hook | Titular de impacto | implementado | DOM · typography.tsx ImpactHeadline (máscara + escala, ajuste a caja) | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco, du-una-familia-tipo-necesito-737-000-para-cubrir-la, um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 2 | Hook | Último momento | implementado | DOM · graphics.tsx BrandOpen (barrido diagonal + sello vivo) | um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 3 | Hook | Baliza gráfica | implementado | PixiJS · pixiScene.ts beacon (1 ciclo/s, sin estrobo; azul sólo con intervención policial) | um-controlan-un-incendio-en-un-complejo-de-departam, um-un-incendio-dano-una-vivienda-en-tuizon |
| 4 | Hook | Flash de dato | implementado | DOM · Counter en el gancho DU cuando el primer tramo trae una cifra | — |
| 5 | Tipografía | Kinetic word | implementado | DOM · Captions stack / stack-xl / anchored / type | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco, du-una-familia-tipo-necesito-737-000-para-cubrir-la, um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 6 | Tipografía | Texto en máscara | implementado | DOM · Captions mask (foto real dentro de la palabra clave) | um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 7 | Tipografía | Texto en profundidad | pendiente | requiere fuente en geometría 3D (Three.js TextGeometry) o capas con cámara | — |
| 8 | Tipografía | Texto anclado | implementado | DOM + Three.js · Chips con línea guía al pin proyectado del mapa 3D | um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 9 | Tipografía | Cita editorial | implementado | DOM · Quote (sólo si el tramo de dato no trae cifra) | — |
| 10 | Cartelería | Cinta diagonal | implementado | DOM · Ribbon (entrada por recorte, texto en movimiento) | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco, um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 11 | Cartelería | Sello editorial | implementado | DOM · Stamp (golpe con rebote) | um-emiten-alerta-amarilla-por-tormentas-y-piden-pre |
| 12 | Cartelería | Panel transparente | implementado | DOM · subtítulo karaoke en vidrio + KeyFact | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco, du-una-familia-tipo-necesito-737-000-para-cubrir-la, um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 13 | Cartelería | Bocadillo/llamada | pendiente | sin detección de sujeto no hay a qué anclarlo honestamente | — |
| 14 | Medios | Foto hero | implementado | PixiJS · PerspectiveMesh a pantalla completa | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco, du-una-familia-tipo-necesito-737-000-para-cubrir-la, um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 15 | Medios | Collage animado | implementado | PixiJS · tarjetas con entradas independientes (2–3 fotos reales) | um-controlan-un-incendio-en-un-complejo-de-departam, um-un-incendio-dano-una-vivienda-en-tuizon |
| 16 | Medios | Split-screen | implementado | PixiJS · dos fotos con divisor diagonal móvil | — |
| 17 | Medios | Paralaje 2.5D | implementado | PixiJS · cámara en perspectiva (giro/inclinación) sobre la foto plana; sin separación de planos | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco, du-una-familia-tipo-necesito-737-000-para-cubrir-la, um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 18 | Medios | Detalle/zoom | implementado | PixiJS · encuadre de detalle hacia el foco calculado | — |
| 19 | Medios | Contact sheet | pendiente | el cierre usa un mosaico; falta el foco que recorre las fotos | — |
| 20 | Medios | Recorte sujeto | descartado | no hay segmentación confiable local; no se simula | — |
| 21 | Clima | Lluvia | implementado | PixiJS · 3 planos + salpicaduras; capa frontal sobre el texto | um-emiten-alerta-amarilla-por-tormentas-y-piden-pre |
| 22 | Clima | Nubes/tormenta | implementado | PixiJS · nubes procedurales + rayo ramificado sincronizado con la palabra | um-emiten-alerta-amarilla-por-tormentas-y-piden-pre |
| 23 | Clima | Viento | pendiente | sin caso real con viento en esta tanda | — |
| 24 | Clima | Granizo | implementado | PixiJS · partículas con rebote parabólico desde la palabra 'granizo' | um-emiten-alerta-amarilla-por-tormentas-y-piden-pre |
| 25 | Clima | Calor | implementado | PixiJS · DisplacementFilter con ruido que sube + gradiente térmico | um-emiten-alerta-amarilla-por-tormentas-y-piden-pre |
| 26 | Clima | Termómetro | implementado | SVG · mercurio y cifra exacta (cuenta desde 0) | um-emiten-alerta-amarilla-por-tormentas-y-piden-pre |
| 27 | Clima | Sol/UV | pendiente | sin dato de índice UV en los casos | — |
| 28 | Clima | Protección/consejo | implementado | SVG · Tip (ícono que se dibuja según el consejo: repelente, agua, sol) | um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
| 29 | Policiales | Fuego/humo estilizado | implementado | PixiJS · brasas sólo sobre fondos gráficos, nunca sobre la foto del hecho | um-controlan-un-incendio-en-un-complejo-de-departam, um-un-incendio-dano-una-vivienda-en-tuizon |
| 30 | Policiales | Perímetro | pendiente | cinta de precaución: falta regla de cuándo corresponde | — |
| 31 | Geografía | Mapa local | implementado | Three.js · provincia extruida (contorno IGN), pin, alerta, lluvia 3D | um-emiten-alerta-amarilla-por-tormentas-y-piden-pre |
| 32 | Geografía | Ruta/recorrido | pendiente | requiere trazados reales de rutas (no están en el nomenclador) | — |
| 33 | Datos | Contador | implementado | DOM · Counter (valor final exacto) + Tally (cantidades ≤ 12 como íconos) | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco, du-una-familia-tipo-necesito-737-000-para-cubrir-la |
| 34 | Datos | Comparador | implementado | DOM · Bars (dos montos del mismo guion, proporcionales) | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-una-familia-tipo-necesito-737-000-para-cubrir-la |
| 35 | Datos | Porcentaje | implementado | SVG · Ring | — |
| 36 | Datos | Serie temporal | pendiente | no hay series históricas en el insumo; no se dibujan curvas inventadas | — |
| 37 | Datos | Moneda/objeto 3D | implementado | Three.js · pilas de monedas iluminadas (ilustrativas, no escala del dato) | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-una-familia-tipo-necesito-737-000-para-cubrir-la |
| 38 | Datos | Variación | implementado | SVG · Trend (alza/baja sin cifras inventadas) | du-una-familia-tipo-necesito-737-000-para-cubrir-la |
| 39 | Servicios | Reloj/horario | implementado | SVG · Clock (hora) y HourRange (franja de 24 h) | du-habilitan-tres-nuevos-centros-para-desechar-esco |
| 40 | Servicios | Calendario | implementado | DOM · Calendar (hoja que cae) | du-cuotas-de-colegios-privados-alcanzan-los-500-mil |
| 41 | Servicios | Pasos/proceso | implementado | DOM · Steps (nodos conectados al ritmo de la voz) | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco |
| 42 | Servicios | Electricidad/estado | pendiente | sin caso real de cortes en esta tanda | — |
| 43 | Política | Documento | pendiente | sin documento real atribuible en los casos | — |
| 44 | Política | Votación/presupuesto | pendiente | sin totales verificados en los casos | — |
| 45 | Deportes | Marcador | pendiente | deportes está excluido del flujo de noticias locales | — |
| 46 | Deportes | Cronómetro | pendiente | ídem | — |
| 47 | Deportes | Campo/esquema | pendiente | ídem | — |
| 48 | CTA | Compartir | implementado | DOM/SVG · gesto con trayectoria (sólo información útil) | du-habilitan-tres-nuevos-centros-para-desechar-esco, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre |
| 49 | CTA | Guardar/comentar | implementado | DOM/SVG · marcador o burbuja según el tipo de nota | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-una-familia-tipo-necesito-737-000-para-cubrir-la |
| 50 | CTA | Firma dinámica | implementado | DOM · mosaico de las fotos reales + logo + cuenta | du-cuotas-de-colegios-privados-alcanzan-los-500-mil, du-habilitan-tres-nuevos-centros-para-desechar-esco, du-una-familia-tipo-necesito-737-000-para-cubrir-la, um-controlan-un-incendio-en-un-complejo-de-departam, um-emiten-alerta-amarilla-por-tormentas-y-piden-pre, um-un-incendio-dano-una-vivienda-en-tuizon |
