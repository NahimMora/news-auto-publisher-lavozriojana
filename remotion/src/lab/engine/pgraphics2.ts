// Componentes de datos de motion-lab/5: casos que el corpus muestra y que antes
// caían en un contador, un anillo o una ficha genérica ("3 de cada 10", "subió
// 25 %", "70 % de avance", "2 a 1", "segundo puesto", "llamá al 107", "de lunes
// a viernes", máxima y mínima, ráfagas en km/h, milímetros de lluvia, distancia,
// ruta, años, duración, varios precios, nivel de alerta, sitio web).
//
// Misma regla que pgraphics.ts: función pura del frame; los valores salen del
// plan tal como los dijo la voz. Nada se estima ni se completa.
import { BlurFilter, Container, Graphics, Text } from "pixi.js";
import type { GraphicT } from "../schema";
import { ease, easeInOut, prog } from "../rand";
import { SAFE } from "../theme";
import type { PixiUpdate } from "./PixiStage";
import { BONE, D, INK, WHITE, type PO, SW, emoji, fmt, glowOf, spring, txt } from "./pgraphics";

const GREEN = 0x2ec27e;
const BLUE = 0x3d8bff;
const RED = 0xd7192a;
const AMBER = 0xffc400;
const ORANGE = 0xff7a1a;
const CX = 540;

// Rótulo en placa del color de acento (mono, mayúsculas).
function chip(o: PO, s: string, x: number, y: number, center = false, color?: number): Container {
  const c = new Container();
  const t = txt(s, 34, "mono", WHITE);
  const w = t.width + 36;
  const bg = new Graphics().rect(0, 0, w, t.height + 18).fill(color ?? o.accent);
  t.position.set(18, 9);
  c.addChild(bg, t);
  c.position.set(center ? x - w / 2 : x, y);
  return c;
}

function setText(t: Text, s: string, last: { v: string }): void {
  if (s !== last.v) {
    t.text = s;
    last.v = s;
  }
}

// ── "3 de cada 10": pictogramas, se encienden los que cuentan ────────────
function fraction(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ num: number; den: number; head?: string; label?: string; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const n = Number(d.num);
  const den = Number(d.den);
  const big = den <= 20;
  const cols = big ? Math.min(5, den) : 10;
  const rows = Math.ceil(den / cols);
  const cell = big ? Math.min(170, SW / cols) : 54;
  const x0 = CX - (cols * cell) / 2;
  const y0 = 420;
  const tiles = Array.from({ length: den }, (_, i) => {
    const c = new Container();
    if (big) c.addChild(emoji(o, d.icon_file, cell * 0.86));
    else c.addChild(new Graphics().circle(0, 0, cell * 0.38).fill(WHITE));
    c.position.set(x0 + (i % cols) * cell + cell / 2, y0 + Math.floor(i / cols) * cell + cell / 2);
    o.layer.addChild(c);
    return c;
  });
  const ring = new Graphics();
  o.layer.addChild(ring);
  const yt = y0 + rows * cell + 36;
  // El rótulo grande repite la forma del texto: "19%" si se dijo en porcentaje, "3 de cada 10" si no.
  const head = txt(d.head || `${n} de cada ${den}`, 140, "display", WHITE, { shadow: true });
  head.anchor.set(0.5, 0);
  head.position.set(CX, yt);
  const label = txt(d.label ?? "", 54, "serif", BONE, { wrap: SW, align: "center" });
  label.anchor.set(0.5, 0);
  label.position.set(CX, yt + 150);
  o.layer.addChild(head, label);
  const step = big ? 6 : 1.2;
  return (f) => {
    ring.clear();
    tiles.forEach((c, i) => {
      const inK = ease(prog(f, at + (i % cols) * 1.5 + Math.floor(i / cols) * 2, 8));
      const hiAt = at + 14 + i * step;
      const hi = i < n && f >= hiAt;
      const pop = hi ? 1 + 0.25 * (1 - ease(prog(f, hiAt, 8))) : 1;
      c.scale.set(inK * pop);
      c.alpha = hi ? 1 : 0.22 * inK;
      if (!big) (c.children[0] as Graphics).tint = hi ? o.accent : WHITE;
      if (hi && big) ring.circle(c.x, c.y, cell * 0.47).stroke({ width: 6, color: o.accent, alpha: ease(prog(f, hiAt, 6)) });
    });
    const tk = ease(prog(f, at + 14 + n * step, 10));
    head.alpha = tk;
    head.scale.set(0.9 + 0.1 * tk);
    label.alpha = ease(prog(f, at + 20 + n * step, 10));
  };
}

// ── Variación: antes/ahora proporcional al porcentaje dicho ──────────────
function delta(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ dir: string; value: number; decimals?: number; label?: string; at?: number }>(g);
  const at = d.at ?? 4;
  const v = Number(d.value);
  const down = d.dir === "down";
  const r = Math.max(0, 1 + ((down ? -1 : 1) * v) / 100);
  const maxH = 470;
  const hb = maxH / Math.max(1, r);
  const ha = hb * r;
  const base = 1120;
  const col = down ? GREEN : o.accent;
  const bars = new Graphics();
  const arrow = new Graphics();
  const num = txt("0%", 210, "display", WHITE);
  num.anchor.set(0.5, 0);
  num.position.set(CX, 380);
  const glow = glowOf(num, col, 30);
  glow.position.copyFrom(num.position);
  const la = txt("antes", 34, "mono", BONE);
  la.anchor.set(0.5, 0);
  la.position.set(CX - 190, base + 16);
  const lb = txt("ahora", 34, "mono", WHITE);
  lb.anchor.set(0.5, 0);
  lb.position.set(CX + 190, base + 16);
  const label = txt(d.label ?? "", 50, "serif", BONE, { wrap: SW, align: "center" });
  label.anchor.set(0.5, 0);
  label.position.set(CX, base + 76);
  o.layer.addChild(bars, arrow, glow, num, la, lb, label);
  const last = { v: "" };
  const sign = down ? "−" : "+";
  return (f) => {
    const k1 = easeInOut(prog(f, at, 14));
    const k2 = easeInOut(prog(f, at + 12, 22));
    const h1 = hb * k1;
    const h2 = hb * k1 + (ha - hb) * k2;
    bars
      .clear()
      .rect(CX - 315, base - h1, 250, h1)
      .fill({ color: BONE, alpha: 0.35 })
      .rect(CX + 65, base - Math.max(0, h2), 250, Math.max(0, h2))
      .fill(col)
      .rect(CX + 65, base - Math.max(0, h2), 250, 10)
      .fill({ color: WHITE, alpha: 0.3 })
      .rect(SAFE.left, base, SW, 4)
      .fill({ color: WHITE, alpha: 0.6 });
    arrow.clear();
    if (k2 > 0) {
      const y1 = base - h1 - 40;
      const y2 = base - h2 - 40;
      arrow.moveTo(CX - 190, y1).quadraticCurveTo(CX, Math.min(y1, y2) - 120, CX + 150, y2 + (down ? -20 : 20)).stroke({ width: 10, color: WHITE, cap: "round", alpha: k2 });
      arrow.poly([CX + 190, y2, CX + 130, y2 - 26, CX + 140, y2 + 40]).fill({ color: WHITE, alpha: k2 });
    }
    const shown = k2 >= 1 ? `${sign}${fmt(v, d.decimals ?? 0)}%` : `${sign}${fmt(v * k2, d.decimals ? 1 : 0)}%`;
    setText(num, shown, last);
    glow.text = num.text;
    num.alpha = glow.alpha = ease(prog(f, at + 10, 8));
    la.alpha = ease(prog(f, at + 4, 8));
    lb.alpha = ease(prog(f, at + 18, 8));
    label.alpha = ease(prog(f, at + 30, 10));
  };
}

