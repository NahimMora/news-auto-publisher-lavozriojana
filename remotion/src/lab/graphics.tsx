// Recursos gráficos semánticos (DOM/SVG) del laboratorio. Cada uno recibe
// datos verificados del plan y el frame local de la escena; ninguno inventa
// valores: si un dato no está, el planificador no lo elige.
import React from "react";
import { K, MONO, SAFE, alpha, display, mono } from "./theme";
import { clamp01, ease, easeInOut, prog } from "./rand";
import type { GraphicT } from "./schema";

type GP = { g: GraphicT; f: number; accent: string; anchor?: { x: number; y: number } | null };

// ── Íconos vectoriales con trazo que se dibuja ───────────────────────────
const ICONS: Record<string, string> = {
  alert: "M12 3 L22 20 H2 Z M12 9 V14 M12 17 V17.5",
  bolt: "M13 2 L4 14 H11 L10 22 L20 9 H13 Z",
  rain: "M7 15 A5 5 0 1 1 9 6 A6 6 0 0 1 20 10 A4 4 0 0 1 18 18 H7 M8 19 L7 22 M12 19 L11 22 M16 19 L15 22",
  hail: "M7 14 A5 5 0 1 1 9 5 A6 6 0 0 1 20 9 A4 4 0 0 1 18 17 H7 M8 20 A1 1 0 1 0 8 20.1 M13 21 A1 1 0 1 0 13 21.1",
  thermo: "M10 3 A2 2 0 0 1 14 3 V14 A4 4 0 1 1 10 14 Z",
  drop: "M12 2 C8 8 5 11 5 15 A7 7 0 0 0 19 15 C19 11 16 8 12 2 Z",
  sun: "M12 7 A5 5 0 1 0 12.01 7 M12 1 V3 M12 21 V23 M1 12 H3 M21 12 H23 M4 4 L5.5 5.5 M18.5 18.5 L20 20 M4 20 L5.5 18.5 M18.5 5.5 L20 4",
  shield: "M12 2 L20 5 V11 C20 16 16 20 12 22 C8 20 4 16 4 11 V5 Z M8 12 L11 15 L16 9",
  check: "M4 12 L10 18 L20 6",
  pin: "M12 22 C12 22 5 14 5 9 A7 7 0 0 1 19 9 C19 14 12 22 12 22 Z M12 6 A3 3 0 1 0 12.01 6",
  cal: "M4 5 H20 V21 H4 Z M4 9 H20 M8 3 V7 M16 3 V7",
  clock: "M12 3 A9 9 0 1 0 12.01 3 M12 7 V12 L15 14",
  money: "M3 6 H21 V18 H3 Z M12 9 A3 3 0 1 0 12.01 9 M6 9 V9.1 M18 15 V15.1",
  cart: "M3 4 H6 L8 15 H18 L20 7 H7 M9 19 A1 1 0 1 0 9.01 19 M17 19 A1 1 0 1 0 17.01 19",
  house: "M3 11 L12 3 L21 11 V21 H3 Z M9 21 V14 H15 V21",
  truck: "M2 6 H14 V16 H2 Z M14 9 H19 L22 13 V16 H14 M6 19 A2 2 0 1 0 6.01 19 M18 19 A2 2 0 1 0 18.01 19",
  flame: "M12 2 C14 7 18 9 18 14 A6 6 0 0 1 6 14 C6 10 9 9 9 5 C11 7 11 9 12 10 Z",
  info: "M12 3 A9 9 0 1 0 12.01 3 M12 11 V17 M12 7.5 V8",
  school: "M2 9 L12 4 L22 9 L12 14 Z M6 11 V16 C9 18 15 18 18 16 V11",
  phone: "M7 2 H17 V22 H7 Z M11 18 H13",
  bug: "M9 7 A3 3 0 0 1 15 7 M7 10 H17 V16 A5 5 0 0 1 7 16 Z M3 12 H7 M17 12 H21 M4 18 L7 16 M20 18 L17 16 M12 10 V21",
  share: "M4 12 L20 4 L14 20 L11 13 Z M11 13 L20 4",
  save: "M6 3 H18 V21 L12 16 L6 21 Z",
  chat: "M4 5 H20 V16 H10 L5 20 V16 H4 Z",
};

export const Icon: React.FC<{ name: string; size: number; color: string; draw?: number; stroke?: number }> = ({ name, size, color, draw = 1, stroke = 2 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{ overflow: "visible" }}>
    <path
      d={ICONS[name] ?? ICONS.info}
      stroke={color}
      strokeWidth={stroke}
      strokeLinecap="round"
      strokeLinejoin="round"
      pathLength={1}
      strokeDasharray={1}
      strokeDashoffset={1 - clamp01(draw)}
    />
  </svg>
);












