// Escena PixiJS: material documental con cámara 2.5D + efectos gráficos.
//
// Todo se recalcula desde el frame (sin integrar estado): una partícula i en el
// frame f tiene siempre la misma posición, en preview y en render paralelo.
import {
  Application,
  BlurFilter,
  ColorMatrixFilter,
  Container,
  DisplacementFilter,
  Graphics,
  PerspectiveMesh,
  Sprite,
  Texture,
} from "pixi.js";
import type { FxT, MediaT, SceneT, ThemeT } from "../schema";
import { clamp01, ease, easeInOut, hash, prog, rr } from "../rand";
import { cloudTexture, glowTexture, gradientTexture, noiseTexture } from "./textures";
import type { PixiUpdate } from "./PixiStage";

export type Box = { x: number; y: number; w: number; h: number };
type Cam = { zoom: number; fx: number; fy: number; yaw: number; pitch: number; px: number; py: number };

const D = 1700; // distancia de cámara (perspectiva)

function rot(x: number, y: number, yaw: number, pitch: number): [number, number] {
  // rotación alrededor de Y (yaw) y de X (pitch) con proyección en perspectiva
  const x1 = x * Math.cos(yaw);
  const z1 = x * Math.sin(yaw);
  const y2 = y * Math.cos(pitch) - z1 * Math.sin(pitch);
  const z2 = y * Math.sin(pitch) + z1 * Math.cos(pitch);
  const s = D / (D + z2);
  return [x1 * s, y2 * s];
}

// Encuadre "cover" con punto focal y cámara: devuelve las 4 esquinas en pantalla.
function corners(m: MediaT, box: Box, cam: Cam): number[] {
  const scale = Math.max(box.w / m.w, box.h / m.h) * cam.zoom * 1.06; // 6 % de reserva para el giro
  const w = m.w * scale;
  const h = m.h * scale;
  const slackX = Math.max(0, w - box.w);
  const slackY = Math.max(0, h - box.h);
  const left = box.x - slackX * clamp01(cam.fx + cam.px) ;
  const top = box.y - slackY * clamp01(cam.fy + cam.py);
  const cx = box.x + box.w / 2;
  const cy = box.y + box.h / 2;
  const pts: [number, number][] = [
    [left, top],
    [left + w, top],
    [left + w, top + h],
    [left, top + h],
  ];
  return pts.flatMap(([x, y]) => {
    const [rx, ry] = rot(x - cx, y - cy, cam.yaw, cam.pitch);
    return [cx + rx, cy + ry];
  });
}

export function cameraFor(move: string, t: number, f: number, m: MediaT, seed: number): Cam {
  const base: Cam = { zoom: 1.04, fx: m.focusX, fy: m.focusY, yaw: 0, pitch: 0, px: 0, py: 0 };
  const e = easeInOut(t);
  switch (move) {
    case "crash": {
      const k = ease(prog(f, 0, 14));
      return { ...base, zoom: 1.42 - 0.32 * k + 0.06 * e, yaw: -0.05 * (1 - k) };
    }
    case "swing": {
      const dir = hash(3, seed) > 0.5 ? 1 : -1;
      return { ...base, zoom: 1.14 + 0.05 * e, yaw: dir * (-0.11 + 0.22 * e), pitch: 0.03 * Math.sin(e * Math.PI) };
    }
    case "drift": {
      const dir = hash(5, seed) > 0.5 ? 1 : -1;
      return { ...base, zoom: 1.12, px: dir * (-0.32 + 0.64 * e), py: 0 };
    }
    case "tilt":
      return { ...base, zoom: 1.16, pitch: 0.12 - 0.2 * e, py: -0.2 + 0.4 * e };
    case "detail":
      return { ...base, zoom: 1.85 + 0.18 * e };
    case "pull":
      return { ...base, zoom: 1.3 - 0.22 * e, yaw: 0.04 * (1 - e) };
    default: // push
      return { ...base, zoom: 1.04 + 0.13 * e };
  }
}

function grade(tone: string): ColorMatrixFilter {
  const cm = new ColorMatrixFilter();
  if (tone === "storm") {
    cm.saturate(-0.3, false);
    cm.contrast(0.2, true);
    cm.brightness(1.12, true);
    cm.tint(0xd2ddf2, true);
  } else if (tone === "heat" || tone === "fire") {
    cm.contrast(0.18, false);
    cm.tint(0xffd2a8, true);
    cm.saturate(0.12, true);
  } else if (tone === "soft") {
    cm.saturate(-0.15, false);
    cm.brightness(0.72, true);
  } else {
    cm.contrast(0.12, false);
    cm.saturate(0.08, true);
  }
  return cm;
}

type Ctx = { app: Application; W: number; H: number; seed: number; dur: number };

