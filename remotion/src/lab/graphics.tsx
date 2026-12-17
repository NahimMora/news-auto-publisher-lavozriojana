// Recursos gráficos semánticos (DOM/SVG) del laboratorio. Cada uno recibe
// datos verificados del plan y el frame local de la escena; ninguno inventa
// valores: si un dato no está, el planificador no lo elige.
import React from "react";
import { Img, staticFile } from "remotion";
import { K, MONO, SAFE, SANS, SERIF, alpha, display, mono } from "./theme";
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

// ── Rótulos anclados con línea guía (al pin del mapa o a un punto de la foto)
const Chips: React.FC<GP> = ({ g, f, accent, anchor }) => {
  const items = (g.data.items as { text: string; at: number; icon: string }[]) ?? [];
  const top = (g.data.top as number) ?? 470;
  const right = g.data.side === "right";
  return (
    <>
      {items.map((it, i) => {
        const k = ease(prog(f, it.at - 4, 9));
        const y = top + i * 150;
        const x = right ? SAFE.right - 560 : SAFE.left;
        const lineFrom = { x: right ? x : x + 560, y: y + 52 };
        return (
          <React.Fragment key={i}>
            {anchor ? (
              <svg style={{ position: "absolute", inset: 0, overflow: "visible" }} width={1080} height={1920}>
                <line
                  x1={lineFrom.x}
                  y1={lineFrom.y}
                  x2={lineFrom.x + (anchor.x - lineFrom.x) * k}
                  y2={lineFrom.y + (anchor.y - lineFrom.y) * k}
                  stroke={alpha(K.white, 0.7)}
                  strokeWidth={3}
                  strokeDasharray="10 8"
                />
                <circle cx={anchor.x} cy={anchor.y} r={10 * k} fill={accent} />
              </svg>
            ) : null}
            <div
              style={{
                position: "absolute",
                left: x,
                top: y,
                width: 560,
                display: "flex",
                alignItems: "center",
                gap: 22,
                padding: "18px 26px",
                background: i === 0 ? accent : alpha(K.ink, 0.62),
                backdropFilter: "blur(12px)",
                border: `2px solid ${alpha(K.white, i === 0 ? 0 : 0.18)}`,
                clipPath: `inset(0 ${right ? 0 : (1 - k) * 100}% 0 ${right ? (1 - k) * 100 : 0}%)`,
                transform: `translateY(${(1 - k) * 24}px)`,
              }}
            >
              <Icon name={it.icon || "info"} size={52} color={K.white} draw={prog(f, it.at, 14)} stroke={2.4} />
              <span style={{ ...display(58), lineHeight: 1 }}>{it.text}</span>
            </div>
          </React.Fragment>
        );
      })}
    </>
  );
};

// ── Cinta diagonal ───────────────────────────────────────────────────────
const Ribbon: React.FC<GP> = ({ g, f, accent }) => {
  const at = (g.data.at as number) ?? 0;
  const k = easeInOut(prog(f, at, 10));
  const out = easeInOut(prog(f, g.to - 8, 8));
  const angle = (g.data.angle as number) ?? -7;
  const y = (g.data.y as number) ?? 600;
  const text = String(g.data.text ?? "");
  const color = (g.data.color as string) ?? accent;
  const rep = Array.from({ length: 4 }, () => text).join("   •   ");
  return (
    <div
      style={{
        position: "absolute",
        left: -200,
        width: 1480,
        top: y,
        transform: `rotate(${angle}deg)`,
        background: color,
        padding: "20px 0",
        clipPath: `inset(0 ${(1 - k) * 100}% 0 ${out * 100}%)`,
        boxShadow: "0 20px 50px rgba(0,0,0,0.45)",
        overflow: "hidden",
        whiteSpace: "nowrap",
      }}
    >
      <div style={{ ...display(84, color === K.amber ? K.ink : K.white), transform: `translateX(${-f * 6}px)` }}>{rep}</div>
    </div>
  );
};

