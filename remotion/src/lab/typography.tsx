// Tipografía cinética integrada: la narración completa siempre está en pantalla
// (accesible sin audio), pero cada escena la trata distinto según su función.
import React from "react";
import { staticFile } from "remotion";
import { K, MONO, SAFE, SANS, SERIF, alpha, display } from "./theme";
import { clamp01, ease, prog } from "./rand";
import type { WordT } from "./schema";
import { usePreloaded } from "./preload";

export type Phrase = { words: WordT[]; f: number; e: number };

// Frases de 1–4 palabras cortadas en puntuación, pausas o largo.
export function phrases(words: WordT[], maxWords = 4, maxChars = 24): Phrase[] {
  const out: Phrase[] = [];
  let cur: WordT[] = [];
  const flush = () => {
    if (cur.length) out.push({ words: cur, f: cur[0].f, e: cur[cur.length - 1].e });
    cur = [];
  };
  words.forEach((w, i) => {
    cur.push(w);
    const chars = cur.map((x) => x.t).join(" ").length;
    const next = words[i + 1];
    const gap = next ? next.f - w.e : 99;
    if (/[.,;:!?…]$/.test(w.t) || gap > 7 || cur.length >= maxWords || chars >= maxChars) flush();
  });
  flush();
  return out;
}

const clean = (t: string) => t.replace(/^[¡¿"“]+|["”]+$/g, "");

function activePhrase(list: Phrase[], frame: number): [Phrase | null, number] {
  let k = -1;
  for (let i = 0; i < list.length; i++) if (frame >= list[i].f - 2) k = i;
  if (k < 0) return [null, -1];
  return [list[k], k];
}

// ── Estilos ──────────────────────────────────────────────────────────────
const Stack: React.FC<{ ph: Phrase; frame: number; y: number; accent: string; size: number }> = ({ ph, frame, y, accent, size }) => (
  <div style={{ position: "absolute", left: SAFE.left, width: SAFE.right - SAFE.left, top: y, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 22px" }}>
    {ph.words.map((w, i) => {
      const k = ease(prog(frame, w.f - 2, 7));
      return (
        <span
          key={i}
          style={{
            ...display(size, w.key ? accent : K.white),
            display: "inline-block",
            transform: `translateY(${(1 - k) * 40}px) scale(${w.key ? 1 + 0.12 * (1 - k) : 1})`,
            opacity: k,
            filter: `blur(${(1 - k) * 8}px)`,
            textShadow: "0 6px 28px rgba(0,0,0,0.65)",
          }}
        >
          {clean(w.t)}
        </span>
      );
    })}
  </div>
);

const Karaoke: React.FC<{ ph: Phrase; frame: number; y: number; accent: string }> = ({ ph, frame, y, accent }) => {
  const enter = ease(prog(frame, ph.f - 3, 6));
  return (
    <div style={{ position: "absolute", left: 0, right: 1080 - SAFE.right + SAFE.left, top: y, display: "flex", justifyContent: "center", paddingLeft: SAFE.left }}>
      <div
        style={{
          padding: "16px 26px 20px",
          borderRadius: 18,
          background: alpha(K.ink, 0.42),
          backdropFilter: "blur(14px)",
          border: `1px solid ${alpha(K.white, 0.16)}`,
          transform: `translateY(${(1 - enter) * 20}px)`,
          opacity: enter,
          display: "flex",
          gap: 14,
          flexWrap: "wrap",
          justifyContent: "center",
          maxWidth: SAFE.right - SAFE.left,
        }}
      >
        {ph.words.map((w, i) => {
          const said = frame >= w.f;
          const u = clamp01((frame - w.f) / Math.max(4, w.e - w.f));
          return (
            <span key={i} style={{ position: "relative", fontFamily: SANS, fontWeight: 800, fontSize: 56, color: said ? K.white : alpha(K.white, 0.45) }}>
              {clean(w.t)}
              <span style={{ position: "absolute", left: 0, bottom: -6, height: 6, width: `${u * 100}%`, background: w.key ? accent : K.white, borderRadius: 3, opacity: said ? 1 : 0 }} />
            </span>
          );
        })}
      </div>
    </div>
  );
};

const Anchored: React.FC<{ ph: Phrase; frame: number; y: number; accent: string; align: string }> = ({ ph, frame, y, accent, align }) => {
  const right = align === "right";
  const bar = ease(prog(frame, ph.f - 4, 8));
  return (
    <div style={{ position: "absolute", top: y, left: right ? undefined : SAFE.left, right: right ? 1080 - SAFE.right : undefined, width: 760, display: "flex", flexDirection: right ? "row-reverse" : "row", gap: 24 }}>
      <div style={{ width: 12, background: accent, transformOrigin: "top", transform: `scaleY(${bar})`, borderRadius: 2 }} />
      <div style={{ display: "flex", flexWrap: "wrap", gap: "0 18px", justifyContent: right ? "flex-end" : "flex-start" }}>
        {ph.words.map((w, i) => {
          const k = ease(prog(frame, w.f - 2, 6));
          return (
            <span key={i} style={{ overflow: "hidden", display: "inline-block", paddingBottom: 6 }}>
              <span style={{ ...display(92, w.key ? accent : K.white), display: "inline-block", transform: `translateY(${(1 - k) * 105}%)`, textShadow: "0 4px 24px rgba(0,0,0,0.6)" }}>
                {clean(w.t)}
              </span>
            </span>
          );
        })}
      </div>
    </div>
  );
};

const MaskWord: React.FC<{ ph: Phrase; frame: number; y: number; accent: string; photo?: string }> = ({ ph, frame, y, accent, photo }) => {
  const keyIdx = ph.words.findIndex((w) => w.key);
  const kw = keyIdx >= 0 ? ph.words[keyIdx] : ph.words[ph.words.length - 1];
  const rest = ph.words.filter((w) => w !== kw);
  const k = ease(prog(frame, kw.f - 3, 10));
  const word = clean(kw.t);
  const size = Math.min(230, Math.floor(1700 / Math.max(4, word.length)));
  const ready = usePreloaded(photo ? staticFile(photo) : undefined);
  if (!ready) return null;
  return (
    <div style={{ position: "absolute", left: SAFE.left, width: SAFE.right - SAFE.left, top: y, textAlign: "center" }}>
      <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 54, color: K.bone, marginBottom: 6, opacity: ease(prog(frame, ph.f - 2, 6)) }}>
        {rest.map((w) => clean(w.t)).join(" ")}
      </div>
      <div
        style={{
          ...display(size, "transparent"),
          backgroundImage: photo ? `linear-gradient(${alpha(accent, 0.25)}, ${alpha(accent, 0.25)}), url(${staticFile(photo)})` : undefined,
          backgroundColor: photo ? undefined : accent,
          backgroundSize: "cover",
          backgroundPosition: `${50 + (1 - k) * 20}% 50%`,
          WebkitBackgroundClip: "text",
          backgroundClip: "text",
          WebkitTextStroke: `3px ${K.white}`,
          transform: `scale(${1.25 - 0.25 * k})`,
          opacity: k,
          filter: "drop-shadow(0 10px 30px rgba(0,0,0,0.55))",
        }}
      >
        {word}
      </div>
    </div>
  );
};

