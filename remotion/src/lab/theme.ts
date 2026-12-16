// Identidad del laboratorio: la misma marca de La Voz Riojana (tinta, rojo,
// papel hueso, Archivo condensada, Source Serif itálica, mono de rótulos),
// con más escala, profundidad y capas.
import { V2_FONT_SANS, V2_FONT_SERIF } from "../v2/tokens";

export const K = {
  ink: "#0A0E14",
  ink2: "#121925",
  red: "#D7192A",
  redDeep: "#9E0F1C",
  bone: "#F3EFE6",
  white: "#FFFFFF",
  steel: "#9AA4AD",
  amber: "#FFC400",
  orange: "#FF7A1A",
  sky: "#9FC2FF",
} as const;

export const SANS = V2_FONT_SANS;
export const SERIF = V2_FONT_SERIF;
export const MONO = "LVR Mono";

// Zonas seguras (perfil conservador frente a la interfaz de Reels).
export const SAFE = { top: 210, bottom: 1500, left: 64, right: 930, w: 1080, h: 1920 } as const;

export const display = (size: number, color: string = K.white): React.CSSProperties => ({
  fontFamily: SANS,
  fontWeight: 900,
  fontStretch: "75%",
  fontSize: size,
  lineHeight: 0.9,
  letterSpacing: "-0.01em",
  textTransform: "uppercase",
  color,
});

export const mono = (size: number, color: string = K.white): React.CSSProperties => ({
  fontFamily: MONO,
  fontWeight: 700,
  fontSize: size,
  letterSpacing: "0.06em",
  textTransform: "uppercase",
  color,
});

export function alpha(hex: string, a: number): string {
  const n = parseInt(hex.replace("#", ""), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
}