// ── Avance de obra: barra con franjas de obra que avanzan ────────────────
function progress(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; label?: string; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const v = Math.min(100, Number(d.value));
  const x = SAFE.left;
  const y = 720;
  const h = 140;
  const shell = new Graphics().roundRect(x - 8, y - 8, SW + 16, h + 16, 22).fill({ color: INK, alpha: 0.7 }).stroke({ width: 5, color: WHITE });
  const fill = new Graphics();
  const stripes = new Graphics();
  const holder = new Container();
  holder.addChild(fill, stripes);
  const m = new Graphics();
  holder.mask = m;
  const ticks = new Graphics();
  const tl = [0, 25, 50, 75, 100].map((p) => {
    ticks.rect(x + (SW * p) / 100 - 2, y + h + 14, 4, 22).fill({ color: WHITE, alpha: 0.8 });
    const t = txt(`${p}%`, 26, "mono", BONE);
    t.anchor.set(0.5, 0);
    t.position.set(x + (SW * p) / 100, y + h + 44);
    return t;
  });
  const worker = emoji(o, d.icon_file, 170);
  const label = chip(o, d.label ?? "AVANCE", x, 420);
  const num = txt("0%", 230, "display", WHITE, { shadow: true });
  num.position.set(x - 6, 480);
  o.layer.addChild(shell, holder, m, ticks, ...tl, worker, label, num);
  const last = { v: "" };
  return (f) => {
    const k = easeInOut(prog(f, at + 4, 30));
    const w = (SW * v * k) / 100;
    fill.clear().roundRect(x, y, Math.max(1, w), h, 14).fill(AMBER);
    stripes.clear();
    const off = (f * 3) % 80;
    for (let sx = x - 160 + off; sx < x + w + 80; sx += 80) stripes.poly([sx, y + h, sx + 40, y + h, sx + 40 + h * 0.6, y, sx + h * 0.6, y]).fill({ color: INK, alpha: 0.85 });
    m.clear().roundRect(x, y, Math.max(1, w), h, 14).fill(WHITE);
    worker.position.set(x + w, y - 70 + Math.sin(f / 4) * 4);
    worker.alpha = ease(prog(f, at, 8));
    setText(num, `${Math.round(v * k)}%`, last);
    num.alpha = ease(prog(f, at, 8));
    label.alpha = ease(prog(f, at - 2, 8));
  };
}

// ── Marcador deportivo: tarjetas que caen, ganador en color ──────────────
function score(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ a: number; b: number; home?: string; away?: string; at?: number }>(g);
  const at = d.at ?? 4;
  const panel = new Graphics().roundRect(SAFE.left, 440, SW, 560, 30).fill({ color: INK, alpha: 0.82 }).stroke({ width: 6, color: o.accent });
  const head = chip(o, "resultado", CX, 410, true);
  const cards = [Number(d.a), Number(d.b)].map((val, i) => {
    const win = val > Number(i ? d.a : d.b);
    const c = new Container();
    const card = new Graphics().roundRect(-160, -150, 320, 300, 24).fill(win ? o.accent : BONE).moveTo(-160, 0).lineTo(160, 0).stroke({ width: 4, color: INK, alpha: 0.25 });
    const t = txt(String(val), 260, "display", win ? WHITE : INK);
    t.anchor.set(0.5);
    t.position.set(0, 8);
    c.addChild(card, t);
    c.position.set(CX + (i ? 215 : -215), 650);
    const name = txt((i ? d.away : d.home) ?? "", 50, "display", WHITE, { wrap: 360, align: "center" });
    if (name.width > 360) name.scale.set(360 / name.width);
    name.anchor.set(0.5, 0);
    name.position.set(CX + (i ? 215 : -215), 830);
    o.layer.addChild(c, name);
    return { c, name, i };
  });
  const dash = txt("–", 160, "display", WHITE);
  dash.anchor.set(0.5);
  dash.position.set(CX, 650);
  o.layer.addChild(panel, head, dash);
  o.layer.setChildIndex(panel, 0);
  return (f) => {
    const pk = ease(prog(f, at - 4, 10));
    panel.alpha = pk;
    head.alpha = pk;
    cards.forEach(({ c, name, i }) => {
      const k = prog(f, at + 4 + i * 10, 12);
      c.scale.set(1, Math.max(0.01, spring(k)));
      c.alpha = k > 0 ? 1 : 0;
      name.alpha = ease(prog(f, at + 16 + i * 6, 10));
    });
    dash.alpha = ease(prog(f, at + 8, 8));
  };
}