// ── Sello editorial (golpe con rebote, borde de tinta) ──────────────────
const Stamp: React.FC<GP> = ({ g, f, accent }) => {
  const at = (g.data.at as number) ?? 0;
  const k = prog(f, at, 6);
  const slam = k < 1 ? 1.9 - 0.9 * ease(k) : 1 + 0.05 * Math.exp(-(f - at - 6) / 4) * Math.sin((f - at) * 1.6);
  const color = (g.data.color as string) ?? accent;
  const dark = color === K.white || color === K.amber || color === K.bone;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: (g.data.y as number) ?? 560, display: "flex", justifyContent: "center", opacity: k > 0 ? 1 : 0 }}>
      <div
        style={{
          transform: `rotate(${(g.data.angle as number) ?? -8}deg) scale(${slam})`,
          background: color,
          outline: `6px solid ${color}`,
          outlineOffset: 10,
          padding: "16px 36px 10px",
          ...display(Math.min(112, Math.floor(1450 / Math.max(6, String(g.data.text ?? "").length))), dark ? K.ink : K.white),
          whiteSpace: "nowrap",
          boxShadow: "0 24px 60px rgba(0,0,0,0.5)",
        }}
      >
        {String(g.data.text ?? "")}
      </div>
    </div>
  );
};

// ── Termómetro con el valor exacto ───────────────────────────────────────
const Thermometer: React.FC<GP> = ({ g, f, accent }) => {
  const value = Number(g.data.value);
  const at = (g.data.at as number) ?? 0;
  const k = easeInOut(prog(f, at, 26));
  const lo = -10;
  const hi = 50;
  const level = (Math.min(hi, Math.max(lo, value)) - lo) / (hi - lo);
  const shown = Math.round(value * k); // cuenta desde 0: nunca muestra un valor que no está en la nota
  const tubeH = 620;
  const hot = value >= 30;
  return (
    <div style={{ position: "absolute", left: SAFE.left + 10, top: 430, width: 860, height: 960 }}>
      <svg width={280} height={960} style={{ position: "absolute", left: 0, top: 0 }}>
        <defs>
          <linearGradient id="merc" x1="0" y1="1" x2="0" y2="0">
            <stop offset="0" stopColor="#ffb347" />
            <stop offset="1" stopColor={hot ? K.red : accent} />
          </linearGradient>
        </defs>
        <rect x={100} y={40} width={80} height={tubeH} rx={40} fill={alpha(K.white, 0.14)} stroke={K.white} strokeWidth={5} />
        <circle cx={140} cy={40 + tubeH + 60} r={84} fill={alpha(K.white, 0.14)} stroke={K.white} strokeWidth={5} />
        <circle cx={140} cy={40 + tubeH + 60} r={64} fill="url(#merc)" />
        <rect x={118} y={40 + tubeH * (1 - level * k)} width={44} height={tubeH * level * k + 30} rx={22} fill="url(#merc)" />
        {Array.from({ length: 13 }, (_, i) => {
          const yy = 40 + tubeH - (i / 12) * tubeH;
          return <line key={i} x1={i % 2 ? 196 : 190} x2={226} y1={yy} y2={yy} stroke={alpha(K.white, 0.8)} strokeWidth={i % 2 ? 2 : 4} />;
        })}
        {[0, 20, 40].map((v) => (
          <text key={v} x={236} y={40 + tubeH - ((v - lo) / (hi - lo)) * tubeH + 10} fill={alpha(K.white, 0.8)} fontFamily={MONO} fontSize={26}>
            {v}°
          </text>
        ))}
      </svg>
      <div style={{ position: "absolute", left: 300, top: 40 + tubeH * (1 - level * k) - 120 }}>
        <div style={{ ...display(300, K.white), textShadow: `0 0 60px ${alpha(hot ? K.red : accent, 0.6)}` }}>
          {shown}
          <span style={{ fontSize: 150, verticalAlign: "top" }}>°</span>
        </div>
        <div style={{ ...mono(32, K.bone), marginTop: 10, maxWidth: 520, lineHeight: 1.3 }}>{String(g.data.label ?? "")}</div>
      </div>
    </div>
  );
};

