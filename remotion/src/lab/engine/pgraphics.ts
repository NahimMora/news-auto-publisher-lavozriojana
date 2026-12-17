// Componentes semánticos en PixiJS (motion-lab/4): reemplazan a la capa DOM/SVG
// de graphics.tsx. Mismos datos del plan, mismos tiempos y posiciones, pero
// dibujados en WebGL: íconos 3D (Fluent Emoji) en vez de trazos SVG, cifras
// con relieve y brillo, sombras reales y máscaras de revelado.
//
// Regla: función pura del frame. Ningún componente inventa valores; el texto
// sólo cambia mientras una cifra cuenta hasta su valor exacto.
import { BlurFilter, Container, Graphics, Sprite, Text, Texture, type TextStyleFontWeight, type TextStyleOptions } from "pixi.js";
import { staticFile } from "remotion";
import type { GraphicT } from "../schema";
import { ease, easeInOut, prog } from "../rand";
import { MONO, SAFE, SANS, SERIF } from "../theme";
import type { PixiUpdate } from "./PixiStage";

export type PO = {
  W: number;
  H: number;
  accent: number;
  second: number;
  layer: Container;
  tex: Record<string, Texture>;
  anchorAt: ((f: number) => { x: number; y: number } | null) | null;
  photos: string[];
};

export const INK = 0x0a0e14;
export const BONE = 0xf3efe6;
export const WHITE = 0xffffff;
const RED_DEEP = 0x9e0f1c;
export const AMBER = 0xffc400;
export const SW = SAFE.right - SAFE.left;

// Archivo con el eje de ancho fijo en 75 %: Pixi no expone font-stretch, así
// que se registra una cara propia limitada a ese ancho (mismo archivo local).
export const COND = "LVR Archivo Cond";
let condReady: Promise<void> | null = null;
export function loadCondensed(): Promise<void> {
  if (!condReady) {
    condReady = (async () => {
      if (typeof document === "undefined" || typeof FontFace === "undefined") return;
      const face = new FontFace(COND, `url(${staticFile("fonts/Archivo[wdth,wght].ttf")})`, { weight: "1 999", stretch: "75%" });
      (document.fonts as FontFaceSet).add(await face.load());
    })();
  }
  return condReady;
}

export type TK = "display" | "serif" | "mono" | "sans";
export function txt(s: string, size: number, kind: TK, color = WHITE, opts: { wrap?: number; align?: "left" | "center" | "right"; weight?: string; shadow?: boolean } = {}): Text {
  const base: Record<TK, Partial<TextStyleOptions>> = {
    display: { fontFamily: COND, fontWeight: "900" as TextStyleFontWeight, lineHeight: size * 0.92, letterSpacing: -size * 0.01 },
    serif: { fontFamily: SERIF, fontWeight: "400", fontStyle: "italic", lineHeight: size * 1.12 },
    mono: { fontFamily: MONO, fontWeight: "700", letterSpacing: size * 0.06, lineHeight: size * 1.3 },
    sans: { fontFamily: SANS, fontWeight: (opts.weight ?? "800") as TextStyleFontWeight, lineHeight: size * 1.1 },
  };
  const t = new Text({
    text: kind === "display" || kind === "mono" ? s.toUpperCase() : s,
    style: {
      ...base[kind],
      fontSize: size,
      fill: color,
      align: opts.align ?? "left",
      ...(opts.wrap ? { wordWrap: true, wordWrapWidth: opts.wrap } : {}),
      ...(opts.shadow ? { dropShadow: { color: 0x000000, alpha: 0.55, blur: 18, distance: 6, angle: Math.PI / 2 } } : {}),
    },
  });
  return t;
}

// Emoji 3D con sombra suave; si el archivo no está, un punto del color de acento.
export function emoji(o: PO, file: string | undefined, size: number): Container {
  const c = new Container();
  const t = file ? o.tex[file] : undefined;
  if (!t) {
    c.addChild(new Graphics().circle(0, 0, size * 0.32).fill(o.accent));
    return c;
  }
  const sh = new Sprite(t);
  sh.anchor.set(0.5);
  sh.tint = 0x000000;
  sh.alpha = 0.3;
  sh.position.set(size * 0.03, size * 0.07);
  sh.filters = [new BlurFilter({ strength: 6 })];
  const face = new Sprite(t);
  face.anchor.set(0.5);
  c.addChild(sh, face);
  c.scale.set(size / 256);
  return c;
}

export function spring(t: number): number {
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  return 1 - Math.exp(-6 * t) * Math.cos(10 * t);
}

// Recorte rectangular animable (equivalente a clip-path: inset()).
export function clipper(target: Container): (x: number, y: number, w: number, h: number) => void {
  const m = new Graphics();
  target.parent?.addChild(m);
  target.mask = m;
  return (x, y, w, h) => {
    m.clear();
    m.rect(x, y, Math.max(0.01, w), Math.max(0.01, h)).fill(WHITE);
  };
}

