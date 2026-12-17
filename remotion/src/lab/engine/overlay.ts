// Capa PixiJS de componentes narrativos (motion-lab/3): stickers 3D, carteles,
// etiquetas de precio, reloj de franja horaria y libreta "Tomá nota".
//
// Todo lo dicta el plan; acá sólo se dibuja, en función pura del frame.
import { Application, BlurFilter, ColorMatrixFilter, Container, Graphics, Sprite, Text, Texture } from "pixi.js";
import type { GraphicT, SceneT } from "../schema";
import { clamp01, ease, easeInOut, hash, prog } from "../rand";
import { SANS } from "../theme";
import type { PixiUpdate } from "./PixiStage";
import { PIXI_GRAPHICS as PG1, loadCondensed } from "./pgraphics";
import { PIXI_GRAPHICS2 } from "./pgraphics2";

const PIXI_GRAPHICS = { ...PG1, ...PIXI_GRAPHICS2 };

const hex = (c: string) => parseInt(c.replace("#", ""), 16);

// Rebote con resorte (sobrepasa y se asienta): entrada de stickers y carteles.
function spring(t: number): number {
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  return 1 - Math.exp(-6 * t) * Math.cos(10 * t);
}

type O = { W: number; H: number; seed: number; accent: number; second: number; layer: Container; tex: Record<string, Texture> };

// Sticker: emoji 3D con borde blanco (8 copias desplazadas), sombra, rebote y flotación.
function sticker(o: O, g: GraphicT): PixiUpdate {
  const d = g.data as { file: string; at: number; slot: string; k?: number };
  const t = o.tex[d.file];
  const root = new Container();
  const size = d.slot === "side-right" ? 230 : 250;
  const sc = size / 256;
  const shadow = new Sprite(t);
  shadow.anchor.set(0.5);
  shadow.tint = 0x000000;
  shadow.alpha = 0.35;
  shadow.filters = [new BlurFilter({ strength: 10 })];
  shadow.position.set(10, 22);
  root.addChild(shadow);
  // Silueta blanca (borde de sticker): matriz de color que lleva todo a blanco conservando el alfa.
  const toWhite = new ColorMatrixFilter();
  toWhite.matrix = [0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0];
  const outline = new Container();
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const s = new Sprite(t);
    s.anchor.set(0.5);
    s.position.set((Math.cos(a) * 9) / sc, (Math.sin(a) * 9) / sc);
    outline.addChild(s);
  }
  outline.filters = [toWhite];
  root.addChild(outline);
  const face = new Sprite(t);
  face.anchor.set(0.5);
  root.addChild(face);
  root.scale.set(0);
  o.layer.addChild(root);
  const pos: Record<string, [number, number]> = {
    "top-right": [o.W - 200, 380],
    "top-left": [200, 470],
    "side-right": [o.W - 170, 380 + (d.k ?? 0) * 260],
    "low-right": [o.W - 190, 1150 - (d.k ?? 0) * 40],
    "low-left": [190, 1120],
  };
  const [x, y] = pos[d.slot] ?? pos["top-right"];
  const side = d.slot === "top-left" ? -1 : 1;
  return (f) => {
    const k = spring(clamp01((f - d.at) / 22));
    const out = 1 - ease(prog(f, g.to - 8, 8));
    root.visible = f >= d.at;
    root.scale.set(sc * k * out);
    root.position.set(x, y + Math.sin((f - d.at) / 14 + hash(d.at, o.seed) * 6) * 10);
    root.rotation = side * (0.12 * Math.sin((f - d.at) / 22) - 0.25 * (1 - k));
  };
}