// ── Puesto: podio (1-3) o insignia con la posición ───────────────────────
function rank(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ pos: number; label?: string; kind?: string; title?: string; at?: number; file?: string }>(g);
  const at = d.at ?? 4;
  const pos = Number(d.pos);
  const base = 1130;
  const head = chip(o, d.kind === "campeon" ? (d.title ?? "campeón") : `${pos}° ${d.kind === "posicion" ? "posición" : d.kind ?? "puesto"}`, CX, 400, true);
  const label = txt(d.label ?? "", 50, "serif", BONE, { wrap: SW, align: "center" });
  label.anchor.set(0.5, 0);
  label.position.set(CX, base + 30);
  o.layer.addChild(head, label);
  const medal = emoji(o, d.file, 230);
  if (pos > 3) {
    const disc = new Graphics().circle(0, 0, 250).fill(o.accent).circle(0, 0, 270).stroke({ width: 8, color: WHITE });
    disc.position.set(CX, 760);
    const t = txt(`${pos}°`, 300, "display", WHITE);
    t.anchor.set(0.5);
    t.position.set(CX, 780);
    medal.position.set(CX + 210, 560);
    o.layer.addChild(disc, t, medal);
    return (f) => {
      const k = spring(prog(f, at, 16));
      disc.scale.set(k);
      disc.alpha = t.alpha = Math.min(1, k);
      t.scale.set(k);
      medal.scale.set((230 / 256) * spring(prog(f, at + 10, 14)));
      label.alpha = ease(prog(f, at + 16, 10));
      head.alpha = ease(prog(f, at - 2, 8));
    };
  }
  const order = [2, 1, 3];
  const H: Record<number, number> = { 1: 380, 2: 280, 3: 210 };
  const blocks = order.map((p, i) => {
    const x = CX + (i - 1) * 270;
    const b = new Graphics();
    const n = txt(String(p), 140, "display", p === pos ? WHITE : INK);
    n.anchor.set(0.5, 0);
    o.layer.addChild(b, n);
    return { p, x, b, n };
  });
  o.layer.addChild(medal);
  return (f) => {
    head.alpha = ease(prog(f, at - 2, 8));
    blocks.forEach(({ p, x, b, n }, i) => {
      const k = p === pos ? spring(prog(f, at + 12, 16)) : easeInOut(prog(f, at + i * 3, 14));
      const h = H[p] * k;
      b.clear()
        .rect(x - 125, base - h, 250, h)
        .fill(p === pos ? o.accent : { color: BONE, alpha: 0.85 })
        .rect(x - 125, base - h, 250, 12)
        .fill({ color: WHITE, alpha: 0.35 });
      n.position.set(x, base - h + 26);
      n.alpha = Math.min(1, k);
    });
    const top = base - H[pos] * spring(prog(f, at + 12, 16));
    medal.position.set(CX + (order.indexOf(pos) - 1) * 270, top - 150 + Math.sin(f / 9) * 6);
    medal.scale.set((230 / 256) * spring(prog(f, at + 22, 14)));
    label.alpha = ease(prog(f, at + 24, 10));
  };
}

// ── Teléfono: el ícono suena y el número se marca dígito a dígito ────────
function phone(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ number: string; label?: string; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const number = String(d.number);
  const ic = emoji(o, d.icon_file, 280);
  ic.position.set(CX, 600);
  const waves = new Graphics();
  const label = chip(o, d.label ?? "teléfono", CX, 800, true);
  const box = new Graphics().roundRect(SAFE.left, 880, SW, 230, 30).fill({ color: INK, alpha: 0.85 }).stroke({ width: 6, color: o.accent });
  const size = Math.min(190, Math.floor(1500 / Math.max(3, number.length)));
  const t = txt("", size, "display", WHITE);
  t.anchor.set(0.5);
  t.position.set(CX, 995);
  const caret = new Graphics();
  o.layer.addChild(waves, ic, box, label, t, caret);
  const last = { v: "" };
  const per = number.length <= 3 ? 6 : 2.4;
  return (f) => {
    const k = ease(prog(f, at, 10));
    ic.scale.set((280 / 256) * spring(prog(f, at, 14)));
    const ringing = f - at < 40 ? 1 : 0.25;
    ic.rotation = 0.16 * Math.sin(f * 1.5) * ringing;
    waves.clear();
    for (let r = 0; r < 3; r++) {
      const p = ((f - at) / 24 + r / 3) % 1;
      const wr = 170 + 110 * p;
      if (f >= at) waves.moveTo(CX + Math.cos(-Math.PI * 0.85) * wr, 600 + Math.sin(-Math.PI * 0.85) * wr).arc(CX, 600, wr, -Math.PI * 0.85, -Math.PI * 0.15).stroke({ width: 8, color: o.accent, alpha: (1 - p) * k });
    }
    box.alpha = label.alpha = k;
    const n = Math.max(0, Math.min(number.length, Math.floor((f - at - 10) / per) + 1));
    setText(t, number.slice(0, n), last);
    caret.clear();
    if (n < number.length || Math.floor(f / 8) % 2) caret.rect(CX + t.width / 2 + 10, 995 - size * 0.38, 10, size * 0.76).fill({ color: o.accent, alpha: k });
  };
}

// ── Requisitos: tablilla con casillas que se tildan ──────────────────────
type CItem = { text: string; at?: number };
function checklist(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ items: (CItem | string)[]; title?: string; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const items = (d.items ?? []).map((it, i) => (typeof it === "string" ? { text: it, at: at + 12 + i * 14 } : { text: it.text, at: it.at ?? at + 12 + i * 14 }));
  const x = SAFE.left + 20;
  const w = SW - 40;
  const rowH = 128;
  const h = 170 + items.length * rowH;
  const board = new Container();
  const wood = new Graphics().roundRect(0, 0, w, h, 26).fill(0x8a5a2b);
  const paper = new Graphics().rect(24, 60, w - 48, h - 84).fill(BONE);
  const clip = new Graphics().roundRect(w / 2 - 130, -26, 260, 86, 18).fill(0x9aa4ad).stroke({ width: 5, color: 0x5b636b });
  const title = txt(d.title ?? "requisitos", 40, "mono", INK);
  title.position.set(64, 90);
  board.addChild(wood, paper, clip, title);
  const rows = items.map((it, i) => {
    const y = 160 + i * rowH;
    const box = new Graphics().roundRect(64, y, 76, 76, 12).stroke({ width: 6, color: INK });
    const tick = new Graphics();
    const t = txt(it.text, 54, "sans", INK, { wrap: w - 260 });
    t.anchor.set(0, 0.5);
    t.position.set(170, y + 38);
    board.addChild(box, tick, t);
    return { it, y, tick, t };
  });
  board.pivot.set(w / 2, 0);
  o.layer.addChild(board);
  return (f) => {
    const k = ease(prog(f, at, 14));
    board.position.set(x + w / 2, 420 + (1 - k) * 700);
    board.rotation = (1 - k) * 0.12;
    rows.forEach(({ it, y, tick, t }) => {
      const tk = easeInOut(prog(f, it.at, 8));
      tick.clear();
      if (tk > 0) {
        const p1 = Math.min(1, tk * 2.2);
        const p2 = Math.max(0, tk * 2.2 - 1) / 1.2;
        tick.moveTo(78, y + 40).lineTo(78 + 22 * p1, y + 40 + 24 * p1);
        if (p2 > 0) tick.lineTo(100 + 52 * p2, y + 64 - 64 * p2);
        tick.stroke({ width: 14, color: GREEN, cap: "round", join: "round" });
      }
      t.alpha = 0.45 + 0.55 * ease(prog(f, it.at, 8));
    });
  };
}