export function glowOf(t: Text, color: number, strength = 26): Text {
  const g = new Text({ text: t.text, style: t.style.clone() });
  g.style.fill = color;
  g.filters = [new BlurFilter({ strength })];
  g.anchor.copyFrom(t.anchor);
  return g;
}

export const fmt = (n: number, dec: number) => n.toLocaleString("es-AR", { minimumFractionDigits: dec, maximumFractionDigits: dec });
export const D = <T>(g: GraphicT) => g.data as unknown as T;

// ── Contador: cifra con relieve (2.5D) y brillo, valor final exacto ──────
function counter(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; decimals?: number; at?: number; y?: number; label?: string; prefix?: string; suffix?: string }>(g);
  const value = Number(d.value);
  const dec = Number(d.decimals ?? 0);
  const at = d.at ?? 0;
  const y = d.y ?? 640;
  const final = `${d.prefix ?? ""}${fmt(value, dec)}${d.suffix ?? ""}`;
  const size = Math.min(260, Math.floor(1650 / Math.max(4, final.length)));
  const face = txt(final, size, "display");
  face.anchor.set(0.5, 0);
  const depth = txt(final, size, "display", (o.accent & 0xfefefe) >> 1);
  depth.anchor.set(0.5, 0);
  const glow = glowOf(face, o.accent);
  glow.alpha = 0.75;
  const bar = new Graphics();
  const label = txt(d.label ?? "", 58, "serif", BONE, { wrap: SW, align: "center" });
  label.anchor.set(0.5, 0);
  o.layer.addChild(glow, depth, face, bar, label);
  let last = "";
  return (f) => {
    const k = easeInOut(prog(f, at, 24));
    const shown = k >= 1 ? final : `${d.prefix ?? ""}${fmt(value * k, dec ? 1 : 0)}${d.suffix ?? ""}`;
    if (shown !== last) {
      face.text = depth.text = glow.text = shown;
      last = shown;
    }
    const pop = 1 + 0.08 * (1 - ease(prog(f, at + 24, 8))) * (k >= 1 ? 1 : 0);
    [face, glow].forEach((t) => {
      t.position.set(o.W / 2, y);
      t.scale.set(pop);
    });
    depth.position.set(o.W / 2 + 8, y + 10);
    depth.scale.set(pop);
    const bw = SW * 0.7 * ease(prog(f, at + 18, 10));
    bar.clear().rect(o.W / 2 - bw / 2, y + size * 0.95 + 14, bw, 10).fill(o.accent);
    const lk = ease(prog(f, at + 14, 10));
    label.alpha = lk;
    label.position.set(o.W / 2, y + size * 0.95 + 42 + (1 - lk) * 16);
  };
}

// ── Porcentaje en anillo con chispa en la punta ──────────────────────────
function ring(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; at?: number; label?: string }>(g);
  const v = Math.min(100, Number(d.value));
  const at = d.at ?? 0;
  const cx = o.W / 2;
  const cy = 810;
  const R = 280;
  const arc = new Graphics();
  const spark = new Graphics().circle(0, 0, 30).fill({ color: WHITE, alpha: 0.9 });
  spark.filters = [new BlurFilter({ strength: 12 })];
  const num = txt("0%", 170, "display");
  num.anchor.set(0.5);
  num.position.set(cx, cy);
  const label = txt(d.label ?? "", 56, "serif", BONE, { wrap: 820, align: "center" });
  label.anchor.set(0.5, 0);
  label.position.set(cx, cy + R + 60);
  o.layer.addChild(arc, spark, num, label);
  let last = "";
  return (f) => {
    const k = easeInOut(prog(f, at, 26));
    const a0 = -Math.PI / 2;
    const a1 = a0 + Math.PI * 2 * (v / 100) * k;
    arc.clear().circle(cx, cy, R).stroke({ width: 46, color: WHITE, alpha: 0.16 });
    if (k > 0.002) arc.moveTo(cx + Math.cos(a0) * R, cy + Math.sin(a0) * R).arc(cx, cy, R, a0, a1).stroke({ width: 46, color: o.accent, cap: "round" });
    spark.position.set(cx + Math.cos(a1) * R, cy + Math.sin(a1) * R);
    spark.alpha = k > 0 && k < 1 ? 1 : 0.35;
    const s = `${fmt(k >= 1 ? Number(d.value) : Number(d.value) * k, Number(d.value) % 1 ? 1 : 0)}%`;
    if (s !== last) num.text = last = s;
    label.alpha = ease(prog(f, at + 16, 10));
  };
}