// ── Efectos ──────────────────────────────────────────────────────────────
function rain(ctx: Ctx, fx: FxT, layer: Container): PixiUpdate {
  const g = new Graphics();
  layer.addChild(g);
  const layers = [
    { n: 150, v: 34, len: 34, w: 1.4, a: 0.22 },
    { n: 120, v: 52, len: 58, w: 2.2, a: 0.32 },
    { n: 60, v: 86, len: 120, w: 3.4, a: 0.42 },
  ];
  const wind = 0.16;
  return (f) => {
    g.clear();
    const local = f - fx.from;
    if (local < 0 || f > fx.to) return;
    const fade = Math.min(prog(local, 0, 10), 1 - prog(f, fx.to - 10, 10));
    layers.forEach((L, li) => {
      const n = Math.round(L.n * fx.intensity);
      for (let i = 0; i < n; i++) {
        const k = li * 1000 + i;
        const span = ctx.H * 1.25;
        const y = ((hash(k, ctx.seed) * span + L.v * local) % span) - ctx.H * 0.12;
        const x = hash(k + 7, ctx.seed) * ctx.W * 1.3 - ctx.W * 0.2 + wind * y;
        g.moveTo(x, y).lineTo(x + wind * L.len, y + L.len);
      }
      g.stroke({ width: L.w, color: 0xdfe9f5, alpha: L.a * fade });
    });
    // salpicaduras del plano frontal sobre el piso
    for (let i = 0; i < 40 * fx.intensity; i++) {
      const period = 9 + Math.floor(hash(i + 500, ctx.seed) * 8);
      const ph = (local + Math.floor(hash(i + 600, ctx.seed) * period)) % period;
      const sx = hash(i + 700, ctx.seed) * ctx.W;
      const sy = ctx.H * (0.78 + 0.16 * hash(i + 800, ctx.seed));
      const r = 4 + ph * 2.2;
      g.ellipse(sx, sy, r, r * 0.28).stroke({ width: 1.6, color: 0xe8f0fa, alpha: 0.35 * (1 - ph / period) * fade });
    }
  };
}

function clouds(ctx: Ctx, fx: FxT, layer: Container): PixiUpdate {
  const sky = new Sprite(gradientTexture([[0, "rgba(6,10,20,0.78)"], [0.5, "rgba(10,16,30,0.3)"], [1, "rgba(10,16,30,0)"]]));
  sky.width = ctx.W;
  sky.height = ctx.H * 0.42;
  layer.addChild(sky);
  const items = Array.from({ length: 6 }, (_, i) => {
    const s = new Sprite(cloudTexture(ctx.seed * 13 + i, 900, 420, true));
    s.anchor.set(0.5);
    s.scale.set(1.1 + hash(i + 40, ctx.seed) * 0.9);
    layer.addChild(s);
    return { s, x0: hash(i, ctx.seed) * ctx.W * 1.4 - ctx.W * 0.2, y: 60 + hash(i + 20, ctx.seed) * 380, v: 0.4 + hash(i + 30, ctx.seed) * 1.1 };
  });
  return (f) => {
    const local = f - fx.from;
    const on = local >= 0 && f <= fx.to;
    const a = on ? Math.min(prog(local, 0, 14), 1 - prog(f, fx.to - 8, 8)) * fx.intensity : 0;
    sky.alpha = a;
    items.forEach(({ s, x0, y, v }) => {
      s.alpha = a * 0.7;
      s.x = x0 + v * local;
      s.y = y + Math.sin(local / 40 + x0) * 6;
    });
  };
}

function boltPath(seed: number, x0: number, y0: number, y1: number): [number, number][][] {
  const main: [number, number][] = [[x0, y0]];
  let x = x0;
  const steps = 22;
  for (let i = 1; i <= steps; i++) {
    x += rr(i, seed, -38, 38);
    main.push([x, y0 + ((y1 - y0) * i) / steps]);
  }
  const out = [main];
  for (let b = 0; b < 3; b++) {
    const at = 5 + Math.floor(hash(b + 90, seed) * 12);
    const [bx, by] = main[at];
    const br: [number, number][] = [[bx, by]];
    let cx = bx;
    const dir = hash(b + 95, seed) > 0.5 ? 1 : -1;
    for (let i = 1; i <= 8; i++) {
      cx += dir * rr(i + b * 20, seed + 3, 6, 30);
      br.push([cx, by + i * 26]);
    }
    out.push(br);
  }
  return out;
}

function lightning(ctx: Ctx, fx: FxT, layer: Container): PixiUpdate {
  const glow = new Graphics();
  glow.filters = [new BlurFilter({ strength: 14, quality: 4 })];
  const core = new Graphics();
  const flash = new Sprite(Texture.WHITE);
  flash.width = ctx.W;
  flash.height = ctx.H;
  flash.blendMode = "add";
  flash.tint = 0xcfe0ff;
  layer.addChild(flash, glow, core);
  const at = fx.at ?? fx.from;
  const paths = boltPath(ctx.seed + at, ctx.W * (0.42 + 0.3 * hash(at, ctx.seed)), 300, ctx.H * 0.6);
  return (f) => {
    glow.clear();
    core.clear();
    const k = f - at;
    // un único destello que decae (sin estrobo)
    flash.alpha = k >= 0 && k < 14 ? 0.32 * Math.exp(-k / 3.2) * fx.intensity : 0;
    if (k < 0 || k > 16) return;
    const grow = clamp01((k + 1) / 3);
    const fade = k < 4 ? 1 : Math.exp(-(k - 4) / 3.5);
    paths.forEach((pth, pi) => {
      const n = Math.max(2, Math.ceil(pth.length * grow));
      const seg = pth.slice(0, n);
      [glow, core].forEach((g, gi) => {
        g.moveTo(seg[0][0], seg[0][1]);
        seg.slice(1).forEach(([x, y]) => g.lineTo(x, y));
        g.stroke({ width: (pi === 0 ? 5 : 2.4) * (gi === 0 ? 4 : 1), color: gi === 0 ? 0x9fc2ff : 0xffffff, alpha: fade * (gi === 0 ? 0.8 : 1) });
      });
    });
  };
}