const Typewriter: React.FC<{ ph: Phrase; frame: number; y: number; accent: string }> = ({ ph, frame, y, accent }) => {
  const text = ph.words.map((w) => clean(w.t)).join(" ");
  let shown = 0;
  let acc = 0;
  ph.words.forEach((w) => {
    const len = clean(w.t).length + 1;
    const u = clamp01((frame - w.f) / Math.max(3, w.e - w.f));
    shown = Math.max(shown, acc + Math.round(len * u));
    acc += len;
  });
  return (
    <div style={{ position: "absolute", left: SAFE.left, top: y, width: SAFE.right - SAFE.left, fontFamily: MONO, fontWeight: 700, fontSize: 50, color: K.white, lineHeight: 1.25 }}>
      <span style={{ background: alpha(K.ink, 0.72), boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone", padding: "4px 12px" }}>
        {text.slice(0, shown)}
        <span style={{ display: "inline-block", width: 26, height: 46, marginLeft: 4, verticalAlign: "-6px", background: accent, opacity: Math.floor(frame / 8) % 2 ? 1 : 0.2 }} />
      </span>
    </div>
  );
};

export const Captions: React.FC<{
  words: WordT[];
  frame: number; // absoluto
  style: string;
  y: number;
  align: string;
  accent: string;
  photo?: string;
}> = ({ words, frame, style, y, align, accent, photo }) => {
  if (style === "none" || !words.length) return null;
  const list = phrases(words, style === "karaoke" || style === "type" ? 6 : 4, style === "karaoke" ? 34 : 24);
  const [ph] = activePhrase(list, frame);
  if (!ph) return null;
  const out = 1 - prog(frame, ph.e + 10, 5);
  let body: React.ReactNode;
  if (style === "karaoke") body = <Karaoke ph={ph} frame={frame} y={y} accent={accent} />;
  else if (style === "anchored") body = <Anchored ph={ph} frame={frame} y={y} accent={accent} align={align} />;
  else if (style === "mask" && ph.words.some((w) => w.key)) body = <MaskWord ph={ph} frame={frame} y={y} accent={accent} photo={photo} />;
  else if (style === "type") body = <Typewriter ph={ph} frame={frame} y={y} accent={accent} />;
  else body = <Stack ph={ph} frame={frame} y={y} accent={accent} size={style === "stack-xl" ? 124 : 100} />;
  return <div style={{ position: "absolute", inset: 0, opacity: out }}>{body}</div>;
};

// Eco: cuando un gráfico ya escribe el dato, la voz no desaparece de la pantalla.
// Sigue en una franja compacta: cada palabra sube cuando se dice y un bloque de
// acento salta de palabra en palabra (subtítulo interactivo, legible sin audio).
export const EcoCaptions: React.FC<{ words: WordT[]; frame: number; y: number; accent: string; from: number }> = ({ words, frame, y, accent, from }) => {
  if (!words.length) return null;
  const list = phrases(words, 5, 28);
  const [ph] = activePhrase(list, frame);
  if (!ph) return null;
  const enter = ease(prog(frame, Math.max(from, ph.f - 4), 6));
  const out = 1 - prog(frame, ph.e + 12, 5);
  const cur = ph.words.reduce((k, w, i) => (frame >= w.f - 1 ? i : k), 0);
  return (
    <div style={{ position: "absolute", left: SAFE.left, width: SAFE.right - SAFE.left, top: y, display: "flex", justifyContent: "center", opacity: enter * out }}>
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: "6px 4px",
          padding: "12px 16px",
          borderRadius: 16,
          background: alpha(K.ink, 0.62),
          backdropFilter: "blur(12px)",
          borderLeft: `8px solid ${accent}`,
          boxShadow: "0 12px 34px rgba(0,0,0,0.45)",
          transform: `translateY(${(1 - enter) * 16}px)`,
        }}
      >
        {ph.words.map((w, i) => {
          const k = ease(prog(frame, w.f - 3, 6));
          const on = i === cur && frame <= w.e + 4;
          const said = frame >= w.f - 1;
          const pop = on ? 1 + 0.08 * (1 - clamp01((frame - w.f) / 6)) : 1;
          return (
            <span
              key={i}
              style={{
                fontFamily: SANS,
                fontWeight: 800,
                fontSize: 50,
                lineHeight: 1.1,
                padding: "2px 10px 4px",
                borderRadius: 10,
                background: on ? (w.key ? accent : K.white) : "transparent",
                color: on ? (w.key ? K.white : K.ink) : said ? (w.key ? accent : K.white) : alpha(K.white, 0.4),
                transform: `translateY(${-6 * Math.sin(Math.PI * k)}px) scale(${pop})`,
                display: "inline-block",
              }}
            >
              {clean(w.t)}
            </span>
          );
        })}
      </div>
    </div>
  );
};