// ── Termómetro: mercurio que sube hasta el valor exacto ──────────────────
function thermometer(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; at?: number; label?: string }>(g);
  const value = Number(d.value);
  const at = d.at ?? 0;
  const ox = SAFE.left + 10;
  const oy = 430;
  const lo = -10;
  const hi = 50;
  const tubeH = 620;
  const level = (Math.min(hi, Math.max(lo, value)) - lo) / (hi - lo);
  const hot = value >= 30 ? 0xd7192a : o.accent;
  const glass = new Graphics()
    .roundRect(ox + 100, oy + 40, 80, tubeH, 40)
    .fill({ color: WHITE, alpha: 0.14 })
    .stroke({ width: 5, color: WHITE })
    .circle(ox + 140, oy + 40 + tubeH + 60, 84)
    .fill({ color: WHITE, alpha: 0.14 })
    .stroke({ width: 5, color: WHITE })
    .circle(ox + 140, oy + 40 + tubeH + 60, 64)
    .fill(hot);
  for (let i = 0; i <= 12; i++) {
    const yy = oy + 40 + tubeH - (i / 12) * tubeH;
    glass.moveTo(ox + (i % 2 ? 196 : 190), yy).lineTo(ox + 226, yy).stroke({ width: i % 2 ? 2 : 4, color: WHITE, alpha: 0.8 });
  }
  const merc = new Graphics();
  const shine = new Graphics();
  const ticks = [0, 20, 40].map((v) => {
    const t = txt(`${v}°`, 26, "mono", WHITE);
    t.alpha = 0.8;
    t.position.set(ox + 236, oy + 40 + tubeH - ((v - lo) / (hi - lo)) * tubeH - 16);
    return t;
  });
  const num = txt("0°", 300, "display");
  const glow = glowOf(num, hot, 30);
  const label = txt(d.label ?? "", 32, "mono", BONE, { wrap: 520 });
  o.layer.addChild(glass, merc, shine, ...ticks, glow, num, label);
  let last = "";
  return (f) => {
    const k = easeInOut(prog(f, at, 26));
    const top = oy + 40 + tubeH * (1 - level * k);
    merc.clear().roundRect(ox + 118, top, 44, tubeH * level * k + 30, 22).fill(hot);
    shine.clear().roundRect(ox + 126, top + 10, 10, Math.max(0, tubeH * level * k - 10), 5).fill({ color: WHITE, alpha: 0.35 });
    const s = `${Math.round(value * k)}°`;
    if (s !== last) num.text = glow.text = last = s;
    num.position.set(ox + 300, top - 120);
    glow.position.copyFrom(num.position);
    label.position.set(ox + 300, top - 120 + 290);
  };
}

// ── Calendario: hoja que cae y se da vuelta, con anillas ─────────────────
function calendar(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ at?: number; month?: string; day?: string | number; weekday?: string }>(g);
  const at = d.at ?? 0;
  const w = 600;
  const headH = 100;
  const bodyH = 430;
  const card = new Container();
  const shadow = new Graphics().roundRect(-w / 2 + 16, 30, w, headH + bodyH, 20).fill({ color: 0x000000, alpha: 0.5 });
  shadow.filters = [new BlurFilter({ strength: 30 })];
  const head = new Graphics().roundRect(-w / 2, 0, w, headH + 20, 20).fill(o.accent);
  const month = txt(String(d.month ?? "AGENDA"), 44, "mono", WHITE);
  month.anchor.set(0.5);
  month.position.set(0, headH / 2);
  const page = new Container();
  const paper = new Graphics().roundRect(-w / 2, 0, w, bodyH, 18).fill(BONE).rect(-w / 2, 0, w, 20).fill(BONE);
  page.addChild(paper);
  const big = txt(String(d.day ?? d.weekday ?? ""), d.day ? 260 : 150, "display", INK);
  big.anchor.set(0.5);
  big.position.set(0, d.day ? bodyH * 0.42 : bodyH / 2);
  page.addChild(big);
  if (d.day) {
    const wd = txt(String(d.weekday ?? ""), 80, "display", RED_DEEP);
    wd.anchor.set(0.5);
    wd.position.set(0, bodyH * 0.8);
    page.addChild(wd);
  }
  page.position.set(0, headH);
  const rings = new Graphics();
  [-170, 170].forEach((x) => rings.roundRect(x - 14, -30, 28, 70, 14).fill(0x2a2f38).stroke({ width: 4, color: 0x9aa4ad }));
  card.addChild(shadow, head, month, page, rings);
  o.layer.addChild(card);
  return (f) => {
    const k = ease(prog(f, at, 14));
    const flip = easeInOut(prog(f, at, 12));
    card.position.set(o.W / 2, 440 + 20 + (1 - k) * -300);
    card.rotation = (((1 - k) * 8 - 3) * Math.PI) / 180;
    card.alpha = k > 0 ? 1 : 0;
    page.scale.y = Math.max(0.02, flip);
    page.skew.x = (1 - flip) * 0.25;
  };
}