function hail(ctx: Ctx, fx: FxT, layer: Container): PixiUpdate {
  const g = new Graphics();
  layer.addChild(g);
  const n = Math.round(80 * fx.intensity);
  return (f) => {
    g.clear();
    const local = f - fx.from;
    if (local < 0 || f > fx.to) return;
    for (let i = 0; i < n; i++) {
      const start = hash(i, ctx.seed + 11) * Math.max(1, fx.to - fx.from - 20);
      const t = local - start;
      if (t < 0) continue;
      const x = hash(i + 50, ctx.seed + 11) * ctx.W;
      const ground = ctx.H * (0.8 + 0.1 * hash(i + 90, ctx.seed + 11));
      const v = 46 + 30 * hash(i + 120, ctx.seed + 11);
      const r = 5 + 7 * hash(i + 150, ctx.seed + 11);
      const hitT = (ground + 40) / v;
      let y: number;
      let a = 0.9;
      if (t < hitT) y = -40 + v * t;
      else {
        const b = t - hitT; // rebote parabólico corto
        const hgt = 36 + 50 * hash(i + 180, ctx.seed + 11);
        y = ground - Math.max(0, hgt * Math.sin((Math.PI * b) / 12)) * (b < 12 ? 1 : 0);
        a = 0.9 * (1 - clamp01((b - 12) / 14));
      }
      if (a <= 0) continue;
      g.circle(x + (t >= hitT ? (t - hitT) * 1.5 : 0), y, r).fill({ color: 0xf4f8ff, alpha: a });
      g.circle(x - r * 0.3, y - r * 0.3, r * 0.35).fill({ color: 0xffffff, alpha: a });
    }
  };
}

function embers(ctx: Ctx, fx: FxT, layer: Container): PixiUpdate {
  const tex = glowTexture(64, "255,190,120");
  const n = Math.round(110 * fx.intensity);
  const sprites = Array.from({ length: n }, () => {
    const s = new Sprite(tex);
    s.anchor.set(0.5);
    s.blendMode = "add";
    layer.addChild(s);
    return s;
  });
  const colors = [0xff7a1a, 0xffb347, 0xff3b1f, 0xffd27a];
  return (f) => {
    const local = f - fx.from;
    const on = local >= 0 && f <= fx.to;
    const fade = on ? Math.min(prog(local, 0, 12), 1 - prog(f, fx.to - 10, 10)) : 0;
    sprites.forEach((s, i) => {
      const life = 70 + 60 * hash(i, ctx.seed + 21);
      const ph = (local + hash(i + 9, ctx.seed + 21) * life) % life;
      const u = ph / life;
      s.x = hash(i + 33, ctx.seed + 21) * ctx.W + Math.sin((ph + i * 13) / 11) * 26;
      s.y = ctx.H * (1.02 - u * 0.75);
      const size = 0.18 + 0.5 * hash(i + 44, ctx.seed + 21);
      s.scale.set(size * (1 - u * 0.6));
      s.tint = colors[i % colors.length];
      s.alpha = fade * (1 - u) * (0.6 + 0.4 * Math.sin(ph * 0.9 + i));
    });
  };
}

function dust(ctx: Ctx, fx: FxT, layer: Container): PixiUpdate {
  const tex = glowTexture(64, "255,244,230");
  const n = Math.round(36 * fx.intensity);
  const sprites = Array.from({ length: n }, () => {
    const s = new Sprite(tex);
    s.anchor.set(0.5);
    s.blendMode = "screen";
    layer.addChild(s);
    return s;
  });
  return (f) => {
    const local = f - fx.from;
    const on = local >= 0 && f <= fx.to;
    const fade = on ? Math.min(prog(local, 0, 15), 1 - prog(f, fx.to - 10, 10)) : 0;
    sprites.forEach((s, i) => {
      const depth = 0.3 + hash(i + 5, ctx.seed + 31);
      s.x = (hash(i, ctx.seed + 31) * ctx.W + local * 0.8 * depth) % ctx.W;
      s.y = hash(i + 1, ctx.seed + 31) * ctx.H - local * 0.5 * depth;
      s.scale.set(depth * 1.6);
      s.alpha = fade * 0.12 * depth;
    });
  };
}

function sweep(ctx: Ctx, fx: FxT, layer: Container, accent: number): PixiUpdate {
  const bar = new Sprite(gradientTexture([[0, "rgba(255,255,255,0)"], [0.5, "rgba(255,255,255,0.9)"], [1, "rgba(255,255,255,0)"]], 8, 256));
  bar.anchor.set(0.5);
  bar.blendMode = "add";
  bar.width = ctx.H * 1.6;
  bar.height = 260;
  bar.rotation = -Math.PI / 3.2;
  bar.tint = accent;
  layer.addChild(bar);
  return (f) => {
    const k = prog(f, fx.at ?? fx.from, 18);
    bar.visible = k > 0 && k < 1;
    bar.x = -300 + (ctx.W + 600) * easeInOut(k);
    bar.y = ctx.H * 0.45;
    bar.alpha = 0.35 * fx.intensity * Math.sin(Math.PI * k);
  };
}