// Cartel narrativo: caja con canto (2.5D), rótulo y valor grandes, golpe de entrada.
function cartel(o: O, g: GraphicT): PixiUpdate {
  const d = g.data as { kicker?: string; value: string; lines?: string[]; at: number; y: number; file?: string };
  const lines = d.lines && d.lines.length ? d.lines : [d.value];
  const root = new Container();
  const w = 900;
  // Tamaño que entra en la caja: ~0,62 em por carácter en la tipografía display.
  const big = Math.min(110, Math.floor((w - 90) / (Math.max(...lines.map((l) => l.length), 6) * 0.68)));
  const h = 70 + lines.length * (big + 18) + (d.kicker ? 44 : 0);
  const depth = new Graphics().roundRect(14, 18, w, h, 18).fill(0x000000).roundRect(8, 10, w, h, 18).fill(o.accent);
  depth.alpha = 0.9;
  const box = new Graphics().roundRect(0, 0, w, h, 18).fill(0xffffff);
  root.addChild(depth, box);
  let ty = 34;
  if (d.kicker) {
    const k = new Text({ text: d.kicker, style: { fontFamily: SANS, fontWeight: "700", fontSize: 30, fill: o.accent, letterSpacing: 2 } });
    k.position.set(40, ty);
    root.addChild(k);
    ty += 44;
  }
  const texts = lines.map((l, i) => {
    const tx = new Text({ text: l, style: { fontFamily: SANS, fontWeight: "900", fontSize: big, fill: 0x111318 } });
    tx.position.set(40, ty + i * (big + 18));
    root.addChild(tx);
    return tx;
  });
  let icon: Sprite | null = null;
  if (d.file && o.tex[d.file]) {
    icon = new Sprite(o.tex[d.file]);
    icon.anchor.set(0.5);
    icon.scale.set(0.62);
    icon.position.set(w - 70, -20);
    root.addChild(icon);
  }
  root.pivot.set(w / 2, h / 2);
  o.layer.addChild(root);
  return (f) => {
    const k = spring(clamp01((f - d.at) / 20));
    root.visible = f >= d.at;
    root.position.set(o.W / 2, d.y + h / 2);
    root.scale.set(0.6 + 0.4 * k);
    root.alpha = Math.min(1, k * 1.5) * (1 - prog(f, g.to - 6, 6));
    root.rotation = -0.035 + 0.03 * (1 - k);
    texts.forEach((tx, i) => (tx.alpha = ease(prog(f, d.at + 6 + i * 8, 8))));
    if (icon) icon.rotation = 0.2 * Math.sin((f - d.at) / 10);
  };
}

// Etiquetas de precio colgantes: dos montos distintos, cada uno con su rótulo.
function tags(o: O, g: GraphicT): PixiUpdate {
  const d = g.data as { rows: { label: string; text: string }[]; at: number };
  const rope = new Graphics();
  o.layer.addChild(rope);
  const items = d.rows.map((r, i) => {
    const c = new Container();
    const w = 760;
    const h = 300;
    const col = i === d.rows.length - 1 ? o.accent : o.second;
    const shape = new Graphics()
      .poly([0, 60, 60, 0, w, 0, w, h, 60, h, 0, h - 60])
      .fill(col)
      .circle(52, h / 2, 16)
      .fill(0x0b0d12);
    const lab = new Text({ text: r.label.toUpperCase(), style: { fontFamily: SANS, fontWeight: "800", fontSize: 40, fill: 0x111318, wordWrap: true, wordWrapWidth: w - 140 } });
    lab.position.set(96, 40);
    const val = new Text({ text: r.text, style: { fontFamily: SANS, fontWeight: "900", fontSize: Math.min(120, Math.floor((w - 140) / (Math.max(5, r.text.length) * 0.6))), fill: 0x111318 } });
    val.position.set(96, 150);
    c.addChild(shape, lab, val);
    c.pivot.set(52, h / 2);
    o.layer.addChild(c);
    return { c, i };
  });
  return (f) => {
    rope.clear();
    items.forEach(({ c, i }) => {
      const t0 = d.at + i * 14;
      const k = spring(clamp01((f - t0) / 24));
      const ax = 130 + i * 50;
      const ay = 500 + i * 360;
      c.visible = f >= t0;
      // Péndulo amortiguado: cuelga del clavo y se balancea al llegar.
      const swing = 0.5 * Math.exp(-(f - t0) / 18) * Math.cos((f - t0) / 4) + 0.03 * Math.sin(f / 20 + i);
      c.position.set(ax, ay - 400 * (1 - k));
      c.rotation = -0.06 + 0.4 * swing * (c.visible ? 1 : 0);
      if (c.visible) rope.moveTo(ax, 300).lineTo(ax, ay - 400 * (1 - k)).stroke({ width: 4, color: 0xffffff, alpha: 0.7 });
    });
  };
}

