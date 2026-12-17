"""Catálogo ejecutable de recursos audiovisuales (mandato § 4).

    python -m lab.motion.catalog            # escribe lab/motion/CATALOG.md y catalog.json

Estado de cada recurso: ``implementado`` (código en remotion/src/lab, lo puede
elegir el planificador), ``pendiente`` o ``descartado`` (con motivo). ``usado en``
se calcula de los planes generados (``lab/motion/out/*/after_plan.json``): no se
declara uso que no esté en un plan real.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (n, familia, nombre, estado, motor/archivo o motivo)
CATALOG = [
    (1, "Hook", "Titular de impacto", "implementado", "DOM · typography.tsx ImpactHeadline (máscara + escala, ajuste a caja)"),
    (2, "Hook", "Último momento", "implementado", "DOM · graphics.tsx BrandOpen (barrido diagonal + sello vivo)"),
    (3, "Hook", "Baliza gráfica", "implementado", "PixiJS · pixiScene.ts beacon (1 ciclo/s, sin estrobo; azul sólo con intervención policial)"),
    (4, "Hook", "Flash de dato", "implementado", "PixiJS · Counter en el gancho DU cuando el primer tramo trae una cifra"),
    (5, "Tipografía", "Kinetic word", "implementado", "DOM · Captions stack / stack-xl / anchored / type"),
    (6, "Tipografía", "Texto en máscara", "implementado", "DOM · Captions mask (foto real dentro de la palabra clave)"),
    (7, "Tipografía", "Texto en profundidad", "pendiente", "requiere fuente en geometría 3D (Three.js TextGeometry) o capas con cámara"),
    (8, "Tipografía", "Texto anclado", "implementado", "PixiJS + Three.js · Chips con ícono 3D y línea guía punteada al pin proyectado del mapa 3D"),
    (9, "Tipografía", "Cita editorial", "implementado", "PixiJS · Quote (comilla gigante, revelado por máscara); sólo con verbo de habla pegado"),
    (10, "Cartelería", "Cinta diagonal", "implementado", "PixiJS · Ribbon (máscara de entrada, sombra real, texto que corre)"),
    (11, "Cartelería", "Sello editorial", "implementado", "PixiJS · Stamp (golpe con rebote, doble borde de tinta, sombra)"),
    (12, "Cartelería", "Panel transparente", "implementado", "DOM + PixiJS · subtítulo karaoke en vidrio (DOM) + KeyFact con ícono 3D y revelado (PixiJS)"),
    (13, "Cartelería", "Bocadillo/llamada", "pendiente", "sin detección de sujeto no hay a qué anclarlo honestamente"),
    (14, "Medios", "Foto hero", "implementado", "PixiJS · PerspectiveMesh a pantalla completa"),
    (15, "Medios", "Collage animado", "implementado", "PixiJS · tarjetas con entradas independientes (2–3 fotos reales)"),
    (16, "Medios", "Split-screen", "implementado", "PixiJS · dos fotos con divisor diagonal móvil"),
    (17, "Medios", "Paralaje 2.5D", "implementado", "PixiJS · cámara en perspectiva (giro/inclinación) sobre la foto plana; sin separación de planos"),
    (18, "Medios", "Detalle/zoom", "implementado", "PixiJS · encuadre de detalle hacia el foco calculado"),
    (19, "Medios", "Contact sheet", "pendiente", "el cierre usa un mosaico; falta el foco que recorre las fotos"),
    (20, "Medios", "Recorte sujeto", "descartado", "no hay segmentación confiable local; no se simula"),
    (21, "Clima", "Lluvia", "implementado", "PixiJS · 3 planos + salpicaduras; capa frontal sobre el texto"),
    (22, "Clima", "Nubes/tormenta", "implementado", "PixiJS · nubes procedurales + rayo ramificado sincronizado con la palabra"),
    (23, "Clima", "Viento", "pendiente", "sin caso real con viento en esta tanda"),
    (24, "Clima", "Granizo", "implementado", "PixiJS · partículas con rebote parabólico desde la palabra 'granizo'"),
    (25, "Clima", "Calor", "implementado", "PixiJS · DisplacementFilter con ruido que sube + gradiente térmico"),
    (26, "Clima", "Termómetro", "implementado", "PixiJS · mercurio con brillo y cifra exacta con resplandor (cuenta desde 0)"),
    (27, "Clima", "Sol/UV", "pendiente", "sin dato de índice UV en los casos"),
    (28, "Clima", "Protección/consejo", "implementado", "PixiJS · Tip (emoji 3D del consejo dentro de anillos que respiran)"),
    (29, "Policiales", "Fuego/humo estilizado", "implementado", "PixiJS · brasas sólo sobre fondos gráficos, nunca sobre la foto del hecho"),
    (30, "Policiales", "Perímetro", "pendiente", "cinta de precaución: falta regla de cuándo corresponde"),
    (31, "Geografía", "Mapa local", "implementado", "Three.js · provincia extruida (contorno IGN), pin, alerta, lluvia 3D"),
    (32, "Geografía", "Ruta/recorrido", "pendiente", "requiere trazados reales de rutas (no están en el nomenclador)"),
    (33, "Datos", "Contador", "implementado", "PixiJS · Counter con relieve 2.5D y brillo + Tally (pictogramas 3D que caen)"),
    (34, "Datos", "Comparador", "implementado", "PixiJS · Bars (sólo antes/ahora; montos distintos van como etiquetas)"),
    (35, "Datos", "Porcentaje", "implementado", "PixiJS · Ring con chispa en la punta del arco"),
    (36, "Datos", "Serie temporal", "pendiente", "no hay series históricas en el insumo; no se dibujan curvas inventadas"),
    (37, "Datos", "Moneda/objeto 3D", "implementado", "Three.js · pilas de monedas iluminadas (ilustrativas, no escala del dato)"),
    (38, "Datos", "Variación", "implementado", "PixiJS · Trend (línea que se traza + emoji 📈/📉)"),
    (39, "Servicios", "Reloj/horario", "implementado", "PixiJS · Clock (hora) y reloj de franja 08:00 → 18:00 con barra de 24 h"),
    (40, "Servicios", "Calendario", "implementado", "PixiJS · Calendar (hoja con anillas que cae y se da vuelta; sólo con fecha concreta)"),
    (41, "Servicios", "Pasos/proceso", "implementado", "PixiJS · Steps (nodos con ícono 3D conectados al ritmo de la voz)"),
    (42, "Servicios", "Electricidad/estado", "pendiente", "sin caso real de cortes en esta tanda"),
    (43, "Política", "Documento", "pendiente", "sin documento real atribuible en los casos"),
    (44, "Política", "Votación/presupuesto", "pendiente", "sin totales verificados en los casos"),
    (45, "Deportes", "Marcador", "pendiente", "deportes está excluido del flujo de noticias locales"),
    (46, "Deportes", "Cronómetro", "pendiente", "ídem"),
    (47, "Deportes", "Campo/esquema", "pendiente", "ídem"),
    (48, "CTA", "Compartir", "implementado", "PixiJS · gesto con trayectoria punteada e ícono 3D (sólo información útil)"),
    (49, "CTA", "Guardar/comentar", "implementado", "PixiJS · marcador o burbuja 3D según el tipo de nota"),
    (50, "CTA", "Firma dinámica", "implementado", "PixiJS · mosaico de las fotos reales + logo + cuenta"),
    # Kit de movimiento PixiJS (motion-lab/2): energía visual sobre todo el Reel.
    (51, "Kit PixiJS", "Placas diagonales", "implementado", "PixiJS · motionKit.ts slabs (barrido de marca en el corte)"),
    (52, "Kit PixiJS", "Fuga de luz", "implementado", "PixiJS · motionKit.ts leak (dos luces aditivas cruzadas)"),
    (53, "Kit PixiJS", "Destello de corte", "implementado", "PixiJS · motionKit.ts flash (decae en 6 cuadros, sin estrobo)"),
    (54, "Kit PixiJS", "Líneas de velocidad", "implementado", "PixiJS · motionKit.ts speed (radiales en el gancho)"),
    (55, "Kit PixiJS", "Onda de choque", "implementado", "PixiJS · motionKit.ts shock (cuando cae un dato)"),
    (56, "Kit PixiJS", "Estallido de chispas", "implementado", "PixiJS · motionKit.ts burst (partículas con gravedad)"),
    (57, "Kit PixiJS", "Haz de escaneo", "implementado", "PixiJS · motionKit.ts scan (mapa y pasos)"),
    (58, "Kit PixiJS", "Estelas de velocidad", "implementado", "PixiJS · motionKit.ts streaks (BlurFilter horizontal)"),
    (59, "Kit PixiJS", "Golpe de cámara", "implementado", "cameraKick: zoom y giro breve en cada palabra clave"),
    (60, "Kit PixiJS", "Sacudida de impacto", "implementado", "cameraKick: rayo y revelación de datos"),
    (61, "Kit PixiJS", "Separación RGB", "implementado", "PixiJS · pixiScene.ts mallas fantasma rojo/cian en cada toma"),
    (62, "Kit PixiJS", "Latigazo con desenfoque", "implementado", "PixiJS · BlurFilter horizontal en la entrada de escena"),
    (63, "Kit PixiJS", "Bokeh", "implementado", "PixiJS · discos luminosos en 3 profundidades"),
    (64, "Kit PixiJS", "Anillos de energía", "implementado", "PixiJS · arcos segmentados que giran detrás del dato"),
    (65, "Kit PixiJS", "Formas flotantes", "implementado", "PixiJS · triángulos, cruces y círculos que giran"),
    (66, "Kit PixiJS", "Piso en perspectiva", "implementado", "PixiJS · retícula que avanza hacia cámara (fondo sin foto)"),
    (67, "Kit PixiJS", "Semitono", "implementado", "PixiJS · trama de puntos sobre el duotono"),
    # motion-lab/3: componentes salidos de la minería de 12.700 notas (corpus_patterns.md).
    (68, "Narrativa", "Sticker 3D (Fluent Emoji)", "implementado", "PixiJS · emoji 3D MIT con borde blanco, sombra, rebote; aparece al decir la palabra"),
    (69, "Narrativa", "Cartel narrativo", "implementado", "PixiJS · caja con canto: 'SIN HERIDOS', '3 CENTROS' (sólo lo que dice el guion)"),
    (70, "Narrativa", "Etiquetas de precio", "implementado", "PixiJS · dos montos distintos colgando con su rótulo (barras sólo si es antes/ahora)"),
    (71, "Narrativa", "Libreta 'Tomá nota'", "implementado", "PixiJS · 📝 escribiendo renglones (la libreta ya trae lápiz); el remate deja de ser texto"),
    (72, "Identidad", "Paleta y fondo por sección", "implementado", "policiales, sociedad, economía, salud, educación, interior, política, cultura, clima"),
    (73, "Identidad", "Energía por sección", "implementado", "golpes, sacudidas, glitch y cortes según la sección; luto sin efectos"),
    (74, "Identidad", "Íconos 3D", "implementado", "PixiJS · todos los íconos de componentes pasan de trazo SVG a Fluent Emoji 3D"),
    # motion-lab/5: casos del corpus sin componente propio (detect.py + pgraphics2.ts)
    (75, "Datos", "Proporción (X de cada Y)", "implementado", "PixiJS · pictogramas 3D (≤ 20) o grilla de 100; se encienden los que cuentan"),
    (76, "Datos", "Variación porcentual antes/ahora", "implementado", "PixiJS · barras proporcionales al % dicho + flecha; reemplaza al anillo cuando hay verbo de cambio"),
    (77, "Datos", "Avance de obra", "implementado", "PixiJS · barra con franjas de obra y 👷 en el frente de avance"),
    (78, "Deportes", "Marcador deportivo", "implementado", "PixiJS · tarjetas que caen; ganador en color; equipos sólo si la frase los nombra"),
    (79, "Deportes", "Podio / puesto", "implementado", "PixiJS · podio 2-1-3 con medalla 3D; insignia con el número desde el 4.º"),
    (80, "Servicio", "Teléfono útil", "implementado", "PixiJS · 📞 que suena y número marcado; servicio según el número (911, 107, 100, 144…)"),
    (81, "Servicio", "Requisitos con tildes", "implementado", "PixiJS · tablilla con casillas; requisitos no tienen orden (los pasos sí)"),
    (82, "Servicio", "Días de la semana", "implementado", "PixiJS · L M M J V S D; rango con barra; nombres propios con mayúscula no cuentan"),
    (83, "Clima", "Máxima y mínima", "implementado", "PixiJS · escala de color con los dos marcadores; exige ambos valores"),
    (84, "Clima", "Velocímetro (viento)", "implementado", "PixiJS · aguja con rebote, zonas ámbar/roja, km/h"),
    (85, "Clima", "Pluviómetro", "implementado", "PixiJS · probeta que se llena hasta los mm dichos, gotas cayendo"),
    (86, "Lugar", "Distancia en ruta", "implementado", "PixiJS · auto 3D recorre la ruta hasta el pin del destino"),
    (87, "Lugar", "Escudo de ruta y mojón", "implementado", "PixiJS · escudo nacional / provincial y mojón con el km"),
    (88, "Tiempo", "Línea de tiempo", "implementado", "PixiJS · años dichos en orden, el último en color"),
    (89, "Tiempo", "Duración en celdas", "implementado", "PixiJS · ⏳ y una celda por día/hora (hasta 60)"),
    (90, "Economía", "Ticket de precios", "implementado", "PixiJS · tres o más precios distintos impresos con su rótulo (sustantivo, nunca verbo)"),
    (91, "Clima", "Nivel de alerta", "implementado", "PixiJS · escala verde/amarilla/naranja/roja con el nivel encendido"),
    (92, "Servicio", "Sitio web / trámite online", "implementado", "PixiJS · navegador que escribe la dirección; nunca sitios de apuestas"),
]


def usage() -> dict[int, list[str]]:
    out: dict[int, list[str]] = {}
    for plan in sorted((HERE / "out").glob("*/after_plan.json")):
        meta = json.loads(plan.read_text(encoding="utf-8")).get("meta") or {}
        for c in meta.get("components") or []:
            out.setdefault(int(c["n"]), []).append(plan.parent.name)
    return out


def main() -> int:
    used = usage()
    rows = [{"n": n, "familia": fam, "recurso": name, "estado": st, "detalle": det, "usado_en": used.get(n, [])} for n, fam, name, st, det in CATALOG]
    (HERE / "catalog.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    impl = sum(r["estado"] == "implementado" for r in rows)
    in_use = sum(bool(r["usado_en"]) for r in rows)
    lines = ["# Catálogo de recursos del laboratorio audiovisual (50 del mandato + kit PixiJS)", "",
             f"Implementados: **{impl} de {len(rows)}** · usados en los videos generados: **{in_use}** · "
             f"pendientes: {sum(r['estado'] == 'pendiente' for r in rows)} · descartados: {sum(r['estado'] == 'descartado' for r in rows)}.", "",
             "Generado por `python -m lab.motion.catalog` a partir de los planes reales (`lab/motion/out/*/after_plan.json`).", "",
             "| Nº | Familia | Recurso | Estado | Motor / motivo | Usado en |", "|---:|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['n']} | {r['familia']} | {r['recurso']} | {r['estado']} | {r['detalle']} | {', '.join(r['usado_en']) or '—'} |")
    (HERE / "CATALOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{impl} implementados, {in_use} usados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
