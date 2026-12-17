// Kit de movimiento PixiJS: capa global de energía sobre todo el Reel.
//
// Cada evento lo dicta el plan (`props.kinetic`, generado por planner.py a
// partir de cortes, palabras clave y revelaciones de datos); acá sólo se dibuja.
// Todo es función pura del frame: el mismo cuadro da siempre la misma imagen.
import { Application, BlurFilter, Container, Graphics, Sprite, Texture } from "pixi.js";
import { ease, easeInOut, hash, prog } from "../rand";
import { glowTexture, gradientTexture } from "./textures";
import type { PixiUpdate } from "./PixiStage";

export type KineticEvent = { type: string; at: number; dur?: number; x?: number; y?: number; color?: string; intensity?: number };

const hex = (c: string | undefined, fb: number) => (c ? parseInt(c.replace("#", ""), 16) : fb);

type K = { W: number; H: number; seed: number; accent: number; layer: Container };

// Placas diagonales de marca que cruzan la pantalla (barrido de corte).
function slabs(k: K, e: KineticEvent): PixiUpdate {
  const cols = [k.accent, 0xffffff, 0x111318];
  const bars = cols.map((c) => {
    const g = new Graphics().rect(-k.H, -90, k.H * 2, 180).fill(c);
    g.rotation = -0.42;
    k.layer.addChild(g);
    return g;
  });
  const dir = hash(e.at, k.seed) > 0.5 ? 1 : -1;
  return (f) => {
    bars.forEach((b, i) => {
      const t = prog(f, e.at - 7 + i * 2, 15);
      b.visible = t > 0 && t < 1;
      const x = (-k.W * 1.4 + k.W * 2.8 * easeInOut(t)) * dir;
      b.position.set(k.W / 2 + x, k.H * (0.3 + 0.2 * i));
      b.scale.y = 0.6 + 0.8 * Math.sin(Math.PI * t);
    });
  };
}

// Fuga de luz cálida/roja aditiva que atraviesa el cuadro.
function leak(k: K, e: KineticEvent): PixiUpdate {
  const a = new Sprite(glowTexture(256, "255,120,40"));
  const b = new Sprite(glowTexture(256, "215,25,42"));
  [a, b].forEach((s) => {
    s.anchor.set(0.5);
    s.blendMode = "add";
    k.layer.addChild(s);
  });
  return (f) => {
    const t = prog(f, e.at - 8, 24);
    const on = t > 0 && t < 1;
    a.visible = b.visible = on;
    if (!on) return;
    const s = Math.sin(Math.PI * t);
    // Por los bordes del cuadro: nunca sobre el centro, donde está el texto.
    a.position.set(-160 + (k.W + 320) * t, k.H * 0.04);
    b.position.set(k.W + 160 - (k.W + 320) * t, k.H * 0.97);
    a.scale.set(10, 4);
    b.scale.set(10, 4);
    a.alpha = 0.6 * s * (e.intensity ?? 1);
    b.alpha = 0.5 * s * (e.intensity ?? 1);
  };
}

// Destello blanco breve (decae en 6 cuadros, sin estrobo).
function flash(k: K, e: KineticEvent): PixiUpdate {
  const s = new Sprite(Texture.WHITE);
  s.width = k.W;
  s.height = k.H;
  s.blendMode = "add";
  k.layer.addChild(s);
  return (f) => {
    const d = f - e.at;
    s.visible = d >= 0 && d < 7;
    s.alpha = s.visible ? 0.45 * (e.intensity ?? 1) * Math.exp(-d / 2) : 0;
  };
}

// Líneas de velocidad radiales desde el centro.
function speed(k: K, e: KineticEvent): PixiUpdate {
  const g = new Graphics();
  g.blendMode = "add";
  k.layer.addChild(g);
  const n = 70;
  const dur = e.dur ?? 20;
  const cx = e.x ?? k.W / 2;
  const cy = e.y ?? k.H * 0.45;
  return (f) => {
    const t = prog(f, e.at, dur);
    g.clear();
    if (t <= 0 || t >= 1) return;
    const fade = Math.sin(Math.PI * t);
    for (let i = 0; i < n; i++) {
      const ang = hash(i, k.seed + 3) * Math.PI * 2;
      const r0 = 260 + 500 * hash(i + 9, k.seed + 3) + 900 * t;
      const len = 120 + 380 * hash(i + 4, k.seed + 3);
      const c = Math.cos(ang);
      const s = Math.sin(ang);
      g.moveTo(cx + c * r0, cy + s * r0).lineTo(cx + c * (r0 + len), cy + s * (r0 + len));
    }
    g.stroke({ width: 4, color: 0xffffff, alpha: 0.5 * fade });
  };
}

// Onda de choque: dos anillos que se expanden desde el dato.
function shock(k: K, e: KineticEvent): PixiUpdate {
  const g = new Graphics();
  g.blendMode = "add";
  k.layer.addChild(g);
  const col = hex(e.color, k.accent);
  const cx = e.x ?? k.W / 2;
  const cy = e.y ?? k.H * 0.4;
  return (f) => {
    g.clear();
    for (let r = 0; r < 2; r++) {
      const t = prog(f, e.at + r * 5, 22);
      if (t <= 0 || t >= 1) continue;
      const rad = 60 + 620 * ease(t);
      g.circle(cx, cy, rad).stroke({ width: 18 * (1 - t) + 2, color: r ? 0xffffff : col, alpha: (1 - t) * 0.9 });
    }
  };
}