// Reloj de franja: agujas que recorren de la hora inicial a la final y sector pintado,
// más una barra de 24 h con el tramo marcado y "08:00 → 18:00".
function clockrange(o: O, g: GraphicT): PixiUpdate {
  const d = g.data as { from: number; to: number; at: number; label?: string };
  const cx = o.W / 2;
  const cy = 680;
  const R = 270;
  const face = new Graphics();
  const sector = new Graphics();
  const hands = new Graphics();
  const bar = new Graphics();
  const pad = (n: number) => `${String(n).padStart(2, "0")}:00`;
  const lbl = new Text({ text: `${pad(d.from)}  →  ${pad(d.to)}`, style: { fontFamily: SANS, fontWeight: "900", fontSize: 92, fill: 0xffffff } });
  lbl.anchor.set(0.5, 0);
  lbl.position.set(cx, cy + R + 60);
  const sub = new Text({ text: (d.label || "HORARIO").toUpperCase(), style: { fontFamily: SANS, fontWeight: "700", fontSize: 30, fill: o.second, letterSpacing: 3 } });
  sub.anchor.set(0.5, 0);
  sub.position.set(cx, cy + R + 170);
  o.layer.addChild(face, sector, hands, bar, lbl, sub);
  face.circle(cx, cy, R + 18).fill({ color: 0x000000, alpha: 0.35 }).circle(cx, cy, R).fill(0xffffff).circle(cx, cy, R).stroke({ width: 14, color: o.accent });
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
    face.moveTo(cx + Math.cos(a) * (R - 18), cy + Math.sin(a) * (R - 18)).lineTo(cx + Math.cos(a) * (R - (i % 3 ? 40 : 60)), cy + Math.sin(a) * (R - (i % 3 ? 40 : 60)));
  }
  face.stroke({ width: 8, color: 0x111318 });
  const ang = (h: number) => ((h % 12) / 12) * Math.PI * 2 - Math.PI / 2;
  return (f) => {
    const k = easeInOut(prog(f, d.at + 8, 40));
    const enter = spring(clamp01((f - d.at) / 18));
    [face, sector, hands].forEach((x) => {
      x.pivot.set(cx, cy);
      x.position.set(cx, cy);
      x.scale.set(enter);
    });
    const hNow = d.from + (d.to - d.from) * k;
    const a0 = ang(d.from);
    const span = ((d.to - d.from) / 12) * Math.PI * 2 * k;
    sector.clear();
    // Más de 12 h: el sector da la vuelta y se superpone en otro tono.
    sector.moveTo(cx, cy).arc(cx, cy, R - 70, a0, a0 + Math.min(span, Math.PI * 2)).lineTo(cx, cy).fill({ color: o.accent, alpha: 0.55 });
    if (span > Math.PI * 2) sector.moveTo(cx, cy).arc(cx, cy, R - 120, a0, a0 + span - Math.PI * 2).lineTo(cx, cy).fill({ color: o.accent, alpha: 0.9 });
    hands.clear();
    const ah = ang(hNow);
    const am = ((hNow % 1) * Math.PI * 2) - Math.PI / 2;
    hands.moveTo(cx, cy).lineTo(cx + Math.cos(ah) * (R - 120), cy + Math.sin(ah) * (R - 120)).stroke({ width: 22, color: 0x111318, cap: "round" });
    hands.moveTo(cx, cy).lineTo(cx + Math.cos(am) * (R - 50), cy + Math.sin(am) * (R - 50)).stroke({ width: 10, color: 0x111318, cap: "round" });
    hands.circle(cx, cy, 20).fill(o.accent);
    // Barra de 24 h: dónde cae la franja en el día.
    bar.clear();
    const bx = 120;
    const bw = o.W - 240;
    const by = cy - R - 120;
    bar.roundRect(bx, by, bw, 26, 13).fill({ color: 0xffffff, alpha: 0.18 });
    bar.roundRect(bx + (bw * d.from) / 24, by, ((bw * (d.to - d.from)) / 24) * k, 26, 13).fill(o.accent);
    [0, 6, 12, 18, 24].forEach((h) => bar.rect(bx + (bw * h) / 24 - 2, by + 34, 4, 16).fill({ color: 0xffffff, alpha: 0.6 }));
    bar.alpha = ease(prog(f, d.at + 4, 12));
    lbl.alpha = ease(prog(f, d.at + 20, 12));
    sub.alpha = ease(prog(f, d.at + 28, 12));
  };
}