// Titular de impacto: palabras que entran por máscara con escala; la palabra
// clave en el color de acento con un subrayado que se dibuja.
export const ImpactHeadline: React.FC<{ text: string; keys: string[]; frame: number; y: number; accent: string; size?: number }> = ({
  text,
  keys,
  frame,
  y,
  accent,
  size,
}) => {
  const words = text.replace(/[¡!]/g, "").split(/\s+/).filter(Boolean);
  const longest = Math.max(...words.map((w) => w.length));
  // Ajuste a la caja: ancho útil y alto hasta el borde seguro inferior.
  const maxH = SAFE.bottom - 40 - y;
  let fs = size ?? Math.min(168, Math.floor(1500 / Math.max(6, longest)));
  const lines = (s: number) => {
    const perLine = (SAFE.right - SAFE.left) / (s * 0.5);
    let n = 1;
    let cur = 0;
    words.forEach((w) => {
      const len = w.length + (cur ? 1 : 0);
      if (cur + len > perLine) {
        n += 1;
        cur = w.length;
      } else cur += len;
    });
    return n;
  };
  while (fs > 70 && lines(fs) * fs * 0.98 > maxH) fs -= 6;
  const keyset = new Set(keys.map((k) => k.toLowerCase()));
  return (
    <div style={{ position: "absolute", left: SAFE.left, top: y, width: SAFE.right - SAFE.left, display: "flex", flexWrap: "wrap", gap: "0 24px" }}>
      {words.map((w, i) => {
        const k = ease(prog(frame, -5 + i * 2.5, 8)); // la primera palabra ya está entera en el cuadro 0
        const isKey = keyset.has(w.toLowerCase().replace(/[.,]/g, ""));
        const under = ease(prog(frame, 4 + i * 2.5, 10));
        return (
          <span key={i} style={{ overflow: "hidden", display: "inline-block", position: "relative", paddingBottom: 10 }}>
            <span
              style={{
                ...display(fs, isKey ? accent : K.white),
                display: "inline-block",
                transform: `translateY(${(1 - k) * 100}%) scale(${1.18 - 0.18 * k}) rotate(${(1 - k) * -4}deg)`,
                transformOrigin: "left bottom",
                textShadow: "0 8px 30px rgba(0,0,0,0.55)",
              }}
            >
              {w}
            </span>
            {isKey ? <span style={{ position: "absolute", left: 0, bottom: 4, height: 10, width: `${under * 100}%`, background: accent }} /> : null}
          </span>
        );
      })}
    </div>
  );
};