// ── Días de la semana: los que corresponden se encienden ─────────────────
const DAY_L = ["L", "M", "M", "J", "V", "S", "D"];
const DAY_N = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábados", "domingos"];
function weekdays(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ days: number[]; range?: boolean; label?: string; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const days = d.days ?? [];
  const gap = 14;
  const cw = (SW - gap * 6) / 7;
  const y = 640;
  const ic = emoji(o, d.icon_file, 180);
  ic.position.set(CX, 480);
  const bar = new Graphics();
  const cells = DAY_L.map((l, i) => {
    const c = new Container();
    const bg = new Graphics();
    const t = txt(l, 100, "display", WHITE);
    t.anchor.set(0.5);
    t.position.set(cw / 2, 95);
    c.addChild(bg, t);
    c.pivot.set(cw / 2, 95);
    c.position.set(SAFE.left + i * (cw + gap) + cw / 2, y + 95);
    o.layer.addChild(c);
    return { c, bg, t, i, on: days.includes(i), order: days.indexOf(i) };
  });
  const names = days.map((i) => DAY_N[i]);
  const auto = names.length > 1 ? `${names.slice(0, -1).join(", ")} y ${names[names.length - 1]}` : names[0] ?? "";
  const label = txt(d.label || auto, 84, "display", WHITE, { wrap: SW, align: "center", shadow: true });
  label.anchor.set(0.5, 0);
  label.position.set(CX, y + 260);
  o.layer.addChild(bar, ic, label);
  return (f) => {
    ic.scale.set((180 / 256) * spring(prog(f, at - 2, 14)));
    cells.forEach(({ c, bg, t, i, on, order }) => {
      const ink = ease(prog(f, at + i * 2, 8));
      const hk = on ? prog(f, at + 14 + order * 5, 8) : 0;
      bg.clear().roundRect(0, 0, cw, 190, 18).fill(on && hk > 0 ? o.accent : { color: INK, alpha: 0.6 }).stroke({ width: 3, color: WHITE, alpha: on && hk > 0 ? 0.9 : 0.25 });
      t.alpha = on ? 0.4 + 0.6 * ease(hk) : 0.35;
      c.alpha = ink;
      c.scale.set(on && hk > 0 ? 0.85 + 0.15 * spring(hk) : 1);
    });
    bar.clear();
    if (d.range && days.length > 1) {
      const a = SAFE.left + days[0] * (cw + gap) + cw / 2;
      const b = SAFE.left + days[days.length - 1] * (cw + gap) + cw / 2;
      const k = easeInOut(prog(f, at + 14, 5 * days.length + 6));
      bar.roundRect(a, y + 205, (b - a) * k, 14, 7).fill(o.accent);
    }
    label.alpha = ease(prog(f, at + 18 + 5 * days.length, 10));
  };
}

// ── Máxima y mínima en una escala de temperatura ─────────────────────────
function minmax(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ min: number; max: number; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const lo = Math.min(-5, Number(d.min) - 5);
  const hi = Math.max(45, Number(d.max) + 5);
  const X = (v: number) => SAFE.left + ((v - lo) / (hi - lo)) * SW;
  const y = 820;
  const scale = new Graphics();
  const N = 40;
  for (let i = 0; i < N; i++) {
    const u = i / (N - 1);
    const c = u < 0.5 ? lerpColor(BLUE, AMBER, u * 2) : lerpColor(AMBER, RED, (u - 0.5) * 2);
    scale.rect(SAFE.left + (i * SW) / N, y, SW / N + 1, 50).fill({ color: c, alpha: 0.35 });
  }
  const span = new Graphics();
  const ic = emoji(o, d.icon_file, 160);
  ic.position.set(CX, 470);
  const mk = (v: number, color: number, word: string, up: boolean) => {
    const c = new Container();
    const tri = new Graphics().poly(up ? [-26, -10, 26, -10, 0, 30] : [-26, 70, 26, 70, 0, 30]).fill(color);
    const n = txt(`${v}°`, 170, "display", WHITE);
    n.anchor.set(0.5, up ? 1 : 0);
    n.position.set(0, up ? -30 : 90);
    const w = txt(word, 30, "mono", color);
    w.anchor.set(0.5, up ? 1 : 0);
    w.position.set(0, up ? -200 : 270);
    c.addChild(tri, n, w);
    o.layer.addChild(c);
    return c;
  };
  o.layer.addChild(scale, span, ic);
  const cMin = mk(Number(d.min), 0x8fd3ff, "mínima", false);
  const cMax = mk(Number(d.max), 0xff6b6b, "máxima", true);
  const mid = X((Number(d.min) + Number(d.max)) / 2);
  return (f) => {
    const sk = ease(prog(f, at, 10));
    scale.alpha = sk;
    ic.scale.set((160 / 256) * spring(prog(f, at, 14)));
    const k = easeInOut(prog(f, at + 8, 22));
    const a = mid + (X(Number(d.min)) - mid) * k;
    const b = mid + (X(Number(d.max)) - mid) * k;
    span.clear().roundRect(a, y - 6, Math.max(1, b - a), 62, 10).fill({ color: WHITE, alpha: 0.9 * sk }).roundRect(a, y + 4, Math.max(1, b - a), 42, 8).fill(lerpColor(BLUE, RED, 0.6));
    cMin.position.set(a, y);
    cMax.position.set(b, y);
    cMin.alpha = cMax.alpha = ease(prog(f, at + 6, 8));
  };
}

function lerpColor(a: number, b: number, t: number): number {
  const ar = (a >> 16) & 255, ag = (a >> 8) & 255, ab = a & 255;
  const br = (b >> 16) & 255, bg = (b >> 8) & 255, bb = b & 255;
  return (Math.round(ar + (br - ar) * t) << 16) | (Math.round(ag + (bg - ag) * t) << 8) | Math.round(ab + (bb - ab) * t);
}