// ── Reloj con la hora verdadera ──────────────────────────────────────────
function clock(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ hh: number; mm?: number; at?: number }>(g);
  const hh = Number(d.hh);
  const mm = Number(d.mm ?? 0);
  const at = d.at ?? 0;
  const cx = o.W / 2;
  const cy = 740;
  const R = 270;
  const face = new Graphics().circle(cx, cy, R + 20).fill({ color: 0x000000, alpha: 0.35 }).circle(cx, cy, R).fill({ color: INK, alpha: 0.7 }).stroke({ width: 10, color: WHITE });
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
    face.moveTo(cx + Math.cos(a) * (R - 20), cy + Math.sin(a) * (R - 20)).lineTo(cx + Math.cos(a) * (R - (i % 3 ? 50 : 70)), cy + Math.sin(a) * (R - (i % 3 ? 50 : 70))).stroke({ width: i % 3 ? 5 : 10, color: WHITE });
  }
  const hands = new Graphics();
  const lbl = txt(`${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")} H`, 150, "display");
  lbl.anchor.set(0.5, 0);
  lbl.position.set(cx, cy + R + 50);
  o.layer.addChild(face, hands, lbl);
  return (f) => {
    const k = easeInOut(prog(f, at, 24));
    const mA = ((-360 * (1 - k) + mm * 6 - 90) * Math.PI) / 180;
    const hA = ((((hh % 12) + mm / 60) * 30 * k - 90) * Math.PI) / 180;
    hands
      .clear()
      .moveTo(cx, cy)
      .lineTo(cx + Math.cos(hA) * 160, cy + Math.sin(hA) * 160)
      .stroke({ width: 18, color: WHITE, cap: "round" })
      .moveTo(cx, cy)
      .lineTo(cx + Math.cos(mA) * 220, cy + Math.sin(mA) * 220)
      .stroke({ width: 10, color: o.accent, cap: "round" })
      .circle(cx, cy, 18)
      .fill(o.accent);
    lbl.alpha = ease(prog(f, at + 20, 8));
  };
}

// ── Pasos conectados (nodos con ícono 3D) ────────────────────────────────
type Item = { text: string; at: number; icon?: string; icon_file?: string };
function steps(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ items: Item[]; top?: number }>(g);
  const items = d.items ?? [];
  const top = d.top ?? 440;
  const gap = Math.min(300, 860 / Math.max(1, items.length));
  const x0 = SAFE.left;
  const line = new Graphics();
  o.layer.addChild(line);
  const nodes = items.map((it, i) => {
    const c = new Container();
    const disc = new Graphics();
    const ic = emoji(o, it.icon_file, 96);
    c.addChild(disc, ic);
    c.position.set(x0 + 75, top + i * gap + 75);
    const t = txt(it.text, 88, "display", WHITE, { wrap: 640, shadow: true });
    t.anchor.set(0, 0.5);
    o.layer.addChild(c, t);
    return { c, disc, ic, t, it };
  });
  const firstAt = items[0]?.at ?? 0;
  const lastAt = items.length ? items[items.length - 1].at : 0;
  return (f) => {
    const lk = ease(prog(f, firstAt, Math.max(10, lastAt - firstAt + 10)));
    line.clear().rect(x0 + 71, top + 75, 8, gap * Math.max(0, items.length - 1) * lk).fill(o.accent);
    nodes.forEach(({ c, disc, ic, t, it }, i) => {
      const k = ease(prog(f, it.at - 4, 10));
      disc.clear().circle(0, 0, 75).fill(k > 0.5 ? o.accent : { color: INK, alpha: 0.7 }).stroke({ width: 5, color: WHITE });
      c.scale.set(0.7 + 0.3 * k);
      c.alpha = 0.25 + 0.75 * k;
      ic.scale.set((96 / 256) * spring(prog(f, it.at, 14)));
      t.alpha = 0.25 + 0.75 * k;
      t.position.set(x0 + 150 + 34 + (1 - k) * 60, top + i * gap + 75);
    });
  };
}

// ── Consejo: ícono 3D grande dentro de anillos que respiran ──────────────
function tip(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ at?: number; title?: string; icon_file?: string }>(g);
  const at = d.at ?? 0;
  const cx = o.W / 2;
  const cy = 680;
  const halo = new Graphics();
  const ringG = new Graphics().circle(0, 0, 160).stroke({ width: 6, color: o.accent });
  ringG.position.set(cx, cy);
  const ic = emoji(o, d.icon_file, 230);
  ic.position.set(cx, cy);
  const title = txt(d.title ?? "", 38, "mono", BONE);
  title.anchor.set(0.5, 0);
  title.position.set(cx, cy + 250);
  o.layer.addChild(halo, ringG, ic, title);
  return (f) => {
    const k = ease(prog(f, at, 12));
    halo.clear().circle(cx, cy, 210 * (0.6 + 0.4 * k + 0.04 * Math.sin(f / 7))).fill({ color: o.accent, alpha: 0.18 });
    for (let r = 0; r < 3; r++) {
      const p = ((f - at) / 45 + r / 3) % 1;
      if (f >= at) halo.circle(cx, cy, 170 + 160 * p).stroke({ width: 4, color: o.accent, alpha: 0.5 * (1 - p) });
    }
    ringG.scale.set(0.8 + 0.2 * k);
    ringG.alpha = k;
    ic.scale.set((230 / 256) * spring(prog(f, at + 2, 18)));
    ic.rotation = 0.06 * Math.sin(f / 12);
    title.alpha = k;
  };
}