// ── Contador con valor final exacto ──────────────────────────────────────
function fmt(n: number, decimals: number): string {
  return n.toLocaleString("es-AR", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
}

const Counter: React.FC<GP> = ({ g, f, accent }) => {
  const value = Number(g.data.value);
  const decimals = Number(g.data.decimals ?? 0);
  const at = (g.data.at as number) ?? 0;
  const k = easeInOut(prog(f, at, 24));
  const shown = k >= 1 ? value : value * k;
  const text = `${g.data.prefix ?? ""}${fmt(shown, k >= 1 ? decimals : decimals ? 1 : 0)}${g.data.suffix ?? ""}`;
  const final = `${g.data.prefix ?? ""}${fmt(value, decimals)}${g.data.suffix ?? ""}`;
  const size = Math.min(260, Math.floor(1650 / Math.max(4, final.length)));
  const y = (g.data.y as number) ?? 640;
  const label = String(g.data.label ?? "");
  const lk = ease(prog(f, at + 14, 10));
  return (
    <div style={{ position: "absolute", left: SAFE.left - 10, width: SAFE.right - SAFE.left + 20, top: y, textAlign: "center" }}>
      <div style={{ ...display(size, K.white), fontVariantNumeric: "tabular-nums", textShadow: `0 10px 60px ${alpha(accent, 0.55)}` }}>{text}</div>
      <div style={{ height: 10, width: `${70 * ease(prog(f, at + 18, 10))}%`, background: accent, margin: "14px auto 18px" }} />
      <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 58, color: K.bone, opacity: lk, transform: `translateY(${(1 - lk) * 16}px)` }}>{label}</div>
    </div>
  );
};

// ── Porcentaje en anillo ─────────────────────────────────────────────────
const Ring: React.FC<GP> = ({ g, f, accent }) => {
  const value = Number(g.data.value);
  const at = (g.data.at as number) ?? 0;
  const k = easeInOut(prog(f, at, 26));
  const R = 280;
  const C = 2 * Math.PI * R;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 470, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <svg width={680} height={680}>
        <circle cx={340} cy={340} r={R} stroke={alpha(K.white, 0.16)} strokeWidth={46} fill="none" />
        <circle
          cx={340}
          cy={340}
          r={R}
          stroke={accent}
          strokeWidth={46}
          fill="none"
          strokeDasharray={C}
          strokeDashoffset={C * (1 - (Math.min(100, value) / 100) * k)}
          transform="rotate(-90 340 340)"
          strokeLinecap="round"
        />
        <text x={340} y={390} textAnchor="middle" fill={K.white} fontFamily={SANS} fontWeight={900} fontSize={170} style={{ fontStretch: "75%" }}>
          {fmt(k >= 1 ? value : value * k, value % 1 ? 1 : 0)}%
        </text>
      </svg>
      <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 56, color: K.bone, maxWidth: 820, textAlign: "center", opacity: ease(prog(f, at + 16, 10)) }}>
        {String(g.data.label ?? "")}
      </div>
    </div>
  );
};

// ── Calendario (hoja que cae) ────────────────────────────────────────────
const Calendar: React.FC<GP> = ({ g, f, accent }) => {
  const at = (g.data.at as number) ?? 0;
  const k = ease(prog(f, at, 14));
  const flip = easeInOut(prog(f, at, 12));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 440, display: "flex", justifyContent: "center", perspective: 1400 }}>
      <div style={{ width: 600, background: K.bone, boxShadow: "0 40px 90px rgba(0,0,0,0.5)", transform: `translateY(${(1 - k) * -300}px) rotate(${(1 - k) * 8 - 3}deg)` }}>
        <div style={{ background: accent, padding: "26px 0", textAlign: "center", ...mono(44, K.white) }}>{String(g.data.month ?? "AGENDA")}</div>
        <div style={{ position: "relative", height: 430, transformStyle: "preserve-3d" }}>
          <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", transformOrigin: "top", transform: `rotateX(${(1 - flip) * -95}deg)`, backfaceVisibility: "hidden" }}>
            <div style={{ ...display(g.data.day ? 260 : 150, K.ink) }}>{String(g.data.day ?? g.data.weekday ?? "")}</div>
            {g.data.day ? <div style={{ ...display(80, K.redDeep) }}>{String(g.data.weekday ?? "")}</div> : null}
          </div>
        </div>
      </div>
    </div>
  );
};

