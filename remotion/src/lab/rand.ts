// Aleatoriedad determinista: mismo seed + índice → mismo valor en preview y render.
export function hash(n: number, seed = 1): number {
  let x = Math.imul((n | 0) ^ Math.imul(seed | 0, 0x9e3779b1), 0x85ebca6b);
  x ^= x >>> 13;
  x = Math.imul(x, 0xc2b2ae35);
  x ^= x >>> 16;
  return (x >>> 0) / 4294967296;
}

export const rr = (n: number, seed: number, lo: number, hi: number) => lo + (hi - lo) * hash(n, seed);

export const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);

export function ease(t: number): number {
  const c = clamp01(t);
  return 1 - Math.pow(1 - c, 3);
}

export function easeInOut(t: number): number {
  const c = clamp01(t);
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
}

export function prog(frame: number, start: number, dur: number): number {
  return dur <= 0 ? (frame >= start ? 1 : 0) : clamp01((frame - start) / dur);
}