function beacon(ctx: Ctx, fx: FxT, layer: Container): PixiUpdate {
  const tex = glowTexture(256, "255,255,255");
  const a = new Sprite(tex);
  const b = new Sprite(tex);
  [a, b].forEach((s) => {
    s.anchor.set(0.5);
    s.blendMode = "add";
    s.scale.set(7);
    layer.addChild(s);
  });
  a.tint = 0xff2a2a;
  b.tint = fx.at === 1 ? 0x2a6bff : 0xff7a1a; // azul sólo si hay intervención policial
  return (f) => {
    const local = f - fx.from;
    const on = local >= 0 && f <= fx.to;
    const fade = on ? Math.min(prog(local, 0, 10), 1 - prog(f, fx.to - 10, 10)) : 0;
    const ph = (local / 30) * Math.PI * 2; // un ciclo por segundo, suave (no estrobo)
    a.position.set(-40, ctx.H * 0.1);
    b.position.set(ctx.W + 40, ctx.H * 0.1);
    a.alpha = fade * fx.intensity * (0.18 + 0.16 * Math.max(0, Math.sin(ph)));
    b.alpha = fade * fx.intensity * (0.18 + 0.16 * Math.max(0, -Math.sin(ph)));
  };
}


// ── Ornamentos de fondo para escenas de datos (PixiJS, nunca CSS) ─────────
// Bokeh: discos luminosos en tres profundidades que derivan y respiran.
function bokeh(ctx: Ctx, layer: Container, accent: number): PixiUpdate {
  const tex = glowTexture(128, "255,255,255");
  const n = 26;
  const ps = Array.from({ length: n }, (_, i) => {
    const s = new Sprite(tex);
    s.anchor.set(0.5);
    s.blendMode = "add";
    s.tint = i % 3 === 0 ? accent : i % 3 === 1 ? 0xffd9a0 : 0x8fb4ff;
    layer.addChild(s);
    return s;
  });
  return (f) => {
    ps.forEach((s, i) => {
      const depth = 0.4 + hash(i + 2, ctx.seed + 61);
      s.x = (hash(i, ctx.seed + 61) * ctx.W + f * 1.4 * depth + Math.sin(f / 37 + i) * 40) % (ctx.W + 200) - 100;
      s.y = hash(i + 1, ctx.seed + 61) * ctx.H - f * 0.9 * depth + Math.cos(f / 29 + i) * 30;
      s.y = ((s.y % ctx.H) + ctx.H) % ctx.H;
      s.scale.set(1.2 + 2.6 * depth);
      s.alpha = (0.05 + 0.1 * depth) * (0.7 + 0.3 * Math.sin(f / 13 + i * 2));
    });
  };
}

// Anillos de energía segmentados que giran detrás del dato.
function energyRings(ctx: Ctx, layer: Container, accent: number, cy: number): PixiUpdate {
  const g = new Graphics();
  g.blendMode = "add";
  layer.addChild(g);
  return (f) => {
    g.clear();
    const k = ease(prog(f, 0, 20));
    const cx = ctx.W / 2;
    [[330, 14, 0.012, accent, 0.7], [400, 4, -0.02, 0xffffff, 0.35], [470, 22, 0.007, accent, 0.25]].forEach(([r, segs, sp, col, a], j) => {
      const n = segs as number;
      for (let i = 0; i < n; i++) {
        const a0 = (i / n) * Math.PI * 2 + f * (sp as number) + j;
        const a1 = a0 + (Math.PI * 2) / n * 0.62;
        g.arc(cx, cy, (r as number) * (0.6 + 0.4 * k), a0, a1).stroke({ width: j === 1 ? 3 : 10, color: col as number, alpha: (a as number) * k });
        g.moveTo(cx + Math.cos(a1 + 0.2) * (r as number), cy + Math.sin(a1 + 0.2) * (r as number));
      }
    });
  };
}

// Formas geométricas que flotan y giran (triángulos, cruces, círculos).
function shapes(ctx: Ctx, layer: Container, accent: number): PixiUpdate {
  const items = Array.from({ length: 12 }, (_, i) => {
    const g = new Graphics();
    const kind = i % 3;
    const col = i % 2 ? accent : 0xffffff;
    if (kind === 0) g.poly([0, -34, 30, 18, -30, 18]).stroke({ width: 5, color: col });
    else if (kind === 1) g.rect(-26, -5, 52, 10).rect(-5, -26, 10, 52).fill(col);
    else g.circle(0, 0, 24).stroke({ width: 5, color: col });
    layer.addChild(g);
    return g;
  });
  return (f) => {
    items.forEach((g, i) => {
      const k = ease(prog(f, 3 + i * 2, 14));
      g.x = hash(i, ctx.seed + 71) * ctx.W;
      g.y = (hash(i + 1, ctx.seed + 71) * ctx.H - f * (0.6 + hash(i + 2, ctx.seed + 71)) + ctx.H) % ctx.H;
      g.rotation = f * 0.03 * (i % 2 ? 1 : -1) + i;
      g.scale.set(k * (0.7 + hash(i + 3, ctx.seed + 71)));
      g.alpha = 0.32 * k;
    });
  };
}