// ── Reloj con la hora verdadera ──────────────────────────────────────────
const Clock: React.FC<GP> = ({ g, f, accent }) => {
  const hh = Number(g.data.hh);
  const mm = Number(g.data.mm ?? 0);
  const at = (g.data.at as number) ?? 0;
  const k = easeInOut(prog(f, at, 24));
  const mAng = -360 * (1 - k) + mm * 6; // una vuelta completa hasta los minutos verdaderos
  const hAng = ((hh % 12) + mm / 60) * 30 * k;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 440, display: "flex", flexDirection: "column", alignItems: "center", gap: 20 }}>
      <svg width={600} height={600}>
        <circle cx={300} cy={300} r={270} fill={alpha(K.ink, 0.6)} stroke={K.white} strokeWidth={10} />
        {Array.from({ length: 12 }, (_, i) => (
          <line key={i} x1={300} y1={50} x2={300} y2={i % 3 ? 80 : 100} stroke={K.white} strokeWidth={i % 3 ? 5 : 10} transform={`rotate(${i * 30} 300 300)`} />
        ))}
        <line x1={300} y1={300} x2={300} y2={140} stroke={K.white} strokeWidth={18} strokeLinecap="round" transform={`rotate(${hAng} 300 300)`} />
        <line x1={300} y1={300} x2={300} y2={80} stroke={accent} strokeWidth={10} strokeLinecap="round" transform={`rotate(${mAng} 300 300)`} />
        <circle cx={300} cy={300} r={18} fill={accent} />
      </svg>
      <div style={{ ...display(150, K.white), opacity: ease(prog(f, at + 20, 8)) }}>
        {String(hh).padStart(2, "0")}:{String(mm).padStart(2, "0")}
        <span style={{ fontSize: 70 }}> H</span>
      </div>
    </div>
  );
};

// ── Pasos / lista como secuencia conectada ───────────────────────────────
const Steps: React.FC<GP> = ({ g, f, accent }) => {
  const items = (g.data.items as { text: string; at: number; icon: string }[]) ?? [];
  const top = (g.data.top as number) ?? 440;
  const gap = Math.min(300, 860 / Math.max(1, items.length));
  const lastAt = items.length ? items[items.length - 1].at : 0;
  const line = ease(prog(f, items[0]?.at ?? 0, Math.max(10, lastAt - (items[0]?.at ?? 0) + 10)));
  return (
    <div style={{ position: "absolute", left: SAFE.left, top, width: SAFE.right - SAFE.left }}>
      <div style={{ position: "absolute", left: 71, top: 75, width: 8, height: gap * Math.max(0, items.length - 1) * line, background: accent }} />
      {items.map((it, i) => {
        const k = ease(prog(f, it.at - 4, 10));
        return (
          <div key={i} style={{ position: "absolute", top: i * gap, left: 0, display: "flex", alignItems: "center", gap: 34, opacity: 0.25 + 0.75 * k }}>
            <div
              style={{
                width: 150,
                height: 150,
                borderRadius: 75,
                background: k > 0.5 ? accent : alpha(K.ink, 0.7),
                border: `5px solid ${K.white}`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                transform: `scale(${0.7 + 0.3 * k})`,
              }}
            >
              <Icon name={it.icon || "check"} size={80} color={K.white} draw={prog(f, it.at, 12)} stroke={2.6} />
            </div>
            <div style={{ ...display(88), width: 640, lineHeight: 1, transform: `translateX(${(1 - k) * 60}px)`, textShadow: "0 4px 20px rgba(0,0,0,0.6)" }}>{it.text}</div>
          </div>
        );
      })}
    </div>
  );
};