// ── Velocímetro (viento en km/h) ─────────────────────────────────────────
function gauge(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; max?: number; label?: string; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const v = Number(d.value);
  const max = Number(d.max ?? 120);
  const cy = 960;
  const R = 360;
  const dial = new Graphics().moveTo(CX - R, cy).arc(CX, cy, R, Math.PI, Math.PI * 2).stroke({ width: 70, color: WHITE, alpha: 0.12 });
  const zones: [number, number, number][] = [[0, 0.5, WHITE], [0.5, 0.75, AMBER], [0.75, 1, RED]];
  zones.forEach(([a, b, c]) => dial.moveTo(CX + Math.cos(Math.PI + Math.PI * a) * (R + 52), cy + Math.sin(Math.PI + Math.PI * a) * (R + 52)).arc(CX, cy, R + 52, Math.PI + Math.PI * a, Math.PI + Math.PI * b).stroke({ width: 14, color: c, alpha: 0.9 }));
  const nums: Text[] = [];
  for (let i = 0; i <= 10; i++) {
    const a = Math.PI + (Math.PI * i) / 10;
    dial.moveTo(CX + Math.cos(a) * (R - 50), cy + Math.sin(a) * (R - 50)).lineTo(CX + Math.cos(a) * (R - (i % 5 ? 75 : 95)), cy + Math.sin(a) * (R - (i % 5 ? 75 : 95))).stroke({ width: i % 5 ? 4 : 8, color: WHITE });
    if (i % 2 === 0) {
      const t = txt(String(Math.round((max * i) / 10)), 28, "mono", BONE);
      t.anchor.set(0.5);
      t.position.set(CX + Math.cos(a) * (R - 135), cy + Math.sin(a) * (R - 135));
      nums.push(t);
    }
  }
  const arcV = new Graphics();
  const needle = new Graphics().poly([0, -16, R - 70, 0, 0, 16, -40, 0]).fill(WHITE).circle(0, 0, 34).fill(o.accent);
  needle.position.set(CX, cy);
  const num = txt("0", 200, "display", WHITE);
  num.anchor.set(0.5, 0);
  num.position.set(CX, cy + 50);
  const unit = txt("km/h", 44, "mono", BONE);
  unit.anchor.set(0.5, 0);
  unit.position.set(CX, cy + 250);
  const ic = emoji(o, d.icon_file, 150);
  ic.position.set(SAFE.left + 80, 470);
  const label = chip(o, d.label ?? "viento", SAFE.left + 170, 440);
  o.layer.addChild(dial, ...nums, arcV, needle, num, unit, ic, label);
  const last = { v: "" };
  return (f) => {
    const k = prog(f, at + 4, 26);
    const e = easeInOut(k);
    const wob = k >= 1 ? Math.exp(-(f - at - 30) / 8) * Math.sin((f - at - 30) * 0.9) * 0.04 : 0;
    const frac = Math.min(1, v / max) * e;
    needle.rotation = Math.PI + Math.PI * frac + wob;
    arcV.clear();
    if (frac > 0.003) arcV.moveTo(CX - R, cy).arc(CX, cy, R, Math.PI, Math.PI + Math.PI * frac).stroke({ width: 70, color: frac > 0.75 ? RED : frac > 0.5 ? AMBER : o.accent, alpha: 0.85 });
    setText(num, String(Math.round(v * e)), last);
    ic.scale.set((150 / 256) * spring(prog(f, at - 2, 14)));
    ic.x = SAFE.left + 80 + Math.sin(f / 5) * 6;
    label.alpha = ease(prog(f, at, 8));
  };
}

// ── Pluviómetro: el agua sube hasta los milímetros dichos ────────────────
function raingauge(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; decimals?: number; max?: number; at?: number; label?: string }>(g);
  const at = d.at ?? 4;
  const v = Number(d.value);
  const max = Number(d.max ?? 100);
  const x0 = SAFE.left + 40;
  const cw = 250;
  const top = 440;
  const bot = 1160;
  const H = bot - top;
  const glass = new Graphics()
    .roundRect(x0, top, cw, H, 30)
    .fill({ color: WHITE, alpha: 0.1 })
    .stroke({ width: 6, color: WHITE })
    .ellipse(x0 + cw / 2, top, cw / 2, 26)
    .stroke({ width: 5, color: WHITE, alpha: 0.8 });
  for (let i = 0; i <= 10; i++) {
    const yy = bot - (H * i) / 10;
    glass.moveTo(x0 + cw, yy).lineTo(x0 + cw + (i % 5 ? 22 : 40), yy).stroke({ width: i % 5 ? 3 : 6, color: WHITE, alpha: 0.85 });
  }
  const tl = [0, 5, 10].map((i) => {
    const t = txt(String(Math.round((max * i) / 10)), 26, "mono", BONE);
    t.position.set(x0 + cw + 50, bot - (H * i) / 10 - 16);
    return t;
  });
  const water = new Graphics();
  const drops = new Graphics();
  const num = txt("0", 250, "display", WHITE, { shadow: true });
  num.position.set(560, 560);
  const unit = txt("milímetros", 44, "mono", 0x8fd3ff);
  unit.position.set(566, 820);
  const label = txt(d.label ?? "de lluvia", 56, "serif", BONE, { wrap: 360 });
  label.position.set(566, 890);
  o.layer.addChild(water, glass, ...tl, drops, num, unit, label);
  const last = { v: "" };
  return (f) => {
    const k = easeInOut(prog(f, at + 6, 30));
    const h = H * Math.min(1, v / max) * k;
    const sy = bot - h;
    water.clear().roundRect(x0 + 6, sy, cw - 12, Math.max(1, h - 4), 24).fill({ color: BLUE, alpha: 0.8 });
    if (h > 10) water.ellipse(x0 + cw / 2, sy, cw / 2 - 8, 14 + 3 * Math.sin(f / 4)).fill({ color: 0x8fd3ff, alpha: 0.9 });
    drops.clear();
    if (k < 1 && f >= at) {
      for (let i = 0; i < 6; i++) {
        const p = ((f - at) / 14 + i / 6) % 1;
        const dx = x0 + 50 + ((i * 37) % (cw - 100));
        const dy = top - 200 + (sy - top + 200) * p;
        drops.ellipse(dx, dy, 9, 18).fill({ color: 0x8fd3ff, alpha: 0.9 });
      }
    }
    setText(num, fmt(v * k, k >= 1 ? d.decimals ?? 0 : 0), last);
    num.alpha = unit.alpha = ease(prog(f, at, 8));
    label.alpha = ease(prog(f, at + 20, 10));
  };
}