// ── Cita editorial ───────────────────────────────────────────────────────
function quote(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ at?: number; text?: string; who?: string }>(g);
  const at = d.at ?? 0;
  const x = SAFE.left;
  const mark = new Text({ text: "“", style: { fontFamily: SERIF, fontWeight: "900", fontSize: 340, fill: o.accent, lineHeight: 340 * 0.6 } });
  mark.position.set(x, 400);
  const body = txt(d.text ?? "", 76, "serif", WHITE, { wrap: SW });
  body.position.set(x, 460 + 234);
  const holder = new Container();
  o.layer.addChild(mark, holder);
  holder.addChild(body);
  const clip = clipper(body);
  const who = txt(d.who ? `— ${d.who}` : "", 32, "mono", BONE);
  who.position.set(x, body.y + body.height + 28);
  o.layer.addChild(who);
  return (f) => {
    const k = ease(prog(f, at, 12));
    mark.scale.set(0.6 + 0.4 * k);
    clip(x - 10, body.y - 10, SW + 40, (body.height + 20) * k);
    who.alpha = ease(prog(f, at + 12, 10));
  };
}

// ── Cierre: fotos reales, gesto con trayectoria, logo y cuenta ───────────
function cta(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ mode?: string; line?: string; icon_file?: string }>(g);
  const mode = d.mode ?? "follow";
  const photos = o.photos.slice(0, 3).filter((p) => o.tex[p]);
  const pw = 250;
  const ph = 330;
  const total = photos.length * pw + Math.max(0, photos.length - 1) * 18;
  const cards = photos.map((p, i) => {
    const c = new Container();
    const t = o.tex[p];
    const s = new Sprite(t);
    s.anchor.set(0.5);
    s.scale.set(Math.max(pw / t.width, ph / t.height));
    const m = new Graphics().rect(-pw / 2, -ph / 2, pw, ph).fill(WHITE);
    s.mask = m;
    const frame = new Graphics().rect(-pw / 2 - 6, -ph / 2 - 6, pw + 12, ph + 12).fill(BONE);
    const sh = new Graphics().rect(-pw / 2, -ph / 2 + 20, pw, ph).fill({ color: 0x000000, alpha: 0.5 });
    sh.filters = [new BlurFilter({ strength: 20 })];
    c.addChild(sh, frame, s, m);
    c.rotation = ((i - (photos.length - 1) / 2) * 5 * Math.PI) / 180;
    o.layer.addChild(c);
    return { c, x: o.W / 2 - total / 2 + pw / 2 + i * (pw + 18) };
  });
  const path = new Graphics();
  const badge = new Container();
  const disc = new Graphics().circle(0, 0, 70).fill(o.accent);
  const ic = emoji(o, d.icon_file, 96);
  badge.addChild(disc, ic);
  const line = txt(d.line ?? "", 96, "display", WHITE, { wrap: SW, align: "center" });
  line.anchor.set(0.5, 0);
  line.position.set(o.W / 2, 1060);
  const lineBox = new Container();
  o.layer.addChild(path, badge, lineBox);
  lineBox.addChild(line);
  const clip = clipper(line);
  const sig = new Container();
  const handle = txt("@lavozriojana.ok", 50, "sans", BONE);
  const logoT = o.tex["logo.png"];
  let lw = 0;
  if (logoT) {
    const lg = new Sprite(logoT);
    lg.width = lg.height = 84;
    const lm = new Graphics().circle(42, 42, 42).fill(WHITE);
    lg.mask = lm;
    sig.addChild(lg, lm);
    lw = 84 + 18;
  }
  handle.position.set(lw, 42 - handle.height / 2);
  sig.addChild(handle);
  sig.position.set(o.W / 2 - (lw + handle.width) / 2, 1060 + line.height + 34);
  o.layer.addChild(sig);
  const quad = (t: number, px: number, py: number) => {
    const u = 1 - t;
    return [u * u * 540 + 2 * u * t * 840 + t * t * px, u * u * 1000 + 2 * u * t * 800 + t * t * py];
  };
  return (f) => {
    cards.forEach(({ c, x }, i) => {
      const pk = ease(prog(f, i * 4, 12));
      c.position.set(x, 330 + ph / 2 + (1 - pk) * 120);
      c.alpha = pk;
    });
    const k = ease(prog(f, 2, 12));
    const fly = easeInOut(prog(f, 10, 26));
    const px = 540 + Math.sin(fly * Math.PI) * 280 * (mode === "share" ? 1 : 0.2);
    const py = 980 - fly * (mode === "share" ? 430 : 120);
    path.clear();
    if (mode === "share" && fly > 0) {
      for (let s = 0; s < 24; s += 2) {
        const [ax, ay] = quad(s / 24, px, py);
        const [bx, by] = quad((s + 1) / 24, px, py);
        path.moveTo(ax, ay).lineTo(bx, by);
      }
      path.stroke({ width: 4, color: WHITE, alpha: 0.5 * fly });
    }
    badge.position.set(px, py);
    badge.scale.set(k);
    ic.rotation = 0.15 * Math.sin(f / 6);
    clip(0, 1050, o.W, (line.height + 20) * ease(prog(f, 8, 12)));
    sig.alpha = ease(prog(f, 18, 10));
  };
}