// ── Consejo / protección (ícono grande que se dibuja + texto) ────────────
const Tip: React.FC<GP> = ({ g, f, accent }) => {
  const at = (g.data.at as number) ?? 0;
  const k = ease(prog(f, at, 12));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 470, display: "flex", flexDirection: "column", alignItems: "center", gap: 36 }}>
      <div style={{ position: "relative", width: 420, height: 420 }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: 180, background: alpha(accent, 0.18), transform: `scale(${0.6 + 0.4 * k + 0.04 * Math.sin(f / 7)})` }} />
        <div style={{ position: "absolute", inset: 50, borderRadius: 130, border: `6px solid ${accent}` }} />
        <div style={{ position: "absolute", inset: 80, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <Icon name={String(g.data.icon ?? "shield")} size={200} color={K.white} draw={prog(f, at + 2, 18)} stroke={1.6} />
        </div>
      </div>
      <div style={{ ...mono(38, K.bone), opacity: k }}>{String(g.data.title ?? "")}</div>
    </div>
  );
};

// ── Cita editorial ───────────────────────────────────────────────────────
const Quote: React.FC<GP> = ({ g, f, accent }) => {
  const at = (g.data.at as number) ?? 0;
  const k = ease(prog(f, at, 12));
  return (
    <div style={{ position: "absolute", left: SAFE.left, top: 460, width: SAFE.right - SAFE.left }}>
      <div style={{ fontFamily: SERIF, fontWeight: 900, fontSize: 340, lineHeight: 0.6, color: accent, transform: `scale(${0.6 + 0.4 * k})`, transformOrigin: "left top" }}>“</div>
      <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 76, lineHeight: 1.1, color: K.white, marginTop: 30, clipPath: `inset(0 0 ${(1 - k) * 100}% 0)` }}>{String(g.data.text ?? "")}</div>
      <div style={{ ...mono(32, K.bone), marginTop: 28, opacity: ease(prog(f, at + 12, 10)) }}>— {String(g.data.who ?? "")}</div>
    </div>
  );
};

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