// ── Distancia: auto que recorre la ruta hasta el destino ─────────────────
function distance(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; to?: string; label?: string; at?: number; icon_file?: string; car_file?: string }>(g);
  const at = d.at ?? 4;
  const v = Number(d.value);
  const y = 820;
  const x0 = SAFE.left + 30;
  const x1 = SAFE.right - 60;
  const road = new Graphics().roundRect(SAFE.left - 20, y - 70, SW + 40, 140, 20).fill(0x2a2f38).stroke({ width: 6, color: WHITE, alpha: 0.7 });
  const dashes = new Graphics();
  const start = new Graphics().circle(x0, y, 24).fill(WHITE).circle(x0, y, 40).stroke({ width: 6, color: WHITE, alpha: 0.5 });
  const pin = emoji(o, d.icon_file, 170);
  pin.position.set(x1, y - 90);
  const car = emoji(o, d.car_file, 170);
  const num = txt("0 km", 220, "display", WHITE, { shadow: true });
  num.anchor.set(0.5, 0);
  num.position.set(CX, 400);
  const sub = txt(d.label || (d.to ? "de distancia de" : "de recorrido"), 40, "mono", BONE);
  sub.anchor.set(0.5, 0);
  sub.position.set(CX, 630);
  const to = txt(d.to ?? "", 96, "display", WHITE, { wrap: SW, align: "center" });
  to.anchor.set(0.5, 0);
  to.position.set(CX, y + 110);
  o.layer.addChild(road, dashes, start, pin, car, num, sub, to);
  const last = { v: "" };
  return (f) => {
    const rk = ease(prog(f, at - 2, 10));
    road.alpha = start.alpha = rk;
    dashes.clear();
    for (let sx = SAFE.left + ((f * 4) % 90) - 90; sx < SAFE.right; sx += 90) dashes.rect(sx, y - 5, 50, 10).fill({ color: AMBER, alpha: rk });
    const k = easeInOut(prog(f, at + 6, 34));
    car.position.set(x0 + (x1 - 110 - x0) * k, y - 30 + Math.sin(f / 2.5) * 3);
    car.alpha = rk;
    pin.scale.set((170 / 256) * spring(prog(f, at + 4, 14)));
    setText(num, `${fmt(v * k, k >= 1 && v % 1 ? 1 : 0)} km`, last);
    sub.alpha = ease(prog(f, at + 10, 8));
    to.alpha = ease(prog(f, at + 34, 10));
  };
}

// ── Ruta: escudo con el número y mojón del kilómetro ─────────────────────
function route(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ number: string; kind?: string; km?: string; at?: number }>(g);
  const at = d.at ?? 4;
  const nat = d.kind === "nacional";
  const shield = new Container();
  const s = new Graphics();
  if (d.kind === "provincial") s.roundRect(-210, -230, 420, 440, 40).fill(WHITE).roundRect(-190, -210, 380, 400, 30).stroke({ width: 12, color: INK });
  else
    s.moveTo(-220, -250).lineTo(220, -250).lineTo(220, 40).quadraticCurveTo(200, 200, 0, 270).quadraticCurveTo(-200, 200, -220, 40).closePath().fill(WHITE)
      .moveTo(-196, -226).lineTo(196, -226).lineTo(196, 36).quadraticCurveTo(178, 178, 0, 240).quadraticCurveTo(-178, 178, -196, 36).closePath().stroke({ width: 12, color: INK });
  const band = txt(nat ? "ruta nacional" : d.kind === "provincial" ? "ruta provincial" : "ruta", 34, "mono", INK);
  band.anchor.set(0.5);
  band.position.set(0, -170);
  const n = txt(String(d.number), String(d.number).length > 2 ? 230 : 280, "display", INK);
  n.anchor.set(0.5);
  n.position.set(0, 20);
  const sh = new Graphics().roundRect(-200, -220, 420, 480, 60).fill({ color: 0x000000, alpha: 0.5 });
  sh.filters = [new BlurFilter({ strength: 30 })];
  sh.position.set(20, 30);
  shield.addChild(sh, s, band, n);
  const roadG = new Graphics();
  const post = new Container();
  if (d.km) {
    const pg = new Graphics().rect(-70, 0, 140, 190).fill(WHITE).stroke({ width: 6, color: INK }).rect(-14, 190, 28, 90).fill(0x9aa4ad);
    const kt = txt("km", 30, "mono", INK);
    kt.anchor.set(0.5, 0);
    kt.position.set(0, 18);
    const kv = txt(String(d.km), String(d.km).length > 3 ? 64 : 86, "display", INK);
    kv.anchor.set(0.5, 0);
    kv.position.set(0, 64);
    post.addChild(pg, kt, kv);
    post.position.set(SAFE.right - 70, 960);
  }
  o.layer.addChild(roadG, shield, post);
  return (f) => {
    roadG.clear().poly([CX - 70, 1000, CX + 70, 1000, CX + 520, 1500, CX - 520, 1500]).fill({ color: 0x2a2f38, alpha: 0.9 });
    for (let i = 0; i < 6; i++) {
      const p = ((f / 30 + i / 6) % 1) ** 2;
      const yy = 1000 + 500 * p;
      const w = 6 + 26 * p;
      roadG.rect(CX - w / 2, yy, w, 20 + 70 * p).fill({ color: AMBER, alpha: 0.9 });
    }
    const k = prog(f, at, 14);
    shield.position.set(CX, 690 - (1 - ease(k)) * 600);
    shield.rotation = (1 - spring(k)) * 0.3;
    shield.alpha = k > 0 ? 1 : 0;
    post.alpha = ease(prog(f, at + 16, 8));
    post.scale.set(spring(prog(f, at + 16, 14)));
  };
}