// Piso en perspectiva que avanza hacia la cámara.
function floor(ctx: Ctx, layer: Container, accent: number): PixiUpdate {
  const g = new Graphics();
  layer.addChild(g);
  const hz = ctx.H * 0.58;
  return (f) => {
    g.clear();
    const cx = ctx.W / 2;
    for (let i = -14; i <= 14; i++) g.moveTo(cx + i * 40, hz).lineTo(cx + i * 520, ctx.H + 40);
    g.stroke({ width: 2, color: accent, alpha: 0.35 });
    for (let j = 0; j < 14; j++) {
      const z = ((j + (f * 0.06) % 1) / 14);
      const y = hz + (ctx.H - hz) * z * z;
      g.moveTo(0, y).lineTo(ctx.W, y);
    }
    g.stroke({ width: 2, color: 0xffffff, alpha: 0.18 });
    g.rect(0, hz - 2, ctx.W, 4).fill({ color: accent, alpha: 0.8 });
  };
}

// Trama de semitono que se desplaza (textura de impresión sobre el duotono).
function halftone(ctx: Ctx, layer: Container): PixiUpdate {
  const g = new Graphics();
  layer.addChild(g);
  const step = 26;
  for (let y = 0; y < ctx.H + step; y += step)
    for (let x = 0; x < ctx.W + step; x += step) {
      const r = 2 + 5 * (y / ctx.H);
      g.circle(x + ((y / step) % 2) * (step / 2), y, r);
    }
  g.fill({ color: 0x000000, alpha: 0.35 });
  return (f) => {
    g.y = -((f * 0.8) % (step * 2));
  };
}

// Patrón de fondo por sección (identidad): no todas las notas tienen el mismo fondo.
function pattern(ctx: Ctx, layer: Container, kind: string, accent: number, second: number): PixiUpdate {
  const g = new Graphics();
  layer.addChild(g);
  const { W, H } = ctx;
  return (f) => {
    g.clear();
    if (kind === "hazard") {
      const off = (f * 2) % 160;
      for (let x = -H; x < W + H; x += 160) g.poly([x + off, 0, x + off + 60, 0, x + off + 60 - H * 0.5, H, x + off - H * 0.5, H]).fill({ color: accent, alpha: 0.06 });
    } else if (kind === "blueprint") {
      const off = (f * 0.6) % 120;
      for (let x = -120; x <= W + 120; x += 30) g.moveTo(x + off, 0).lineTo(x + off, H);
      for (let y = -120; y <= H + 120; y += 30) g.moveTo(0, y + off).lineTo(W, y + off);
      g.stroke({ width: 1, color: second, alpha: 0.06 });
      for (let x = -120; x <= W + 120; x += 120) g.moveTo(x + off, 0).lineTo(x + off, H);
      for (let y = -120; y <= H + 120; y += 120) g.moveTo(0, y + off).lineTo(W, y + off);
      g.stroke({ width: 2, color: accent, alpha: 0.14 });
    } else if (kind === "receipt") {
      const off = (f * 1.2) % 70;
      for (let y = -70; y < H + 70; y += 70) for (let x = 40; x < W; x += 28) g.rect(x, y + off, 14, 3);
      g.fill({ color: second, alpha: 0.12 });
      for (let y = -70; y < H + 70; y += 210) g.rect(0, y + off + 30, W, 2).fill({ color: accent, alpha: 0.25 });
    } else if (kind === "plus") {
      const off = (f * 0.8) % 110;
      for (let y = -110; y < H + 110; y += 110)
        for (let x = 0; x < W + 110; x += 110) {
          const px = x + ((y / 110) % 2 ? 55 : 0);
          const py = y + off;
          const s = 12 + 4 * Math.sin(f / 15 + x + y);
          g.rect(px - s, py - 4, 2 * s, 8).rect(px - 4, py - s, 8, 2 * s);
        }
      g.fill({ color: second, alpha: 0.1 });
    } else if (kind === "notebook") {
      const off = (f * 0.7) % 56;
      for (let y = -56; y < H + 56; y += 56) g.moveTo(0, y + off).lineTo(W, y + off);
      g.stroke({ width: 2, color: second, alpha: 0.12 });
      g.rect(120, 0, 4, H).fill({ color: accent, alpha: 0.4 });
    } else if (kind === "topo") {
      for (let r = 1; r < 14; r++) {
        g.moveTo(W * 0.7 + r * 90, H * 0.4);
        for (let a = 0; a <= 64; a++) {
          const th = (a / 64) * Math.PI * 2;
          const rr2 = r * 90 * (1 + 0.08 * Math.sin(th * 3 + r + f / 40));
          g.lineTo(W * 0.7 + Math.cos(th) * rr2, H * 0.4 + Math.sin(th) * rr2);
        }
      }
      g.stroke({ width: 2, color: accent, alpha: 0.14 });
    } else if (kind === "dots") {
      for (let y = 0; y < H; y += 70)
        for (let x = 0; x < W; x += 70) g.circle(x + ((y / 70) % 2 ? 35 : 0), y, 4 + 4 * (0.5 + 0.5 * Math.sin(f / 10 + x * 0.01 + y * 0.013)));
      g.fill({ color: second, alpha: 0.12 });
    } else if (kind === "sky") {
      g.rect(0, 0, W, H * 0.6).fill({ color: second, alpha: 0.08 });
    }
  };
}

