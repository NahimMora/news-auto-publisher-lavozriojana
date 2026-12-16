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
import type { FxT, MediaT, SceneT } from "../schema";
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

// ── Composición de la escena ─────────────────────────────────────────────
export function buildPixiScene(opts: {
  scene: SceneT;
  media: MediaT[];
  seed: number;
  accent: string;
}): (app: Application, tex: Record<string, Texture>) => PixiUpdate {
  return (app, tex) => {
    const W = app.screen.width;
    const H = app.screen.height;
    const { scene, media } = opts;
    const ctx: Ctx = { app, W, H, seed: opts.seed + scene.beat * 101, dur: scene.dur };
    const accent = parseInt(opts.accent.replace("#", ""), 16);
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
          duo.tint(0xb8404a, true);
          mesh.filters = [duo];
        }
        mediaLayer.addChild(mesh);
        const dim = new Sprite(Texture.WHITE);
        dim.width = W;
        dim.height = H;
        dim.tint = 0x070a10;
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
        base.tint = 0x0a0e14;
        const grid = new Graphics();
        const glowA = new Sprite(glowTexture(256, "215,25,42"));
        const glowB = new Sprite(glowTexture(256, "70,110,200"));
        [glowA, glowB].forEach((g) => {
          g.anchor.set(0.5);
          g.scale.set(6);
          g.blendMode = "add";
        });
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
        mediaLayer.addChild(mesh);
        updates.push((f) => {
          mesh.visible = f >= start && f < end + (k < shots.length - 1 ? 0 : 1);
          if (!mesh.visible) return;
          const lf = f - start;
          const cam = cameraFor(ref.move, lf / Math.max(1, end - start), lf, m, ctx.seed + k);
          if (k > 0) cam.zoom *= 1 + 0.12 * Math.exp(-lf / 3); // golpe de entrada
          const c = corners(m, { x: 0, y: 0, w: W, h: H }, cam);
          mesh.setCorners(...(c as [number, number, number, number, number, number, number, number]));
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