// "Tomá nota": libreta (📝) y mano que escribe (✍️) trazando renglones.
function closer(o: O, g: GraphicT): PixiUpdate {
  const d = g.data as { at: number; label: string; files: string[]; y?: number };
  const pad = new Sprite(o.tex[d.files[0]]);
  pad.anchor.set(0.5);
  const hand = d.files[1] ? new Sprite(o.tex[d.files[1]]) : null;
  if (hand) hand.anchor.set(0.2, 0.9);
  const ink = new Graphics();
  const lbl = new Text({ text: d.label, style: { fontFamily: SANS, fontWeight: "900", fontSize: 64, fill: 0xffffff, stroke: { color: 0x000000, width: 8 } } });
  lbl.anchor.set(0.5, 0);
  o.layer.addChild(pad, ink, ...(hand ? [hand] : []), lbl);
  const cx = o.W / 2 + 160;
  const cy = d.y ?? 1180;
  return (f) => {
    const k = spring(clamp01((f - d.at) / 18));
    const vis = f >= d.at;
    pad.visible = lbl.visible = ink.visible = vis;
    if (hand) hand.visible = vis;
    pad.position.set(cx, cy);
    pad.scale.set(1.25 * k);
    pad.rotation = -0.12 + 0.05 * Math.sin(f / 15);
    lbl.position.set(cx, cy + 170);
    lbl.scale.set(k);
    // Renglones que se escriben: la mano sigue la punta de la línea.
    ink.clear();
    const w = clamp01((f - d.at - 6) / 26);
    let tip: [number, number] = [cx - 70, cy - 40];
    for (let r = 0; r < 3; r++) {
      const lw = clamp01(w * 3 - r);
      if (lw <= 0) break;
      const y0 = cy - 40 + r * 34;
      ink.moveTo(cx - 70, y0);
      for (let s = 0; s <= 10 * lw; s++) ink.lineTo(cx - 70 + s * 12, y0 + Math.sin(s * 1.7 + r) * 4);
      tip = [cx - 70 + 120 * lw, y0];
    }
    ink.stroke({ width: 5, color: 0x1e3a8a, alpha: 0.9 });
    if (hand) {
      hand.position.set(tip[0], tip[1]);
      hand.scale.set(0.9 * k);
      hand.rotation = 0.1 * Math.sin(f / 3);
    }
  };
}

const MAKERS: Record<string, (o: O, g: GraphicT) => PixiUpdate> = { sticker, cartel, tags, clockrange, closer };
// Todo lo que se dibuja en PixiJS: componentes narrativos + la antigua capa DOM/SVG.
export const OVERLAY_TYPES = [...Object.keys(MAKERS), ...Object.keys(PIXI_GRAPHICS)];

function filesOf(v: unknown, out: Set<string>): void {
  if (typeof v === "string") {
    if (v.startsWith("lab/_emoji/")) out.add(v);
  } else if (Array.isArray(v)) v.forEach((x) => filesOf(x, out));
  else if (v && typeof v === "object") Object.values(v).forEach((x) => filesOf(x, out));
}

export function overlayFiles(scene: SceneT, photos: string[] = []): string[] {
  const out = new Set<string>();
  scene.graphics.forEach((g) => {
    if (!OVERLAY_TYPES.includes(g.type)) return;
    filesOf(g.data, out);
    if (g.type === "cta") {
      photos.slice(0, 3).forEach((p) => out.add(p));
      out.add("logo.png");
    }
  });
  return [...out];
}

// Zoom lento de las escenas de datos (antes era un transform CSS sobre la capa DOM).
const ZOOM_LAYOUTS = ["datahero", "glass", "steps"];

export function buildOverlay(opts: {
  scene: SceneT;
  seed: number;
  accent: string;
  second: string;
  photos?: string[];
  anchorAt?: ((f: number) => { x: number; y: number } | null) | null;
}): (app: Application, tex: Record<string, Texture>) => Promise<PixiUpdate> {
  return async (app, tex) => {
    await loadCondensed();
    const W = app.screen.width;
    const H = app.screen.height;
    const zoom = new Container();
    const top = new Container();
    app.stage.addChild(zoom, top);
    const ups = opts.scene.graphics
      .filter((g) => OVERLAY_TYPES.includes(g.type))
      .map((g) => {
        const layer = new Container();
        const legacy = !!PIXI_GRAPHICS[g.type];
        (legacy ? zoom : top).addChild(layer);
        const up = legacy
          ? PIXI_GRAPHICS[g.type]({ W, H, accent: hex(opts.accent), second: hex(opts.second), layer, tex, anchorAt: opts.anchorAt ?? null, photos: opts.photos ?? [] }, g)
          : MAKERS[g.type]({ W, H, seed: opts.seed, accent: hex(opts.accent), second: hex(opts.second), layer, tex }, g);
        return (f: number) => {
          layer.visible = f >= g.from - 1 && f <= g.to + 1;
          if (layer.visible) up(f);
        };
      });
    const dur = opts.scene.dur;
    return (f) => {
      if (ZOOM_LAYOUTS.includes(opts.scene.layout)) {
        const p = Math.min(1, f / dur);
        zoom.pivot.set(W / 2, H / 2);
        zoom.position.set(W / 2, H / 2 - 14 * p);
        zoom.scale.set(1 + 0.035 * p);
      }
      ups.forEach((u) => u(f));
    };
  };
}