// ── Composición de la escena ─────────────────────────────────────────────
export function buildPixiScene(opts: {
  scene: SceneT;
  media: MediaT[];
  seed: number;
  accent: string;
  theme: ThemeT;
}): (app: Application, tex: Record<string, Texture>) => PixiUpdate {
  return (app, tex) => {
    const W = app.screen.width;
    const H = app.screen.height;
    const { scene, media } = opts;
    const ctx: Ctx = { app, W, H, seed: opts.seed + scene.beat * 101, dur: scene.dur };
    const accent = parseInt(opts.accent.replace("#", ""), 16);
    const second = parseInt(opts.theme.second.replace("#", ""), 16);
    const baseCol = parseInt(opts.theme.base.replace("#", ""), 16);
    const energy = opts.theme.energy;
    const byId = Object.fromEntries(media.map((m) => [m.id, m]));
    const updates: PixiUpdate[] = [];

    const mediaLayer = new Container();
    const fxBack = new Container();
    app.stage.addChild(mediaLayer, fxBack);
    mediaLayer.filters = [grade(scene.tone)];

    const photos = scene.media.filter((m) => byId[m.id]?.kind === "photo" && tex[m.id]);
    const bgLayouts = ["glass", "datahero", "map", "cta", "steps"];
    if (bgLayouts.includes(scene.layout)) {
      // Fondo de las escenas de datos, en tres tratamientos que el plan rota:
      // blur (foto real desenfocada), duo (foto nítida en duotono) e ink (retícula de tinta animada, sin foto).
      const bgKind = photos[0]?.framing === "duo" || photos[0]?.framing === "ink" ? photos[0].framing : photos.length ? "blur" : "ink";
      if (bgKind !== "ink" && photos.length) {
        const m = byId[photos[0].id];
        const mesh = new PerspectiveMesh({ texture: tex[m.id], verticesX: 10, verticesY: 10 });
        if (bgKind === "blur") {
          mesh.filters = [new BlurFilter({ strength: 26, quality: 4 })];
          mesh.alpha = 0.75;
        } else {
          const duo = new ColorMatrixFilter();
          duo.desaturate();
          duo.contrast(0.35, true);
          duo.tint(accent, true);
          mesh.filters = [duo];
        }
        mediaLayer.addChild(mesh);
        const dim = new Sprite(Texture.WHITE);
        dim.width = W;
        dim.height = H;
        dim.tint = baseCol;
        dim.alpha = bgKind === "blur" ? 0.5 : 0.62;
        mediaLayer.addChild(dim);
        updates.push((f) => {
          const c = corners(m, { x: 0, y: 0, w: W, h: H }, cameraFor(bgKind === "duo" ? "drift" : "push", f / scene.dur, f, m, ctx.seed));
          mesh.setCorners(...(c as [number, number, number, number, number, number, number, number]));
        });
      } else {
        const base = new Sprite(Texture.WHITE);
        base.width = W;
        base.height = H;
        base.tint = baseCol;
        const grid = new Graphics();
        const glowA = new Sprite(glowTexture(256, "255,255,255"));
        const glowB = new Sprite(glowTexture(256, "255,255,255"));
        glowA.tint = accent;
        glowB.tint = second;
        [glowA, glowB].forEach((g) => {
          g.anchor.set(0.5);
          g.scale.set(6);
          g.blendMode = "add";
        });
        // La retícula de "monitor" es del registro urgente; lo informativo queda en color liso con luz.
        grid.visible = opts.theme.register !== "informativo";
        mediaLayer.addChild(base, glowA, glowB, grid);
        updates.push((f) => {
          grid.clear();
          const step = 96;
          const off = (f * 1.6) % step;
          for (let x = -step; x <= W + step; x += step) grid.moveTo(x + off * 0.5, 0).lineTo(x + off * 0.5, H);
          for (let y = -step; y <= H + step; y += step) grid.moveTo(0, y + off).lineTo(W, y + off);
          grid.stroke({ width: 1.5, color: 0xffffff, alpha: 0.07 });
          glowA.position.set(W * (0.2 + 0.1 * Math.sin(f / 40)), H * 0.3);
          glowB.position.set(W * (0.85 - 0.1 * Math.sin(f / 50)), H * 0.75);
          glowA.alpha = 0.35;
          glowB.alpha = 0.25;
        });
      }
      // Ornamentos PixiJS por encima del fondo y debajo de los gráficos.
      const orn = new Container();
      fxBack.addChild(orn);
      updates.push(bokeh(ctx, orn, accent));
      updates.push(pattern(ctx, orn, opts.theme.pattern, accent, second));
      if (energy >= 0.6 && (scene.layout === "datahero" || scene.layout === "glass")) {
        const cy = scene.layout === "datahero" ? 640 : 700;
        updates.push(energyRings(ctx, orn, accent, cy));
      }
      if (energy >= 0.6 && (scene.layout === "steps" || scene.layout === "glass")) updates.push(shapes(ctx, orn, accent));
      if (bgKind === "ink" && opts.theme.register !== "informativo") updates.push(floor(ctx, mediaLayer, accent));
      if (bgKind === "duo") updates.push(halftone(ctx, mediaLayer));
    } else if (photos.length && scene.layout === "split") {
      const boxes: Box[] = [
        { x: 0, y: 0, w: W, h: H * 0.56 },
        { x: 0, y: H * 0.44, w: W, h: H * 0.56 },
      ];
      photos.slice(0, 2).forEach((ref, i) => {
        const m = byId[ref.id];
        const holder = new Container();
        const mesh = new PerspectiveMesh({ texture: tex[m.id], verticesX: 10, verticesY: 10 });
        const mask = new Graphics();
        holder.addChild(mesh);
        holder.mask = mask;
        mediaLayer.addChild(holder, mask);
        const edge = new Graphics();
        mediaLayer.addChild(edge);
        updates.push((f) => {
          const t = f / scene.dur;
          const enter = ease(prog(f, i * 6, 16));
          const tilt = 90 + 60 * Math.sin(t * Math.PI * 0.8); // divisor diagonal que se mueve
          const mid = H * 0.5;
          mask.clear();
          if (i === 0) mask.poly([0, 0, W, 0, W, mid - tilt, 0, mid + tilt]).fill(0xffffff);
          else mask.poly([0, mid + tilt, W, mid - tilt, W, H, 0, H]).fill(0xffffff);
          holder.x = (i === 0 ? -1 : 1) * W * (1 - enter);
          const c = corners(m, boxes[i], cameraFor(ref.move, t, f, m, ctx.seed + i));
          mesh.setCorners(...(c as [number, number, number, number, number, number, number, number]));
          edge.clear();
          if (i === 1) edge.moveTo(0, mid + tilt).lineTo(W, mid - tilt).stroke({ width: 10, color: accent, alpha: enter });
        });
      });
    } else if (photos.length && scene.layout === "collage") {
      const m0 = byId[photos[0].id];
      const bg = new PerspectiveMesh({ texture: tex[m0.id], verticesX: 6, verticesY: 6 });
      bg.filters = [new BlurFilter({ strength: 30, quality: 4 })];
      bg.alpha = 0.55;
      mediaLayer.addChild(bg);
      updates.push((f) => {
        const c = corners(m0, { x: 0, y: 0, w: W, h: H }, cameraFor("push", f / scene.dur, f, m0, ctx.seed));
        bg.setCorners(...(c as [number, number, number, number, number, number, number, number]));
      });
      const slots = [
        { x: 70, y: 330, w: 640, h: 520, r: -0.05, from: [-1, 0] },
        { x: 380, y: 720, w: 640, h: 500, r: 0.04, from: [1, 0] },
        { x: 120, y: 1080, w: 560, h: 380, r: -0.02, from: [0, 1] },
      ];
      photos.slice(0, 3).forEach((ref, i) => {
        const m = byId[ref.id];
        const s = slots[i];
        const card = new Container();
        const shadow = new Graphics().roundRect(14, 22, s.w, s.h, 6).fill({ color: 0x000000, alpha: 0.45 });
        shadow.filters = [new BlurFilter({ strength: 18 })];
        const frame = new Graphics().rect(-10, -10, s.w + 20, s.h + 20).fill(0xf3efe6);
        const mesh = new PerspectiveMesh({ texture: tex[m.id], verticesX: 6, verticesY: 6 });
        const mask = new Graphics().rect(0, 0, s.w, s.h).fill(0xffffff);
        const inner = new Container();
        inner.addChild(mesh);
        inner.mask = mask;
        card.addChild(shadow, frame, inner, mask);
        card.pivot.set(s.w / 2, s.h / 2);
        mediaLayer.addChild(card);
        updates.push((f) => {
          const k = ease(prog(f, 4 + i * 9, 16));
          card.x = s.x + s.w / 2 + s.from[0] * W * (1 - k);
          card.y = s.y + s.h / 2 + s.from[1] * H * 0.6 * (1 - k);
          card.rotation = s.r * (0.4 + 0.6 * k) + 0.002 * Math.sin(f / 20 + i);
          card.scale.set(1 + 0.03 * (f / scene.dur));
          const c = corners(m, { x: 0, y: 0, w: s.w, h: s.h }, cameraFor(ref.move, f / scene.dur, f, m, ctx.seed + i));
          mesh.setCorners(...(c as [number, number, number, number, number, number, number, number]));
        });
      });
    } else if (photos.length) {
      // hero / detail / storm: pantalla completa con cámara 2.5D; varias tomas
      // sucesivas (cortes en pausas de la voz) con un golpe de zoom en el corte.
      const shots = photos.map((ref, k) => ({ ref, start: ref.from ?? 0, end: photos[k + 1]?.from ?? scene.dur }));
      shots.forEach(({ ref, start, end }, k) => {
        const m = byId[ref.id];
        const mesh = new PerspectiveMesh({ texture: tex[m.id], verticesX: 16, verticesY: 16 });
        // Separación RGB en la entrada de cada toma (glitch de corte, 6 cuadros).
        const ghosts = [0xff2020, 0x20e0ff].map((tint) => {
          const gm = new PerspectiveMesh({ texture: tex[m.id], verticesX: 8, verticesY: 8 });
          gm.tint = tint;
          gm.blendMode = "add";
          return gm;
        });
        mediaLayer.addChild(mesh, ...ghosts);
        updates.push((f) => {
          const vis = f >= start && f < end + (k < shots.length - 1 ? 0 : 1);
          mesh.visible = vis;
          if (!vis) {
            ghosts.forEach((g) => (g.visible = false));
            return;
          }
          const lf = f - start;
          const cam = cameraFor(ref.move, lf / Math.max(1, end - start), lf, m, ctx.seed + k);
          cam.zoom *= 1 + 0.14 * energy * Math.exp(-lf / 3); // golpe de entrada (según la energía de la sección)
          const c = corners(m, { x: 0, y: 0, w: W, h: H }, cam) as [number, number, number, number, number, number, number, number];
          mesh.setCorners(...c);
          const gk = lf < 7 ? Math.exp(-lf / 2.2) : 0;
          ghosts.forEach((g, j) => {
            g.visible = opts.theme.glitch && gk > 0.02;
            if (!g.visible) return;
            const dx = (j ? -1 : 1) * 34 * gk;
            const dy = (j ? 1 : -1) * 8 * gk * Math.sin(lf * 3);
            g.setCorners(c[0] + dx, c[1] + dy, c[2] + dx, c[3] + dy, c[4] + dx, c[5] + dy, c[6] + dx, c[7] + dy);
            g.alpha = 0.45 * gk;
          });
        });
      });
    }

    // Reverberación térmica: desplazamiento con ruido que sube.
    const heat = scene.fx.find((x) => x.type === "heat");
    if (heat) {
      // Mapa de ruido 2× más alto que el cuadro: se desplaza hacia arriba sin quedarse sin borde.
      const noise = new Sprite(noiseTexture(ctx.seed));
      noise.width = W * 1.2;
      noise.height = H * 2;
      noise.renderable = false;
      app.stage.addChild(noise);
      const disp = new DisplacementFilter({ sprite: noise, scale: 0 });
      mediaLayer.filters = [...(mediaLayer.filters as never[]), disp];
      const warm = new Sprite(gradientTexture([[0, "rgba(255,120,30,0)"], [0.6, "rgba(255,110,20,0.25)"], [1, "rgba(255,70,10,0.55)"]]));
      warm.width = W;
      warm.height = H;
      warm.blendMode = "add";
      fxBack.addChild(warm);
      updates.push((f) => {
        const on = f >= heat.from && f <= heat.to;
        const k = on ? Math.min(prog(f, heat.from, 16), 1 - prog(f, heat.to - 10, 10)) : 0;
        noise.y = -((f * 4.2) % H);
        noise.x = -W * 0.1 + Math.sin(f / 23) * 12;
        disp.scale.x = 14 * heat.intensity * k;
        disp.scale.y = 26 * heat.intensity * k;
        warm.alpha = k * (0.75 + 0.25 * Math.sin(f / 9));
      });
    }

    const order: Record<string, number> = { clouds: 0, rain: 1, hail: 2, lightning: 3, embers: 4, dust: 5, sweep: 6 };
    [...scene.fx]
      .filter((x) => x.type !== "heat")
      .sort((a, b) => (order[a.type] ?? 9) - (order[b.type] ?? 9))
      .forEach((x) => {
        if (x.type === "rain") updates.push(rain(ctx, x, fxBack));
        else if (x.type === "clouds") updates.push(clouds(ctx, x, fxBack));
        else if (x.type === "lightning") updates.push(lightning(ctx, x, fxBack));
        else if (x.type === "hail") updates.push(hail(ctx, x, fxBack));
        else if (x.type === "embers") updates.push(embers(ctx, x, fxBack));
        else if (x.type === "dust") updates.push(dust(ctx, x, fxBack));
        else if (x.type === "sweep") updates.push(sweep(ctx, x, fxBack, accent));
        else if (x.type === "beacon") updates.push(beacon(ctx, x, fxBack));
      });

    // Entrada con latigazo: la escena llega desde un costado con desenfoque de movimiento.
    if (!["map", "cta"].includes(scene.layout) && scene.beat > 0) {
      const whip = new BlurFilter({ strengthX: 0, strengthY: 0, quality: 3 });
      mediaLayer.filters = [...(mediaLayer.filters as never[]), whip];
      const dir = hash(scene.beat, ctx.seed) > 0.5 ? 1 : -1;
      updates.push((f) => {
        const k = f < 9 ? 1 - ease(f / 9) : 0;
        whip.enabled = k > 0.01;
        whip.strengthX = 70 * energy * k;
        mediaLayer.pivot.set(0, 0);
        mediaLayer.x = dir * W * 0.22 * energy * k;
      });
    }

    return (f) => updates.forEach((u) => u(f));
  };
}

// Capa frontal (lluvia delante del texto: la tipografía queda "dentro" del clima).
export function buildFrontFx(opts: { scene: SceneT; seed: number }): (app: Application) => PixiUpdate {
  return (app) => {
    const W = app.screen.width;
    const H = app.screen.height;
    const ctx: Ctx = { app, W, H, seed: opts.seed + opts.scene.beat * 101 + 7, dur: opts.scene.dur };
    const layer = new Container();
    app.stage.addChild(layer);
    const ups: PixiUpdate[] = [];
    opts.scene.fx.forEach((x) => {
      if (x.type === "rain") ups.push(rain(ctx, { ...x, intensity: x.intensity * 0.35 }, layer));
      if (x.type === "embers") ups.push(embers(ctx, { ...x, intensity: x.intensity * 0.3 }, layer));
    });
    return (f) => ups.forEach((u) => u(f));
  };
}