// ── Comparador antes/ahora (barras proporcionales, valores exactos) ──────
function bars(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ rows: { label: string; value: number; text: string }[]; at?: number; note?: string }>(g);
  const rows = d.rows ?? [];
  const at = d.at ?? 0;
  const max = Math.max(...rows.map((r) => r.value), 1);
  const x = SAFE.left;
  const items = rows.map((r, i) => {
    const y = 500 + i * 348;
    const last = i === rows.length - 1;
    const lab = txt(r.label, 34, "mono", BONE);
    lab.position.set(x, y);
    const bar = new Graphics();
    const val = txt(r.text, 150, "display", last ? WHITE : INK);
    val.position.set(x + 26, y + 48 + 26);
    o.layer.addChild(lab, bar, val);
    return { r, i, y, last, lab, bar, val };
  });
  const note = txt(d.note ?? "", 24, "mono", WHITE);
  note.position.set(x, 500 + rows.length * 348 - 90);
  o.layer.addChild(note);
  return (f) => {
    items.forEach(({ r, i, y, last, lab, bar, val }) => {
      const k = easeInOut(prog(f, at + i * 10, 24));
      const lk = ease(prog(f, at + i * 10 + 10, 10));
      bar
        .clear()
        .rect(x, y + 48, SW, 190)
        .fill({ color: WHITE, alpha: 0.08 })
        .rect(x, y + 48, SW * (r.value / max) * k, 190)
        .fill(last ? o.accent : BONE)
        .rect(x, y + 48, SW * (r.value / max) * k, 12)
        .fill({ color: WHITE, alpha: 0.25 });
      lab.alpha = lk;
      val.alpha = lk;
    });
    note.alpha = 0.6 * ease(prog(f, at + 30, 10));
  };
}

// ── Variación (alza/baja) ────────────────────────────────────────────────
function trend(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ dir?: string; at?: number; text?: string; label?: string; icon_file?: string }>(g);
  const down = d.dir === "down";
  const at = d.at ?? 0;
  const color = down ? 0x2ec27e : o.accent;
  const sc = 760 / 700;
  const ox = (o.W - 760) / 2;
  const oy = 440;
  const raw = down ? [60, 120, 260, 260, 420, 210, 640, 470] : [60, 470, 260, 330, 420, 380, 640, 120];
  const pts: [number, number][] = [];
  for (let i = 0; i < raw.length; i += 2) pts.push([ox + raw[i] * sc, oy + raw[i + 1] * sc]);
  const segs = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = segs.reduce((a, b) => a + b, 0);
  const lineG = new Graphics();
  const head = new Graphics().poly([-50, -40, 40, 0, -50, 40]).fill(color);
  const [ex, ey] = pts[pts.length - 1];
  head.position.set(ex, ey);
  head.rotation = ((down ? 45 : -45) * Math.PI) / 180;
  const ic = emoji(o, d.icon_file, 170);
  ic.position.set(down ? ox + 120 : ox + 640, down ? oy + 470 : oy + 80);
  const t = txt(d.text ?? "", 110, "display", WHITE, { wrap: 860, align: "center" });
  t.anchor.set(0.5, 0);
  t.position.set(o.W / 2, oy + 560 * sc / 1.1 + 30);
  const lab = txt(d.label ?? "", 32, "mono", BONE);
  lab.anchor.set(0.5, 0);
  lab.position.set(o.W / 2, t.y + t.height + 30);
  o.layer.addChild(lineG, head, ic, t, lab);
  return (f) => {
    const k = easeInOut(prog(f, at, 22));
    let left = total * k;
    lineG.clear().moveTo(pts[0][0], pts[0][1]);
    for (let i = 0; i < segs.length && left > 0; i++) {
      const u = Math.min(1, left / segs[i]);
      lineG.lineTo(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u);
      left -= segs[i];
    }
    lineG.stroke({ width: 26, color, cap: "round", join: "round" });
    head.alpha = prog(f, at + 18, 6);
    ic.scale.set((170 / 256) * spring(prog(f, at + 16, 16)));
    lab.alpha = ease(prog(f, at + 14, 10));
  };
}

// ── Ficha destacada (rótulo + dato del guion validado) ──────────────────
function keyfact(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ at?: number; text?: string; kicker?: string; detail?: string; icon_file?: string }>(g);
  const at = d.at ?? 0;
  const text = String(d.text ?? "");
  const size = Math.min(170, Math.floor(SW / (Math.max(5, text.length) * 0.62)));
  const x = SAFE.left;
  const top = 600;
  const disc = new Graphics().circle(x + 48, top + 48, 48).fill(o.accent);
  const ic = emoji(o, d.icon_file, 70);
  ic.position.set(x + 48, top + 48);
  const kick = txt(d.kicker ?? "", 36, "mono", BONE);
  kick.anchor.set(0, 0.5);
  kick.position.set(x + 96 + 18, top + 48);
  const big = txt(text, size, "display", WHITE, { shadow: true });
  big.position.set(x, top + 96 + 30);
  const box = new Container();
  o.layer.addChild(disc, ic, kick, box);
  box.addChild(big);
  const clip = clipper(big);
  const bar = new Graphics();
  const detail = txt(d.detail ?? "", 52, "serif", BONE, { wrap: SW });
  detail.position.set(x, big.y + size * 0.95 + 24 + 8 + 22);
  o.layer.addChild(bar, detail);
  return (f) => {
    const k = ease(prog(f, at, 12));
    disc.alpha = kick.alpha = k;
    ic.scale.set((70 / 256) * spring(prog(f, at + 2, 14)));
    clip(x - 10, big.y - 20, (SW + 40) * ease(prog(f, at + 4, 12)), big.height + 40);
    bar.clear().rect(x, big.y + size * 0.95 + 24, SW * 0.6 * ease(prog(f, at + 12, 12)), 8).fill(o.accent);
    detail.alpha = ease(prog(f, at + 16, 10));
  };
}