// Estallido de chispas con gravedad.
function burst(k: K, e: KineticEvent): PixiUpdate {
  const tex = glowTexture(48, "255,255,255");
  const col = hex(e.color, k.accent);
  const n = 46;
  const cx = e.x ?? k.W / 2;
  const cy = e.y ?? k.H * 0.4;
  const ps = Array.from({ length: n }, (_, i) => {
    const s = new Sprite(tex);
    s.anchor.set(0.5);
    s.blendMode = "add";
    s.tint = i % 3 === 0 ? 0xffffff : col;
    k.layer.addChild(s);
    return s;
  });
  return (f) => {
    const d = f - e.at;
    ps.forEach((s, i) => {
      s.visible = d >= 0 && d < 30;
      if (!s.visible) return;
      const ang = hash(i, k.seed + e.at) * Math.PI * 2;
      const v = 14 + 26 * hash(i + 50, k.seed + e.at);
      s.x = cx + Math.cos(ang) * v * d;
      s.y = cy + Math.sin(ang) * v * d + 0.9 * d * d;
      s.scale.set((0.5 + hash(i + 7, k.seed) * 0.9) * (1 - d / 30));
      s.alpha = 1 - d / 30;
    });
  };
}

// Haz de escaneo horizontal (lectura de datos).
function scan(k: K, e: KineticEvent): PixiUpdate {
  const beam = new Sprite(gradientTexture([[0, "rgba(255,255,255,0)"], [0.5, "rgba(255,255,255,0.85)"], [1, "rgba(255,255,255,0)"]], 4, 128));
  beam.width = k.W;
  beam.height = 90;
  beam.anchor.set(0, 0.5);
  beam.blendMode = "add";
  beam.tint = k.accent;
  const line = new Graphics();
  line.blendMode = "add";
  k.layer.addChild(beam, line);
  return (f) => {
    const t = prog(f, e.at, e.dur ?? 26);
    const on = t > 0 && t < 1;
    beam.visible = on;
    line.clear();
    if (!on) return;
    const y = 300 + (k.H - 700) * easeInOut(t);
    beam.y = y;
    beam.alpha = 0.55 * Math.sin(Math.PI * t);
    line.moveTo(0, y).lineTo(k.W, y).stroke({ width: 3, color: 0xffffff, alpha: 0.8 * Math.sin(Math.PI * t) });
  };
}

// Barras de "zoom" desenfocadas en los bordes (sensación de velocidad en el corte).
function streaks(k: K, e: KineticEvent): PixiUpdate {
  const g = new Graphics();
  g.filters = [new BlurFilter({ strengthX: 30, strengthY: 0, quality: 3 })];
  g.blendMode = "add";
  k.layer.addChild(g);
  return (f) => {
    const t = prog(f, e.at - 4, 14);
    g.clear();
    if (t <= 0 || t >= 1) return;
    for (let i = 0; i < 16; i++) {
      const y = hash(i, k.seed + e.at) * k.H;
      const w = 200 + 600 * hash(i + 3, k.seed + e.at);
      const x = -w + (k.W + 2 * w) * ((t * (1.2 + hash(i + 8, k.seed)) + hash(i + 1, k.seed)) % 1);
      g.rect(x, y, w, 6 + 10 * hash(i + 5, k.seed)).fill({ color: i % 4 === 0 ? k.accent : 0xffffff, alpha: 0.5 * Math.sin(Math.PI * t) });
    }
  };
}

export function buildKinetic(opts: { events: KineticEvent[]; seed: number; accent: string }): (app: Application) => PixiUpdate {
  return (app) => {
    const k: K = { W: app.screen.width, H: app.screen.height, seed: opts.seed, accent: hex(opts.accent, 0xd7192a), layer: new Container() };
    app.stage.addChild(k.layer);
    const make: Record<string, (k: K, e: KineticEvent) => PixiUpdate> = { slabs, leak, flash, speed, shock, burst, scan, streaks };
    const ups = opts.events.filter((e) => make[e.type]).map((e) => make[e.type](k, e));
    return (f) => ups.forEach((u) => u(f));
  };
}

// Cámara global: golpe de zoom en palabras clave y sacudida en impactos.
export function cameraKick(events: KineticEvent[], f: number): { scale: number; x: number; y: number; rot: number } {
  let scale = 1;
  let x = 0;
  let y = 0;
  let rot = 0;
  for (const e of events) {
    const d = f - e.at;
    if (d < -2 || d > 24) continue;
    if (e.type === "punch") {
      const a = d < 0 ? ease((d + 2) / 2) : Math.exp(-d / 6);
      scale += 0.055 * (e.intensity ?? 1) * a;
      rot += (hash(e.at, 5) > 0.5 ? 1 : -1) * 0.006 * a;
    } else if (e.type === "shake" && d >= 0) {
      const a = (e.intensity ?? 1) * Math.exp(-d / 5);
      x += 16 * a * Math.sin(d * 2.7 + e.at);
      y += 12 * a * Math.cos(d * 3.1 + e.at);
    }
  }
  return { scale, x, y, rot };
}
