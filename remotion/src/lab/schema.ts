// Contrato del plan audiovisual del laboratorio (lo genera lab/motion/planner.py).
// Todas las coordenadas salen del layout y de los tamaños de los medios; nunca
// del ID de una noticia.
import { z } from "zod";

const Word = z.object({ t: z.string(), f: z.number(), e: z.number(), key: z.boolean() });
const Media = z.object({
  id: z.string(),
  file: z.string(),
  kind: z.enum(["photo", "video"]),
  w: z.number(),
  h: z.number(),
  focusX: z.number(),
  focusY: z.number(),
});
const Fx = z.object({
  type: z.string(), // rain | clouds | lightning | hail | heat | embers | dust | sweep | haze
  from: z.number(),
  to: z.number(),
  intensity: z.number(),
  at: z.number().optional(), // cuadro del evento (rayo, impacto)
});
const Graphic = z.object({
  type: z.string(), // thermometer | counter | ring | bars | calendar | clock | steps | chips | ribbon | stamp | check | quote | map3d | coins3d | cta
  from: z.number(),
  to: z.number(),
  data: z.record(z.string(), z.any()),
});
const Scene = z.object({
  id: z.string(),
  beat: z.number(),
  role: z.string(),
  layout: z.string(), // hero | split | collage | detail | map | datahero | glass | storm | cta
  from: z.number(),
  dur: z.number(),
  media: z.array(z.object({ id: z.string(), framing: z.string(), move: z.string(), from: z.number().optional() })),
  fx: z.array(Fx),
  graphics: z.array(Graphic),
  // until: frame local desde el que el subtítulo grande calla porque un gráfico ya escribe el dato.
  // eco: alto de la franja donde, desde `until`, la voz sigue en un subtítulo compacto palabra a palabra.
  captions: z.object({ style: z.string(), y: z.number(), align: z.string(), until: z.number().optional(), eco: z.number().optional() }),
  transition: z.string(),
  tone: z.string(),
});

export const MotionLabSchema = z.object({
  version: z.string(),
  fps: z.number(),
  totalFrames: z.number(),
  seed: z.number(),
  kind: z.string(),
  badge: z.string(),
  accent: z.string(),
  title: z.string(),
  credit: z.string(),
  place: z.object({ label: z.string(), x: z.number(), y: z.number() }).nullable(),
  voice: z.string(),
  music: z.object({ file: z.string(), gainDb: z.number() }).nullable(),
  sfx: z.array(z.object({ file: z.string(), at: z.number(), gainDb: z.number() })),
  media: z.array(Media),
  words: z.array(Word),
  scenes: z.array(Scene),
  // Identidad de la sección (paleta, fondo, energía).
  theme: z
    .object({ accent: z.string(), second: z.string(), base: z.string(), pattern: z.string(), energy: z.number(), glitch: z.boolean(), section: z.string(), register: z.string().default("urgente") })
    .default({ accent: "#D7192A", second: "#FFFFFF", base: "#0B0D12", pattern: "plain", energy: 0.8, glitch: true, section: "sociedad", register: "urgente" }),
  // Eventos del kit de movimiento PixiJS (cortes, palabras clave, revelación de datos).
  kinetic: z
    .array(
      z.object({
        type: z.string(),
        at: z.number(),
        dur: z.number().optional(),
        x: z.number().optional(),
        y: z.number().optional(),
        color: z.string().optional(),
        intensity: z.number().optional(),
      }),
    )
    .default([]),
});

export type MotionLabProps = z.infer<typeof MotionLabSchema>;
export type SceneT = MotionLabProps["scenes"][number];
export type MediaT = MotionLabProps["media"][number];
export type FxT = SceneT["fx"][number];
export type GraphicT = SceneT["graphics"][number];
export type WordT = MotionLabProps["words"][number];
export type ThemeT = MotionLabProps["theme"];