// ── Cantidad chica como pictogramas 3D (3 centros → 3 íconos) ────────────
function tally(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; at?: number; label?: string; icon_file?: string }>(g);
  const n = Math.max(1, Math.min(12, Number(d.value)));
  const at = d.at ?? 0;
  const size = n <= 3 ? 230 : n <= 6 ? 150 : 110;
  const per = Math.max(1, Math.floor((SW + 30) / (size + 30)));
  const rowsN = Math.ceil(n / per);
  const top = 440;
  const tiles = Array.from({ length: n }, (_, i) => {
    const row = Math.floor(i / per);
    const inRow = row === rowsN - 1 ? n - row * per : per;
    const col = i - row * per;
    const x = o.W / 2 - (inRow * size + (inRow - 1) * 30) / 2 + col * (size + 30) + size / 2;
    const y = top + row * (size + 30) + size / 2;
    const c = new Container();
    const box = new Graphics()
      .roundRect(-size / 2, -size / 2, size, size, 24)
      .fill(i === n - 1 ? o.accent : { color: INK, alpha: 0.65 })
      .stroke({ width: 4, color: WHITE });
    c.addChild(box, emoji(o, d.icon_file, size * 0.72));
    o.layer.addChild(c);
    return { c, x, y, i };
  });
  const cy = top + rowsN * (size + 30) + 10;
  const num = txt("0", 190, "display");
  num.anchor.set(0.5, 0);
  num.position.set(o.W / 2, cy);
  const label = txt(d.label ?? "", 56, "serif", BONE, { wrap: SW, align: "center" });
  label.anchor.set(0.5, 0);
  label.position.set(o.W / 2, cy + 190);
  o.layer.addChild(num, label);
  let last = "";
  return (f) => {
    tiles.forEach(({ c, x, y, i }) => {
      const k = prog(f, at + i * 7, 9);
      const drop = k < 1 ? -260 * (1 - ease(k)) : 0;
      const bounce = k >= 1 ? 1 + 0.08 * Math.exp(-(f - at - i * 7 - 9) / 3) : 1;
      c.visible = k > 0;
      c.position.set(x, y + drop);
      c.scale.set(bounce);
      c.rotation = k < 1 ? (1 - k) * 0.3 * (i % 2 ? 1 : -1) : 0;
    });
    const s = String(Math.round(n * ease(prog(f, at, 7 * n + 6))));
    if (s !== last) num.text = last = s;
    label.alpha = ease(prog(f, at + 7 * n, 10));
  };
}

// ── Sello editorial (golpe con rebote, doble borde de tinta) ─────────────
function stamp(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ at?: number; text?: string; color?: string; angle?: number; y?: number }>(g);
  const at = d.at ?? 0;
  const col = d.color ? parseInt(d.color.replace("#", ""), 16) : o.accent;
  const dark = [WHITE, AMBER, BONE].includes(col);
  const text = String(d.text ?? "");
  const t = txt(text, Math.min(112, Math.floor(1450 / Math.max(6, text.length))), "display", dark ? INK : WHITE);
  const w = t.width + 72;
  const h = t.height + 26;
  const c = new Container();
  const sh = new Graphics().rect(-w / 2, -h / 2 + 24, w, h).fill({ color: 0x000000, alpha: 0.5 });
  sh.filters = [new BlurFilter({ strength: 24 })];
  const box = new Graphics()
    .rect(-w / 2, -h / 2, w, h)
    .fill(col)
    .rect(-w / 2 - 16, -h / 2 - 16, w + 32, h + 32)
    .stroke({ width: 6, color: col });
  t.anchor.set(0.5);
  t.position.set(0, 3);
  c.addChild(sh, box, t);
  c.rotation = ((d.angle ?? -8) * Math.PI) / 180;
  o.layer.addChild(c);
  const y = (d.y ?? 560) + h / 2 + 10;
  return (f) => {
    const k = prog(f, at, 6);
    const slam = k < 1 ? 1.9 - 0.9 * ease(k) : 1 + 0.05 * Math.exp(-(f - at - 6) / 4) * Math.sin((f - at) * 1.6);
    c.visible = k > 0;
    c.position.set(o.W / 2, y);
    c.scale.set(slam);
  };
}

