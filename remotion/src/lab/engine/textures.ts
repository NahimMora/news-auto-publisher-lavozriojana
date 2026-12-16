// Texturas procedurales (canvas 2D → textura Pixi) con semilla fija.
import { Texture } from "pixi.js";
import { hash } from "../rand";

function canvas(w: number, h: number): [HTMLCanvasElement, CanvasRenderingContext2D] {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return [c, c.getContext("2d")!];
}

// Nube: suma de manchas radiales suaves (no foto, claramente ilustrativa).
export function cloudTexture(seed: number, w = 900, h = 420, dark = false): Texture {
  const [c, g] = canvas(w, h);
  for (let i = 0; i < 46; i++) {
    const x = w * (0.12 + 0.76 * hash(i, seed));
    const y = h * (0.35 + 0.4 * hash(i + 99, seed)) - (Math.abs(x - w / 2) / w) * h * 0.2;
    const r = h * (0.16 + 0.22 * hash(i + 7, seed));
    const grd = g.createRadialGradient(x, y, 0, x, y, r);
    const base = dark ? "40,48,62" : "220,226,236";
    grd.addColorStop(0, `rgba(${base},0.55)`);
    grd.addColorStop(0.6, `rgba(${base},0.22)`);
    grd.addColorStop(1, `rgba(${base},0)`);
    g.fillStyle = grd;
    g.beginPath();
    g.arc(x, y, r, 0, Math.PI * 2);
    g.fill();
  }
  return Texture.from(c);
}

// Ruido de valor suave en RG (mapa de desplazamiento para reverberación de calor).
export function noiseTexture(seed: number, size = 256): Texture {
  const [c, g] = canvas(size, size);
  const img = g.createImageData(size, size);
  const cell = 32;
  const grid = (ix: number, iy: number, k: number) => hash(((ix % (size / cell)) * 131 + (iy % (size / cell)) * 977 + k * 7919) | 0, seed);
  const smooth = (t: number) => t * t * (3 - 2 * t);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const gx = x / cell;
      const gy = y / cell;
      const ix = Math.floor(gx);
      const iy = Math.floor(gy);
      const fx = smooth(gx - ix);
      const fy = smooth(gy - iy);
      const v = (k: number) => {
        const a = grid(ix, iy, k);
        const b = grid(ix + 1, iy, k);
        const cc = grid(ix, iy + 1, k);
        const d = grid(ix + 1, iy + 1, k);
        return a + (b - a) * fx + (cc - a) * fy + (a - b - cc + d) * fx * fy;
      };
      const o = (y * size + x) * 4;
      img.data[o] = v(1) * 255;
      img.data[o + 1] = v(2) * 255;
      img.data[o + 2] = 128;
      img.data[o + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  return Texture.from(c);
}

// Punto luminoso (brasa, bokeh, gota de luz).
export function glowTexture(size = 64, core = "255,255,255"): Texture {
  const [c, g] = canvas(size, size);
  const grd = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  grd.addColorStop(0, `rgba(${core},1)`);
  grd.addColorStop(0.25, `rgba(${core},0.55)`);
  grd.addColorStop(1, `rgba(${core},0)`);
  g.fillStyle = grd;
  g.fillRect(0, 0, size, size);
  return Texture.from(c);
}

// Viñeta / degradé vertical para oscurecer cielo o pie de cuadro.
export function gradientTexture(stops: [number, string][], w = 8, h = 512): Texture {
  const [c, g] = canvas(w, h);
  const grd = g.createLinearGradient(0, 0, 0, h);
  stops.forEach(([o, col]) => grd.addColorStop(o, col));
  g.fillStyle = grd;
  g.fillRect(0, 0, w, h);
  return Texture.from(c);
}