// ── Línea de tiempo con los años dichos ──────────────────────────────────
function timeline(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ years: string[]; labels?: string[]; at?: number }>(g);
  const at = d.at ?? 4;
  const years = d.years ?? [];
  const y = 780;
  // Los años de los extremos tienen que entrar enteros: el margen sale del ancho del año.
  const ySize = years.length > 3 ? 110 : 150;
  const half = txt("2026", ySize, "display").width / 2 + 8;
  const a = SAFE.left + half;
  const b = SAFE.right - half;
  const xs = years.map((_, i) => (years.length === 1 ? CX : a + ((b - a) * i) / (years.length - 1)));
  const line = new Graphics();
  const nodes = years.map((yr, i) => {
    const up = i % 2 === 0;
    const dot = new Graphics();
    const t = txt(yr, ySize, "display", i === years.length - 1 ? WHITE : BONE);
    t.anchor.set(0.5, up ? 1 : 0);
    t.position.set(xs[i], up ? y - 50 : y + 50);
    const lab = txt(d.labels?.[i] ?? "", 34, "serif", BONE, { wrap: 300, align: "center" });
    lab.anchor.set(0.5, up ? 1 : 0);
    lab.position.set(xs[i], up ? y - 50 - t.height - 8 : y + 60 + t.height);
    o.layer.addChild(dot, t, lab);
    return { dot, t, lab, i };
  });
  o.layer.addChildAt(line, 0);
  const span = 16 * Math.max(1, years.length - 1);
  return (f) => {
    const k = easeInOut(prog(f, at, span + 8));
    const xe = a - 40 + (b + 80 - a) * k;
    line.clear().rect(a - 40, y - 5, Math.max(1, xe - a + 40), 10).fill({ color: WHITE, alpha: 0.85 });
    nodes.forEach(({ dot, t, lab, i }) => {
      const reached = xe >= xs[i];
      const nk = reached ? spring(prog(f, at + ((xs[i] - a + 40) / (b + 80 - a)) * (span + 8), 12)) : 0;
      const lastOne = i === years.length - 1;
      dot.clear().circle(xs[i], y, 30 * nk).fill(lastOne ? o.accent : WHITE).circle(xs[i], y, 46 * nk).stroke({ width: 5, color: lastOne ? o.accent : WHITE, alpha: 0.6 });
      t.alpha = lab.alpha = Math.min(1, nk);
      t.scale.set(0.8 + 0.2 * Math.min(1, nk));
    });
  };
}

// ── Duración: celdas que se llenan (días, horas, semanas) ────────────────
function duration(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ value: number; unit: string; label?: string; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const v = Number(d.value);
  const n = Math.min(v, 60);
  const cols = n <= 7 ? n : n <= 14 ? 7 : 10;
  const rows = Math.ceil(n / cols);
  const gap = 12;
  const cw = Math.min(150, (SW - gap * (cols - 1)) / cols);
  const ch = n <= 14 ? cw : cw * 0.8;
  const x0 = CX - (cols * cw + (cols - 1) * gap) / 2;
  const y0 = 600;
  const cells = new Graphics();
  const ic = emoji(o, d.icon_file, 170);
  ic.position.set(CX, 480);
  const yt = y0 + rows * (ch + gap) + 30;
  const big = txt(`${v} ${d.unit}`, 150, "display", WHITE, { shadow: true });
  big.anchor.set(0.5, 0);
  big.position.set(CX, yt);
  const label = txt(d.label ?? "", 50, "serif", BONE, { wrap: SW, align: "center" });
  label.anchor.set(0.5, 0);
  label.position.set(CX, yt + 160);
  o.layer.addChild(cells, ic, big, label);
  const fillDur = 30;
  return (f) => {
    const p = ease(prog(f, at + 6, fillDur));
    ic.scale.set((170 / 256) * spring(prog(f, at, 12)));
    ic.rotation = Math.PI * easeInOut(prog(f, at + 6, 14));
    cells.clear();
    for (let i = 0; i < n; i++) {
      const x = x0 + (i % cols) * (cw + gap);
      const yy = y0 + Math.floor(i / cols) * (ch + gap);
      const on = i < p * n;
      const ink = ease(prog(f, at + i * 0.4, 6));
      cells.roundRect(x, yy, cw, ch, 12).fill(on ? o.accent : { color: INK, alpha: 0.55 * ink }).stroke({ width: 3, color: WHITE, alpha: 0.3 * ink });
    }
    big.alpha = ease(prog(f, at + 10 + fillDur, 10));
    label.alpha = ease(prog(f, at + 18 + fillDur, 10));
  };
}

// ── Ticket: varios precios impresos en renglones ─────────────────────────
function receipt(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ rows: { label: string; text: string }[]; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const rows = d.rows ?? [];
  const w = 700;
  const x = CX - w / 2;
  const slotY = 420;
  const rowH = 120;
  const h = 170 + rows.length * rowH;
  const slot = new Graphics().roundRect(x - 50, slotY - 30, w + 100, 60, 30).fill(0x1b2028).stroke({ width: 5, color: WHITE, alpha: 0.5 });
  const paper = new Container();
  const bg = new Graphics().rect(0, 0, w, h).fill(BONE);
  for (let zx = 0; zx < w; zx += 36) bg.poly([zx, h, zx + 18, h + 22, zx + 36, h]).fill(BONE);
  const ic = emoji(o, d.icon_file, 90);
  ic.position.set(70, 75);
  const title = txt("precios", 40, "mono", INK);
  title.position.set(130, 54);
  bg.rect(40, 140, w - 80, 4).fill({ color: INK, alpha: 0.4 });
  paper.addChild(bg, ic, title);
  const lines = rows.map((r, i) => {
    const yy = 170 + i * rowH;
    const l = txt(r.label, 34, "mono", INK, { wrap: 330 });
    l.position.set(40, yy + 22);
    const v = txt(r.text, 84, "display", i === rows.length - 1 ? o.accent : INK);
    v.anchor.set(1, 0);
    v.position.set(w - 40, yy);
    const dots = new Graphics();
    for (let dx = 40 + l.width + 14; dx < w - 60 - v.width; dx += 18) dots.circle(dx, yy + 62, 3).fill({ color: INK, alpha: 0.5 });
    paper.addChild(dots, l, v);
    return [dots, l, v];
  });
  const m = new Graphics().rect(x - 60, slotY, w + 120, 1300).fill(WHITE);
  paper.mask = m;
  o.layer.addChild(paper, m, slot);
  return (f) => {
    const k = easeInOut(prog(f, at, 16 + rows.length * 8));
    paper.position.set(x, slotY - h - 30 + (h + 50) * k + Math.sin(f * 2) * (k < 1 && k > 0 ? 2 : 0));
    lines.forEach((ls, i) => ls.forEach((it) => (it.alpha = ease(prog(f, at + 10 + i * 8, 6)))));
  };
}