// ── Cierre con CTA contextual ────────────────────────────────────────────
const Cta: React.FC<GP & { photos: string[] }> = ({ g, f, accent, photos }) => {
  const mode = String(g.data.mode ?? "follow");
  const line = String(g.data.line ?? "");
  const k = ease(prog(f, 2, 12));
  const icon = mode === "share" ? "share" : mode === "save" ? "save" : mode === "comment" ? "chat" : "pin";
  const fly = easeInOut(prog(f, 10, 26));
  // trayectoria del gesto (avión de papel / marcador / burbuja)
  const px = 540 + Math.sin(fly * Math.PI) * 280 * (mode === "share" ? 1 : 0.2);
  const py = 980 - fly * (mode === "share" ? 430 : 120);
  return (
    <>
      <div style={{ position: "absolute", left: 0, right: 0, top: 330, display: "flex", justifyContent: "center", gap: 18 }}>
        {photos.slice(0, 3).map((p, i) => {
          const pk = ease(prog(f, i * 4, 12));
          return (
            <div key={i} style={{ width: 250, height: 330, overflow: "hidden", border: `6px solid ${K.bone}`, transform: `translateY(${(1 - pk) * 120}px) rotate(${(i - 1) * 5}deg)`, opacity: pk, boxShadow: "0 20px 40px rgba(0,0,0,0.5)" }}>
              <Img src={staticFile(p)} style={{ width: "100%", height: "100%", objectFit: "cover", maxWidth: "none" }} />
            </div>
          );
        })}
      </div>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <path d={`M 540 1000 Q ${540 + 300} ${800} ${px} ${py}`} stroke={alpha(K.white, 0.5)} strokeWidth={4} strokeDasharray="12 12" fill="none" opacity={mode === "share" ? fly : 0} />
      </svg>
      <div style={{ position: "absolute", left: px - 70, top: py - 70, width: 140, height: 140, borderRadius: 70, background: accent, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${k})` }}>
        <Icon name={icon} size={76} color={K.white} draw={prog(f, 4, 14)} stroke={2.4} />
      </div>
      <div style={{ position: "absolute", left: SAFE.left, width: SAFE.right - SAFE.left, top: 1060, textAlign: "center" }}>
        <div style={{ ...display(96, K.white), clipPath: `inset(0 0 ${(1 - ease(prog(f, 8, 12))) * 100}% 0)` }}>{line}</div>
        <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 18, marginTop: 34, opacity: ease(prog(f, 18, 10)) }}>
          <Img src={staticFile("logo.png")} style={{ width: 84, height: 84, borderRadius: 42 }} />
          <span style={{ fontFamily: SANS, fontWeight: 800, fontSize: 50, color: K.bone }}>@lavozriojana.ok</span>
        </div>
      </div>
    </>
  );
};

// ── Comparador de dos magnitudes (barras proporcionales, valores exactos) ─
const Bars: React.FC<GP> = ({ g, f, accent }) => {
  const rows = (g.data.rows as { label: string; value: number; text: string }[]) ?? [];
  const at = (g.data.at as number) ?? 0;
  const max = Math.max(...rows.map((r) => r.value), 1);
  return (
    <div style={{ position: "absolute", left: SAFE.left, top: 500, width: SAFE.right - SAFE.left }}>
      {rows.map((r, i) => {
        const k = easeInOut(prog(f, at + i * 10, 24));
        const lk = ease(prog(f, at + i * 10 + 10, 10));
        return (
          <div key={i} style={{ marginBottom: 110 }}>
            <div style={{ ...mono(34, K.bone), marginBottom: 14, opacity: lk }}>{r.label}</div>
            <div style={{ position: "relative", height: 190, width: "100%", background: alpha(K.white, 0.08) }}>
              <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${(r.value / max) * 100 * k}%`, background: i === rows.length - 1 ? accent : K.bone }} />
              <div style={{ position: "absolute", left: 26, top: 26, ...display(150, i === rows.length - 1 ? K.white : K.ink), opacity: lk, mixBlendMode: "normal" }}>{r.text}</div>
            </div>
          </div>
        );
      })}
      <div style={{ ...mono(24, alpha(K.white, 0.6)), opacity: ease(prog(f, at + 30, 10)) }}>{String(g.data.note ?? "")}</div>
    </div>
  );
};

// ── Variación (alza / baja) sin cifras inventadas ────────────────────────
const Trend: React.FC<GP> = ({ g, f, accent }) => {
  const down = g.data.dir === "down";
  const at = (g.data.at as number) ?? 0;
  const k = easeInOut(prog(f, at, 22));
  const color = down ? "#2EC27E" : accent;
  const pts = down ? "60,120 260,260 420,210 640,470" : "60,470 260,330 420,380 640,120";
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 440, display: "flex", flexDirection: "column", alignItems: "center", gap: 30 }}>
      <svg width={760} height={560} viewBox="0 0 700 560">
        <polyline points={pts} fill="none" stroke={color} strokeWidth={26} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - k} />
        <g transform={`translate(${down ? 640 : 640} ${down ? 470 : 120}) rotate(${down ? 45 : -45})`} opacity={prog(f, at + 18, 6)}>
          <polygon points="-50,-40 40,0 -50,40" fill={color} />
        </g>
      </svg>
      <div style={{ ...display(110, K.white), textAlign: "center", maxWidth: 860 }}>{String(g.data.text ?? "")}</div>
      <div style={{ ...mono(32, K.bone), opacity: ease(prog(f, at + 14, 10)) }}>{String(g.data.label ?? "")}</div>
    </div>
  );
};