// ── Marca: barrido de apertura y sello del formato ───────────────────────
export const BrandOpen: React.FC<{ frame: number; badge: string; accent: string; live: boolean }> = ({ frame, badge, accent, live }) => {
  const sweep = easeInOut(prog(frame, 0, 12));
  const tag = ease(prog(frame, 8, 10));
  return (
    <>
      <div
        style={{
          position: "absolute",
          left: -400,
          top: -400,
          width: 2400,
          height: 520,
          background: accent,
          transform: `rotate(-32deg) translateY(${-600 + 3600 * sweep}px)`,
          opacity: sweep < 1 ? 1 : 0,
          mixBlendMode: "normal",
        }}
      />
      <div style={{ position: "absolute", left: SAFE.left, top: 236, display: "flex", alignItems: "center", gap: 14, clipPath: `inset(0 ${(1 - tag) * 100}% 0 0)` }}>
        <div style={{ background: K.white, padding: "10px 16px", ...mono(26, K.ink) }}>LA VOZ RIOJANA</div>
        <div style={{ background: accent, padding: "10px 16px", display: "flex", alignItems: "center", gap: 10, ...mono(26, K.white) }}>
          {live ? <span style={{ width: 16, height: 16, borderRadius: 8, background: K.white, opacity: 0.4 + 0.6 * Math.abs(Math.sin(frame / 8)) }} /> : null}
          {badge}
        </div>
      </div>
    </>
  );
};






// ── Franja horaria (de HH a HH) en un reloj de 24 h ──────────────────────
const HourRange: React.FC<GP> = ({ g, f, accent }) => {
  const a = Number(g.data.from);
  const b = Number(g.data.to);
  const at = (g.data.at as number) ?? 0;
  const k = easeInOut(prog(f, at, 24));
  const R = 250;
  const ang = (h: number) => (h / 24) * 360 - 90;
  const arc = (h0: number, h1: number) => {
    const p0 = [300 + R * Math.cos((ang(h0) * Math.PI) / 180), 300 + R * Math.sin((ang(h0) * Math.PI) / 180)];
    const p1 = [300 + R * Math.cos((ang(h1) * Math.PI) / 180), 300 + R * Math.sin((ang(h1) * Math.PI) / 180)];
    return `M ${p0[0]} ${p0[1]} A ${R} ${R} 0 ${h1 - h0 > 12 ? 1 : 0} 1 ${p1[0]} ${p1[1]}`;
  };
  const cur = a + (b - a) * k;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 430, display: "flex", flexDirection: "column", alignItems: "center", gap: 16 }}>
      <svg width={600} height={600}>
        <circle cx={300} cy={300} r={R} stroke={alpha(K.white, 0.15)} strokeWidth={60} fill={alpha(K.ink, 0.5)} />
        {k > 0.01 ? <path d={arc(a, Math.max(a + 0.01, cur))} stroke={accent} strokeWidth={60} fill="none" /> : null}
        {Array.from({ length: 24 }, (_, i) => (
          <line key={i} x1={300} y1={300 - R - 40} x2={300} y2={300 - R - (i % 6 ? 52 : 64)} stroke={alpha(K.white, 0.8)} strokeWidth={i % 6 ? 3 : 6} transform={`rotate(${(i / 24) * 360} 300 300)`} />
        ))}
        {[0, 6, 12, 18].map((h) => (
          <text key={h} x={300 + (R - 80) * Math.cos((ang(h) * Math.PI) / 180)} y={312 + (R - 80) * Math.sin((ang(h) * Math.PI) / 180)} textAnchor="middle" fill={alpha(K.white, 0.75)} fontFamily={MONO} fontSize={30}>
            {h}
          </text>
        ))}
        <line x1={300} y1={300} x2={300 + (R - 20) * Math.cos((ang(cur) * Math.PI) / 180)} y2={300 + (R - 20) * Math.sin((ang(cur) * Math.PI) / 180)} stroke={K.white} strokeWidth={12} strokeLinecap="round" />
        <circle cx={300} cy={300} r={16} fill={accent} />
      </svg>
      <div style={{ ...display(140, K.white), opacity: ease(prog(f, at + 18, 8)) }}>
        {a} A {b} <span style={{ fontSize: 70 }}>H</span>
      </div>
      <div style={{ ...mono(34, K.bone), opacity: ease(prog(f, at + 24, 8)) }}>{String(g.data.label ?? "")}</div>
    </div>
  );
};

// Los gráficos del plan se dibujan en PixiJS (engine/pgraphics.ts y engine/overlay.ts).
// Acá queda sólo la franja horaria de 24 h, que el planificador ya no elige (ahora "clockrange").
export const Graphic: React.FC<GP & { photos: string[] }> = (p) => {
  const { g, f } = p;
  if (f < g.from - 1 || f > g.to + 1) return null;
  return g.type === "hours" ? <HourRange {...p} /> : null;
};