// ── Cinta diagonal con texto que corre ───────────────────────────────────
function ribbon(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ at?: number; angle?: number; y?: number; text?: string; color?: string }>(g);
  const at = d.at ?? 0;
  const col = d.color ? parseInt(d.color.replace("#", ""), 16) : o.accent;
  const text = String(d.text ?? "");
  const rep = Array.from({ length: 4 }, () => text).join("   •   ");
  const t = txt(rep, 84, "display", col === AMBER ? INK : WHITE);
  const bw = 1480;
  const bh = t.height + 40;
  const band = new Container();
  const sh = new Graphics().rect(-bw / 2, -bh / 2 + 20, bw, bh).fill({ color: 0x000000, alpha: 0.45 });
  sh.filters = [new BlurFilter({ strength: 24 })];
  const bg = new Graphics().rect(-bw / 2, -bh / 2, bw, bh).fill(col).rect(-bw / 2, -bh / 2, bw, 6).fill({ color: WHITE, alpha: 0.3 });
  const inner = new Container();
  inner.addChild(bg, t);
  t.anchor.set(0, 0.5);
  band.addChild(sh, inner);
  const m = new Graphics();
  band.addChild(m);
  inner.mask = m;
  band.position.set(o.W / 2, (d.y ?? 600) + bh / 2);
  band.rotation = ((d.angle ?? -7) * Math.PI) / 180;
  o.layer.addChild(band);
  return (f) => {
    const k = easeInOut(prog(f, at, 10));
    const out = easeInOut(prog(f, g.to - 8, 8));
    const x0 = -bw / 2 + bw * out;
    const x1 = -bw / 2 + bw * k;
    m.clear().rect(x0, -bh / 2, Math.max(0.01, x1 - x0), bh).fill(WHITE);
    sh.alpha = k * (1 - out);
    t.x = -bw / 2 - ((f * 6) % (t.width / 4 + 1));
  };
}

// ── Rótulos anclados con línea guía (al pin del mapa o a la foto) ────────
function chips(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ items: Item[]; top?: number; side?: string; anchor?: string }>(g);
  const items = d.items ?? [];
  const top = d.top ?? 470;
  const right = d.side === "right";
  const lines = new Graphics();
  o.layer.addChild(lines);
  const W = 560;
  const rows = items.map((it, i) => {
    const y = top + i * 150;
    const x = right ? SAFE.right - W : SAFE.left;
    const c = new Container();
    const t = txt(it.text, 58, "display", WHITE, { wrap: W - 130 });
    // Una palabra larga ("Reconstrucción") no se puede partir: se achica en vez de cortarse.
    if (t.width > W - 130) t.scale.set((W - 130) / t.width);
    const h = Math.max(88, t.height + 36);
    const bg = new Graphics().rect(0, 0, W, h).fill(i === 0 ? o.accent : { color: INK, alpha: 0.72 });
    if (i !== 0) bg.stroke({ width: 2, color: WHITE, alpha: 0.18 });
    const ic = emoji(o, it.icon_file, 64);
    ic.position.set(26 + 30, h / 2);
    t.anchor.set(0, 0.5);
    t.position.set(26 + 60 + 22, h / 2 + 3);
    c.addChild(bg, ic, t);
    c.position.set(x, y);
    o.layer.addChild(c);
    const m = new Graphics();
    o.layer.addChild(m);
    c.mask = m;
    return { c, m, x, y, h, it };
  });
  return (f) => {
    const anchor = d.anchor === "pin" && o.anchorAt ? o.anchorAt(f) : null;
    lines.clear();
    rows.forEach(({ c, m, x, y, h, it }) => {
      const k = ease(prog(f, it.at - 4, 9));
      c.y = y + (1 - k) * 24;
      const vw = W * k;
      m.clear().rect(right ? x + W - vw : x, y - 10, Math.max(0.01, vw), h + 40).fill(WHITE);
      if (anchor) {
        const fx = right ? x : x + W;
        const fy = y + h / 2;
        const tx = fx + (anchor.x - fx) * k;
        const ty = fy + (anchor.y - fy) * k;
        const len = Math.hypot(tx - fx, ty - fy);
        const n = Math.floor(len / 18);
        for (let s = 0; s < n; s++) {
          const a = s / Math.max(1, n);
          const b = Math.min(1, (s + 0.55) / Math.max(1, n));
          lines.moveTo(fx + (tx - fx) * a, fy + (ty - fy) * a).lineTo(fx + (tx - fx) * b, fy + (ty - fy) * b);
        }
        lines.stroke({ width: 3, color: WHITE, alpha: 0.7 });
        lines.circle(anchor.x, anchor.y, 10 * k).fill(o.accent);
      }
    });
  };
}

export const PIXI_GRAPHICS: Record<string, (o: PO, g: GraphicT) => PixiUpdate> = {
  counter,
  ring,
  thermometer,
  calendar,
  clock,
  steps,
  tip,
  quote,
  cta,
  bars,
  trend,
  keyfact,
  tally,
  stamp,
  ribbon,
  chips,
};