// ── Ficha destacada (rótulo + dato del guion validado) ──────────────────
const KeyFact: React.FC<GP> = ({ g, f, accent }) => {
  const at = (g.data.at as number) ?? 0;
  const k = ease(prog(f, at, 12));
  const text = String(g.data.text ?? "");
  const size = Math.min(170, Math.floor((SAFE.right - SAFE.left) / (Math.max(5, text.length) * 0.66))); // entra en una línea
  return (
    <div style={{ position: "absolute", left: SAFE.left, top: 600, width: SAFE.right - SAFE.left }}>
      <div style={{ display: "flex", alignItems: "center", gap: 18, opacity: k }}>
        <div style={{ width: 96, height: 96, borderRadius: 48, background: accent, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <Icon name={String(g.data.icon ?? "info")} size={58} color={K.white} draw={prog(f, at + 2, 14)} stroke={2.4} />
        </div>
        <div style={{ ...mono(36, K.bone) }}>{String(g.data.kicker ?? "")}</div>
      </div>
      <div style={{ ...display(size, K.white), marginTop: 30, clipPath: `inset(0 ${(1 - ease(prog(f, at + 4, 12))) * 100}% 0 0)`, textShadow: "0 8px 30px rgba(0,0,0,0.5)" }}>{text}</div>
      <div style={{ height: 8, width: `${60 * ease(prog(f, at + 12, 12))}%`, background: accent, marginTop: 24 }} />
      <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 52, color: K.bone, marginTop: 22, opacity: ease(prog(f, at + 16, 10)) }}>{String(g.data.detail ?? "")}</div>
    </div>
  );
};

// ── Cantidad chica como íconos (3 centros → 3 íconos) ────────────────────
const Tally: React.FC<GP> = ({ g, f, accent }) => {
  const n = Math.max(1, Math.min(12, Number(g.data.value)));
  const at = (g.data.at as number) ?? 0;
  const icon = String(g.data.icon ?? "pin");
  const size = n <= 3 ? 230 : n <= 6 ? 150 : 110;
  return (
    <div style={{ position: "absolute", left: SAFE.left, top: 440, width: SAFE.right - SAFE.left, display: "flex", flexDirection: "column", alignItems: "center" }}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 30 }}>
        {Array.from({ length: n }, (_, i) => {
          const k = prog(f, at + i * 7, 9);
          const drop = k < 1 ? -260 * (1 - ease(k)) : 0;
          const bounce = k >= 1 ? 1 + 0.08 * Math.exp(-(f - at - i * 7 - 9) / 3) : 1;
          return (
            <div key={i} style={{ width: size, height: size, borderRadius: 24, background: i === n - 1 ? accent : alpha(K.ink, 0.65), border: `4px solid ${K.white}`, display: "flex", alignItems: "center", justifyContent: "center", transform: `translateY(${drop}px) scale(${bounce})`, opacity: k > 0 ? 1 : 0 }}>
              <Icon name={icon} size={size * 0.55} color={K.white} draw={prog(f, at + i * 7 + 4, 10)} stroke={2.2} />
            </div>
          );
        })}
      </div>
      <div style={{ ...display(190, K.white), marginTop: 40 }}>{Math.round(n * ease(prog(f, at, 7 * n + 6)))}</div>
      <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 56, color: K.bone, opacity: ease(prog(f, at + 7 * n, 10)) }}>{String(g.data.label ?? "")}</div>
    </div>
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

export const Graphic: React.FC<GP & { photos: string[] }> = (p) => {
  const { g, f } = p;
  if (f < g.from - 1 || f > g.to + 1) return null;
  switch (g.type) {
    case "chips":
      return <Chips {...p} />;
    case "ribbon":
      return <Ribbon {...p} />;
    case "stamp":
      return <Stamp {...p} />;
    case "thermometer":
      return <Thermometer {...p} />;
    case "counter":
      return <Counter {...p} />;
    case "ring":
      return <Ring {...p} />;
    case "calendar":
      return <Calendar {...p} />;
    case "clock":
      return <Clock {...p} />;
    case "steps":
      return <Steps {...p} />;
    case "tip":
      return <Tip {...p} />;
    case "quote":
      return <Quote {...p} />;
    case "cta":
      return <Cta {...p} />;
    case "bars":
      return <Bars {...p} />;
    case "trend":
      return <Trend {...p} />;
    case "keyfact":
      return <KeyFact {...p} />;
    case "tally":
      return <Tally {...p} />;
    case "hours":
      return <HourRange {...p} />;
    default:
      return null;
  }
};