// ── Nivel de alerta: escala de cuatro colores con el nivel encendido ─────
const LEVELS: [string, number][] = [["verde", GREEN], ["amarilla", AMBER], ["naranja", ORANGE], ["roja", RED]];
function alertlevel(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ level: string; at?: number; icon_file?: string; label?: string }>(g);
  const at = d.at ?? 4;
  const li = Math.max(0, LEVELS.findIndex(([n]) => n === d.level));
  const col = LEVELS[li][1];
  const gap = 12;
  const sw = (SW - gap * 3) / 4;
  const y = 800;
  const ic = emoji(o, d.icon_file, 170);
  ic.position.set(CX, 470);
  const head = txt(`alerta ${d.level}`, 150, "display", col === AMBER ? AMBER : WHITE, { shadow: true });
  if (head.width > SW) head.style.fontSize = Math.floor(150 * (SW / head.width));
  head.anchor.set(0.5, 0);
  head.position.set(CX, 570);
  const glow = glowOf(head, col, 34);
  glow.position.copyFrom(head.position);
  const segs = new Graphics();
  const tri = new Graphics().poly([-30, 0, 30, 0, 0, 40]).fill(WHITE);
  const names = LEVELS.map(([n], i) => {
    const t = txt(n, 28, "mono", i === li ? WHITE : BONE);
    t.anchor.set(0.5, 0);
    t.position.set(SAFE.left + i * (sw + gap) + sw / 2, y + 150);
    return t;
  });
  const label = txt(d.label ?? "", 50, "serif", BONE, { wrap: SW, align: "center" });
  label.anchor.set(0.5, 0);
  label.position.set(CX, y + 220);
  o.layer.addChild(segs, tri, ic, glow, head, ...names, label);
  return (f) => {
    const k = easeInOut(prog(f, at + 4, 18));
    segs.clear();
    LEVELS.forEach(([, c], i) => {
      const on = i === li;
      const pulse = on && k >= 1 ? 0.5 + 0.5 * Math.abs(Math.sin((f - at) / 7)) : 0;
      const x = SAFE.left + i * (sw + gap);
      if (on && k >= 1) segs.roundRect(x - 10, y - 10, sw + 20, 140, 22).fill({ color: c, alpha: 0.35 * pulse });
      segs.roundRect(x, y, sw, 120, 16).fill({ color: c, alpha: on ? (k >= 1 ? 1 : 0.4) : 0.22 });
    });
    const target = SAFE.left + li * (sw + gap) + sw / 2;
    tri.position.set(SAFE.left + sw / 2 + (target - SAFE.left - sw / 2) * k, y - 54);
    tri.alpha = ease(prog(f, at, 6));
    ic.scale.set((170 / 256) * spring(prog(f, at - 2, 14)));
    const hk = ease(prog(f, at + 20, 10));
    head.alpha = hk;
    glow.alpha = hk * (0.6 + 0.4 * Math.sin(f / 6));
    names.forEach((t) => (t.alpha = ease(prog(f, at + 2, 8))));
    label.alpha = ease(prog(f, at + 28, 10));
  };
}

// ── Sitio web: navegador que escribe la dirección y carga ────────────────
function web(o: PO, g: GraphicT): PixiUpdate {
  const d = D<{ url?: string; label?: string; at?: number; icon_file?: string }>(g);
  const at = d.at ?? 4;
  const url = String(d.url ?? "");
  const x = SAFE.left;
  const y = 470;
  const w = SW;
  const h = 620;
  const win = new Container();
  const frame = new Graphics()
    .roundRect(0, 0, w, h, 28)
    .fill(BONE)
    .roundRect(0, 0, w, 96, 28)
    .fill(0xd9d4ca)
    .rect(0, 60, w, 36)
    .fill(0xd9d4ca)
    .circle(42, 48, 14)
    .fill(0xff5f57)
    .circle(84, 48, 14)
    .fill(0xffbd2e)
    .circle(126, 48, 14)
    .fill(0x28c840)
    .roundRect(166, 20, w - 196, 56, 28)
    .fill(WHITE);
  const lock = new Graphics().roundRect(190, 42, 22, 18, 4).fill(GREEN).arc(201, 42, 8, Math.PI, 0).stroke({ width: 4, color: GREEN });
  const addr = txt("", url.length > 34 ? 24 : 30, "mono", INK);
  addr.anchor.set(0, 0.5);
  addr.position.set(226, 49);
  const load = new Graphics();
  const ic = emoji(o, d.icon_file, 210);
  ic.position.set(w / 2, 280);
  const body = txt(d.label || url.split("/")[0].replace(/^www\./, ""), 74, "display", INK, { wrap: w - 100, align: "center" });
  if (body.width > w - 100) body.scale.set((w - 100) / body.width);
  body.anchor.set(0.5, 0);
  body.position.set(w / 2, 420);
  win.addChild(frame, lock, addr, load, ic, body);
  win.position.set(x, y);
  const cursor = new Graphics().poly([0, 0, 0, 64, 18, 48, 32, 78, 44, 72, 30, 44, 54, 44]).fill(WHITE).stroke({ width: 4, color: INK });
  const click = new Graphics();
  o.layer.addChild(win, click, cursor);
  const last = { v: "" };
  const typeAt = at + 10;
  const per = url ? Math.max(0.6, 26 / Math.max(1, url.length)) : 0;
  const doneAt = typeAt + url.length * per;
  return (f) => {
    const k = ease(prog(f, at, 12));
    win.alpha = k;
    win.y = y + (1 - k) * 80;
    setText(addr, url.slice(0, Math.max(0, Math.floor((f - typeAt) / Math.max(per, 0.01)))), last);
    const lk = easeInOut(prog(f, doneAt + 2, 12));
    load.clear().rect(0, 96, w * lk, 8).fill({ color: o.accent, alpha: lk < 1 ? 1 : 1 - prog(f, doneAt + 14, 6) });
    const bk = ease(prog(f, doneAt + 8, 10));
    ic.scale.set((210 / 256) * spring(prog(f, doneAt + 8, 14)));
    body.alpha = bk;
    const ck = easeInOut(prog(f, at + 2, 10));
    const cx = x + 400 + (1 - ck) * 300;
    const cy = y + 60 + (1 - ck) * 500;
    cursor.position.set(cx, cy);
    cursor.alpha = k * (1 - prog(f, doneAt + 20, 8));
    const cp = prog(f, at + 12, 12);
    click.clear();
    if (cp > 0 && cp < 1) click.circle(cx + 4, cy + 4, 20 + 60 * cp).stroke({ width: 5, color: o.accent, alpha: 1 - cp });
  };
}

export const PIXI_GRAPHICS2: Record<string, (o: PO, g: GraphicT) => PixiUpdate> = {
  fraction,
  delta,
  progress,
  score,
  rank,
  phone,
  checklist,
  weekdays,
  minmax,
  gauge,
  raingauge,
  distance,
  route,
  timeline,
  duration,
  receipt,
  alertlevel,
  web,
};
