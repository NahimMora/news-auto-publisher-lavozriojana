// IgCardLab — placa 1080×1350 del laboratorio (no la usa producción).
//
// Mismo titular, bajada, destacados, localidad y foto que AutomaticInstagramCardV2;
// cambia el diseño. Cuatro familias que decide lab/ig/planner.py por la semántica
// de la nota:
//   duro      policiales/sensibles: foto sobria, cinta de sección, sin emojis.
//   dato      la cifra del titular es el protagonista (monto, %, cantidad, fecha).
//   servicio  información útil: papel claro, foto en polaroid, ícono 3D, "Tomá nota".
//   portada   tapa de revista a foto completa con la identidad de la sección.
// Reglas de lectura en el celular (la placa se ve a ~1/3): titular ≥ 64 px y a lo
// sumo 4 líneas, bajada de una o dos líneas, nada esencial por debajo de 28 px.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { z } from "zod";
import { Headline } from "../v2/components";
import { Fitted, fit } from "../v2/fit";
import { useV2FontsReady } from "../v2/fonts";
import { tokenize } from "../v2/text";
import { TYPE, V2_FONT_SANS, V2_FONT_SERIF, rgba, sectionStyle } from "../v2/tokens";
import { LA_RIOJA_PATH, LA_RIOJA_VIEW } from "../v2/newscast5/laRioja";

export const IgCardLabSchema = z.object({
  version: z.string().default("ig-lab/1"),
  kind: z.enum(["duro", "dato", "servicio", "portada"]),
  titulo: z.string(),
  seccion: z.string(),
  assetFile: z.string().default(""),
  assetFocusY: z.number().default(50),
  highlightTerms: z.array(z.string()).default([]),
  deck: z.string().default(""),
  locality: z.string().default(""),
  figure: z
    .object({ type: z.enum(["money", "percent", "count", "date"]), value: z.string(), unit: z.string().default(""), trend: z.string().nullable().optional() })
    .nullable()
    .default(null),
  emoji: z.object({ file: z.string(), name: z.string() }).nullable().default(null),
  place: z.object({ label: z.string(), x: z.number(), y: z.number() }).nullable().default(null),
  sensitive: z.boolean().default(false),
  theme: z.object({ accent: z.string(), second: z.string(), base: z.string(), pattern: z.string() }),
  tag: z.string().default(""),
  variant: z.number().default(0),
});
export type IgCardLabProps = z.infer<typeof IgCardLabSchema>;

const W = 1080;
const H = 1350;
const M = 64;
const INNER = W - M * 2;
const PAPER = "#F4F0E8";
const INK = "#0B0D12";
const WHITE = "#FFFFFF";

const sans = (size: number, weight = 900, stretch = "condensed"): React.CSSProperties => ({
  fontFamily: `"${V2_FONT_SANS}"`,
  fontWeight: weight,
  fontStretch: stretch,
  fontSize: size,
  lineHeight: 1,
  whiteSpace: "nowrap",
});
const caps = (size: number): React.CSSProperties => ({ ...sans(size, 800, "semi-condensed"), letterSpacing: "0.12em", textTransform: "uppercase" });

// Titular: grande primero; si no entra en 4 líneas, baja hasta 64 px; recién después 5 líneas.
function fitTitle(text: string, width: number, room: number, max: number): Fitted {
  const spec = { text, maxWidth: width, weight: 800, lh: 0.98, stretch: TYPE.cardHeadline.stretch, tracking: -0.012 };
  const four = fit({ ...spec, maxHeight: room, min: 64, max, maxLines: 4 });
  if (!four.overflow) return four;
  return fit({ ...spec, maxHeight: room, min: 50, max: 72, maxLines: 5 });
}
const fitDeck = (text: string, width: number, lines: number, size = 34): Fitted | null =>
  text ? fit({ text, maxWidth: width, maxHeight: lines * size * 1.25, min: 30, max: size, weight: 500, lh: 1.25, family: V2_FONT_SERIF, italic: true, maxLines: lines }) : null;

const Title: React.FC<{ p: IgCardLabProps; fitted: Fitted; color: string; accent: string; hiText?: string }> = ({ p, fitted, color, accent, hiText = WHITE }) => (
  <Headline
    fitted={fitted}
    tokens={tokenize(p.titulo, p.highlightTerms, 1)}
    color={color}
    accent={accent}
    weight={800}
    stretch={TYPE.cardHeadline.stretch}
    tracking={-0.012}
    mode="none"
    start={0}
    stagger={0}
    highlightText={hiText}
  />
);

const Deck: React.FC<{ fitted: Fitted; color: string }> = ({ fitted, color }) => (
  <div style={{ fontFamily: `"${V2_FONT_SERIF}"`, fontStyle: "italic", fontWeight: 500, fontSize: fitted.fontSize, lineHeight: `${fitted.lineHeight}px`, color }}>
    {fitted.lines.map((l, i) => (
      <div key={i} style={{ whiteSpace: "nowrap" }}>
        {l}
      </div>
    ))}
  </div>
);

// ── Piezas comunes ──────────────────────────────────────────────────────
const Brand: React.FC<{ dark?: boolean }> = ({ dark = true }) => (
  <div style={{ position: "absolute", left: M - 16, top: 48, display: "flex", alignItems: "center", gap: 14, padding: "12px 22px 12px 14px", backgroundColor: dark ? INK : WHITE, borderRadius: 6 }}>
    <Img src={staticFile("logo.png")} style={{ width: 50, height: 50, objectFit: "contain" }} />
    <span style={{ ...sans(32), letterSpacing: "0.03em", color: dark ? WHITE : INK }}>LA VOZ RIOJANA</span>
  </div>
);

const SectionChip: React.FC<{ label: string; color: string; text?: string; top?: number }> = ({ label, color, text = WHITE, top = 58 }) => (
  <div style={{ position: "absolute", right: M - 16, top, padding: "14px 22px 12px", backgroundColor: color, color: text, borderRadius: 6, ...caps(28) }}>{label}</div>
);

const Footer: React.FC<{ color: string; bg?: string }> = ({ color, bg }) => (
  <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 84, backgroundColor: bg, display: "flex", alignItems: "center", justifyContent: "space-between", padding: `0 ${M}px` }}>
    <span style={{ ...caps(26), color }}>
      <span style={{ opacity: 0.75 }}>Nota completa en </span>lavozriojana.com
    </span>
    <span style={{ ...sans(28, 700, "semi-condensed"), color, opacity: 0.85 }}>@lavozriojana.ok</span>
  </div>
);

// Localidad (la misma que calcula producción): pin + nombre, siempre visible.
const PlaceChip: React.FC<{ text: string; x: number; y: number; dark?: boolean; accent: string; right?: boolean }> = ({ text, x, y, dark = true, accent, right }) =>
  text ? (
    <div style={{ position: "absolute", ...(right ? { right: x } : { left: x }), top: y, display: "flex", alignItems: "center", gap: 10, padding: "10px 20px 8px 14px", backgroundColor: dark ? WHITE : INK, color: dark ? INK : WHITE, borderRadius: 6, ...sans(34, 900, "condensed") }}>
      <svg viewBox="0 0 24 24" style={{ width: 30, height: 30 }}>
        <path fill={accent} d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.6A2.6 2.6 0 1 1 12 6.4a2.6 2.6 0 0 1 0 5.2z" />
      </svg>
      {text}
    </div>
  ) : null;

// Trama de la sección (identidad sin texto): puntos, retícula, topografía, más.
const Pattern: React.FC<{ kind: string; color: string; top: number; height: number; opacity?: number }> = ({ kind, color, top, height, opacity = 1 }) => {
  const bg: Record<string, React.CSSProperties> = {
    dots: { backgroundImage: `radial-gradient(${color} 2px, transparent 2.6px)`, backgroundSize: "22px 22px" },
    blueprint: { backgroundImage: `linear-gradient(${color} 1.5px, transparent 1.5px), linear-gradient(90deg, ${color} 1.5px, transparent 1.5px)`, backgroundSize: "48px 48px" },
    notebook: { backgroundImage: `linear-gradient(${color} 2px, transparent 2px)`, backgroundSize: "100% 46px" },
    receipt: { backgroundImage: `repeating-linear-gradient(90deg, ${color} 0 2px, transparent 2px 14px)` },
    plus: { backgroundImage: `radial-gradient(${color} 2.4px, transparent 3px)`, backgroundSize: "38px 38px" },
    topo: { backgroundImage: `repeating-radial-gradient(circle at 80% 20%, transparent 0 26px, ${color} 26px 28px)` },
    hazard: { backgroundImage: `repeating-linear-gradient(135deg, ${color} 0 14px, transparent 14px 40px)` },
  };
  const s = bg[kind];
  if (!s) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top,
        height,
        ...s,
        opacity,
        maskImage: "linear-gradient(160deg, black 0%, transparent 75%)",
        WebkitMaskImage: "linear-gradient(160deg, black 0%, transparent 75%)",
      }}
    />
  );
};

// Ícono 3D (Fluent Emoji) con sombra de contacto: objeto, no dibujo plano.
const Sticker: React.FC<{ file: string; size: number; x: number; y: number; rot?: number }> = ({ file, size, x, y, rot = -8 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: size, height: size, transform: `rotate(${rot}deg)` }}>
    <div style={{ position: "absolute", left: size * 0.12, right: size * 0.12, bottom: -size * 0.04, height: size * 0.16, borderRadius: "50%", backgroundColor: "rgba(0,0,0,0.35)", filter: `blur(${size * 0.06}px)` }} />
    <Img src={staticFile(file)} style={{ position: "absolute", inset: 0, width: size, height: size, objectFit: "contain" }} />
  </div>
);

// Ubicación: silueta de La Rioja con el punto de la localidad (nunca se adivina un punto).
const Locator: React.FC<{ place: NonNullable<IgCardLabProps["place"]>; accent: string; x: number; y: number; w: number; dark?: boolean }> = ({ place, accent, x, y, w, dark = true }) => {
  const h = (w * LA_RIOJA_VIEW.h) / LA_RIOJA_VIEW.w;
  const ink = dark ? WHITE : INK;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, display: "flex", flexDirection: "column", alignItems: "center", gap: 10 }}>
      <svg viewBox={`0 0 ${LA_RIOJA_VIEW.w} ${LA_RIOJA_VIEW.h}`} style={{ width: w, height: h, overflow: "visible", filter: "drop-shadow(0 10px 18px rgba(0,0,0,0.35))" }}>
        <path d={LA_RIOJA_PATH} fill={rgba(ink, dark ? 0.16 : 0.08)} stroke={ink} strokeWidth={14} strokeLinejoin="round" />
        <circle cx={place.x} cy={place.y} r={95} fill={rgba(accent, 0.28)} />
        <circle cx={place.x} cy={place.y} r={48} fill={accent} stroke={WHITE} strokeWidth={14} />
      </svg>
      <span style={{ ...caps(26), color: ink, textShadow: dark ? "0 2px 10px rgba(0,0,0,0.6)" : "none" }}>{place.label}</span>
    </div>
  );
};

// Cifra protagonista. Fecha = hoja de calendario; el resto = bloque de color con la unidad.
const Figure: React.FC<{ f: NonNullable<IgCardLabProps["figure"]>; accent: string; x: number; y: number; maxW: number }> = ({ f, accent, x, y, maxW }) => {
  if (f.type === "date") {
    return (
      <div style={{ position: "absolute", left: x, top: y, width: 300, borderRadius: 18, overflow: "hidden", backgroundColor: WHITE, boxShadow: "0 24px 50px rgba(0,0,0,0.35)" }}>
        <div style={{ height: 78, backgroundColor: accent, display: "flex", alignItems: "center", justifyContent: "center", ...caps(36), color: WHITE }}>{f.unit}</div>
        <div style={{ height: 210, display: "flex", alignItems: "center", justifyContent: "center", ...sans(190), color: INK }}>{f.value}</div>
      </div>
    );
  }
  const valueFit = fit({ text: f.value, maxWidth: maxW - 80, maxHeight: 220, min: 90, max: 210, weight: 900, lh: 0.9, stretch: "condensed", maxLines: 1 });
  const unit = f.type === "percent" ? f.unit : f.unit;
  const unitFit = unit ? fit({ text: unit.toLocaleUpperCase("es-AR"), maxWidth: maxW - 80, maxHeight: 50, min: 28, max: 44, weight: 800, lh: 1, stretch: "semi-condensed", maxLines: 1 }) : null;
  const arrow = f.trend === "down" ? "▼" : f.trend === "up" ? "▲" : "";
  return (
    <div style={{ position: "absolute", left: x, top: y, padding: "26px 40px 30px", backgroundColor: accent, borderRadius: 18, boxShadow: "0 24px 50px rgba(0,0,0,0.35)", color: WHITE }}>
      <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
        {arrow ? <span style={{ ...sans(valueFit.fontSize * 0.45) }}>{arrow}</span> : null}
        <span style={{ ...sans(valueFit.fontSize), lineHeight: 0.9, letterSpacing: "-0.02em" }}>{f.value}</span>
      </div>
      {unitFit ? <div style={{ ...caps(unitFit.fontSize), marginTop: 12, letterSpacing: "0.06em" }}>{unit}</div> : null}
    </div>
  );
};

const Photo: React.FC<{ p: IgCardLabProps; style?: React.CSSProperties; filter?: string }> = ({ p, style, filter }) =>
  p.assetFile ? (
    <Img src={staticFile(p.assetFile)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `50% ${p.assetFocusY}%`, filter, ...style }} />
  ) : (
    <div style={{ width: "100%", height: "100%", backgroundColor: INK }} />
  );

// ── duro ─────────────────────────────────────────────────────────────────
const Duro: React.FC<{ p: IgCardLabProps; label: string }> = ({ p, label }) => {
  const { accent } = p.theme;
  // Luto (nota sensible): el acento es gris claro; el texto sobre él va en tinta.
  const onAccent = p.sensitive ? INK : WHITE;
  const photoH = 760;
  const textTop = photoH + 40;
  const deck = fitDeck(p.deck, INNER, 2, 32);
  const room = H - 84 - 40 - textTop - (deck ? deck.height + 24 : 0);
  const title = fitTitle(p.titulo, INNER, room, 92);
  return (
    <AbsoluteFill style={{ backgroundColor: INK }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: photoH, overflow: "hidden" }}>
        <Photo p={p} filter="saturate(0.82) contrast(1.06)" />
      </div>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 260, background: `linear-gradient(180deg, ${rgba(INK, 0.6)}, ${rgba(INK, 0)})` }} />
      <div style={{ position: "absolute", left: 0, top: photoH - 260, width: W, height: 262, background: `linear-gradient(180deg, ${rgba(INK, 0)}, ${INK})` }} />
      <Brand />
      {/* Cinta de sección cruzando el borde de la foto: el único color fuerte */}
      <div style={{ position: "absolute", left: 0, top: photoH - 86, display: "flex", alignItems: "stretch", height: 72 }}>
        <div style={{ display: "flex", alignItems: "center", padding: `0 26px 0 ${M}px`, backgroundColor: accent, ...caps(32), color: onAccent }}>{label}</div>
        {p.locality ? <div style={{ display: "flex", alignItems: "center", padding: "0 24px", backgroundColor: WHITE, ...caps(30), color: INK }}>{p.locality}</div> : null}
        {p.figure ? <div style={{ display: "flex", alignItems: "center", padding: "0 24px", backgroundColor: INK, border: `3px solid ${WHITE}`, ...caps(30), color: WHITE }}>{`${p.figure.value} ${p.figure.unit}`}</div> : null}
      </div>
      <div style={{ position: "absolute", left: M, top: textTop, width: INNER }}>
        <Title p={p} fitted={title} color={WHITE} accent={accent} hiText={onAccent} />
        {deck ? (
          <div style={{ marginTop: 24 }}>
            <Deck fitted={deck} color={rgba(WHITE, 0.78)} />
          </div>
        ) : null}
      </div>
      <Footer color={rgba(WHITE, 0.8)} />
    </AbsoluteFill>
  );
};

// ── dato ─────────────────────────────────────────────────────────────────
const Dato: React.FC<{ p: IgCardLabProps; label: string }> = ({ p, label }) => {
  const { accent, base, pattern, second } = p.theme;
  const photoH = 700;
  const figTop = photoH - 200;
  const textTop = photoH + 170;
  const deck = fitDeck(p.deck, INNER, 1, 32);
  const room = H - 84 - 30 - textTop - (deck ? deck.height + 18 : 0);
  const title = fitTitle(p.titulo, INNER, room, 84);
  return (
    <AbsoluteFill style={{ backgroundColor: base }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: photoH, overflow: "hidden" }}>
        <Photo p={p} />
      </div>
      <div style={{ position: "absolute", left: 0, top: photoH - 320, width: W, height: 322, background: `linear-gradient(180deg, ${rgba(base, 0)}, ${base})` }} />
      <Pattern kind={pattern} color={rgba(second, 0.1)} top={photoH} height={H - photoH} />
      <Brand />
      <SectionChip label={label} color={accent} />
      <PlaceChip text={p.locality} x={M - 16} y={140} accent={accent} right />
      {p.figure ? <Figure f={p.figure} accent={accent} x={M} y={figTop} maxW={720} /> : null}
      {p.emoji ? <Sticker file={p.emoji.file} size={230} x={W - M - 250} y={figTop - 20} rot={8} /> : null}
      {p.place && !p.emoji ? <Locator place={p.place} accent={accent} x={W - M - 190} y={figTop - 40} w={190} /> : null}
      <div style={{ position: "absolute", left: M, top: textTop, width: INNER }}>
        <Title p={p} fitted={title} color={WHITE} accent={accent} />
        {deck ? (
          <div style={{ marginTop: 18 }}>
            <Deck fitted={deck} color={rgba(WHITE, 0.8)} />
          </div>
        ) : null}
      </div>
      <Footer color={rgba(WHITE, 0.85)} bg={rgba(INK, 0.35)} />
    </AbsoluteFill>
  );
};

// ── servicio ─────────────────────────────────────────────────────────────
// Papel teñido con el color de la sección; dos variantes estables por nota.
const tint = (hex: string, k: number) => {
  const c = hex.replace("#", "");
  const mixc = (i: number, base: number) => Math.round(base + (parseInt(c.substring(i, i + 2), 16) - base) * k);
  return `rgb(${mixc(0, 0xf4)}, ${mixc(2, 0xf0)}, ${mixc(4, 0xe8)})`;
};

const Servicio: React.FC<{ p: IgCardLabProps; label: string }> = ({ p, label }) => {
  const { accent, pattern } = p.theme;
  const paper = tint(accent, 0.13);
  const deck = fitDeck(p.deck, INNER, 2, 32);
  if (p.variant === 1) {
    // Ficha: titular sobre el color de la sección arriba; la foto abajo como tarjeta.
    const headTop = 170;
    const title = fitTitle(p.titulo, INNER, 400, 88);
    const headBottom = headTop + 70 + title.height + 50;
    const photoTop = headBottom + 40;
    const photoBottom = H - 84 - (deck ? deck.height + 50 : 40);
    return (
      <AbsoluteFill style={{ backgroundColor: paper }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: W, height: headBottom, backgroundColor: accent }} />
        <Pattern kind={pattern} color={rgba(WHITE, 0.14)} top={0} height={headBottom} />
        <Brand />
        <SectionChip label={label} color={INK} />
        {p.tag ? <div style={{ position: "absolute", left: M, top: headTop, ...caps(30), color: WHITE, opacity: 0.9 }}>● {p.tag}</div> : null}
        <div style={{ position: "absolute", left: M, top: headTop + 70, width: INNER }}>
          <Title p={p} fitted={title} color={WHITE} accent={INK} />
        </div>
        <div style={{ position: "absolute", left: M - 16, right: M - 16, top: photoTop, height: photoBottom - photoTop, borderRadius: 22, overflow: "hidden", boxShadow: "0 24px 50px rgba(20,23,28,0.25)" }}>
          <Photo p={p} />
        </div>
        <PlaceChip text={p.locality} x={M + 8} y={photoTop + 24} accent={accent} />
        {p.emoji ? <Sticker file={p.emoji.file} size={230} x={W - M - 220} y={photoTop - 120} rot={9} /> : null}
        {deck ? (
          <div style={{ position: "absolute", left: M, top: photoBottom + 22, width: INNER }}>
            <Deck fitted={deck} color="#3D424A" />
          </div>
        ) : null}
        <Footer color={WHITE} bg={INK} />
      </AbsoluteFill>
    );
  }
  const cardTop = 190;
  const cardH = 560;
  const textTop = cardTop + cardH + 70;
  const room = H - 84 - 24 - textTop - (deck ? deck.height + 20 : 0);
  const title = fitTitle(p.titulo, INNER, room, 84);
  return (
    <AbsoluteFill style={{ backgroundColor: paper }}>
      <Pattern kind={pattern} color={rgba(accent, 0.18)} top={0} height={H} />
      <Brand />
      <SectionChip label={label} color={accent} />
      {/* Foto en polaroid: material de consulta, no noticia de impacto */}
      <div style={{ position: "absolute", left: (W - 900) / 2, top: cardTop, width: 900, height: cardH, padding: 18, backgroundColor: WHITE, transform: "rotate(-2.2deg)", boxShadow: "0 30px 60px rgba(20,23,28,0.28)", borderRadius: 6 }}>
        <div style={{ width: "100%", height: "100%", overflow: "hidden", borderRadius: 2 }}>
          <Photo p={p} />
        </div>
      </div>
      <PlaceChip text={p.locality} x={M + 20} y={cardTop + 40} accent={accent} />
      {p.tag ? (
        <div style={{ position: "absolute", left: M, top: cardTop + cardH - 30, display: "flex", alignItems: "center", gap: 14, padding: "14px 26px 12px", backgroundColor: INK, color: WHITE, borderRadius: 40, transform: "rotate(-2.2deg)", ...caps(32) }}>
          <span style={{ width: 14, height: 14, borderRadius: 7, backgroundColor: accent }} />
          {p.tag}
        </div>
      ) : null}
      {p.emoji ? <Sticker file={p.emoji.file} size={250} x={W - M - 230} y={cardTop + cardH - 190} rot={10} /> : null}
      {p.place && !p.emoji ? <Locator place={p.place} accent={accent} x={W - M - 170} y={cardTop + cardH - 160} w={170} dark={false} /> : null}
      <div style={{ position: "absolute", left: M, top: textTop, width: INNER }}>
        <Title p={p} fitted={title} color={INK} accent={accent} />
        {deck ? (
          <div style={{ marginTop: 20 }}>
            <Deck fitted={deck} color="#4A4F57" />
          </div>
        ) : null}
      </div>
      <Footer color={WHITE} bg={accent} />
    </AbsoluteFill>
  );
};

// ── portada ──────────────────────────────────────────────────────────────
const Portada: React.FC<{ p: IgCardLabProps; label: string }> = ({ p, label }) => {
  const { accent, base, second } = p.theme;
  const bottom = H - 84 - 44;
  const deck = fitDeck(p.deck, INNER, 2, 34);
  const title = fitTitle(p.titulo, INNER, 470, 104);
  const textTop = bottom - title.height - (deck ? deck.height + 22 : 0);
  return (
    <AbsoluteFill style={{ backgroundColor: base }}>
      <AbsoluteFill>
        <Photo p={p} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: 360, background: `linear-gradient(180deg, ${rgba(base, 0.78)}, ${rgba(base, 0)})` }} />
      <div style={{ position: "absolute", left: 0, top: textTop - 300, width: W, bottom: 0, background: `linear-gradient(180deg, ${rgba(base, 0)} 0%, ${rgba(base, 0.82)} 38%, ${base} 70%)` }} />
      <Brand />
      <div style={{ position: "absolute", left: 0, top: 150, display: "flex", alignItems: "stretch", height: 84 }}>
        <div style={{ display: "flex", alignItems: "center", padding: `0 30px 0 ${M}px`, backgroundColor: accent, ...caps(44), color: WHITE }}>{label}</div>
        <div style={{ width: 18, backgroundColor: second }} />
      </div>
      <PlaceChip text={p.locality} x={M} y={150 + 84 + 18} accent={accent} />
      {p.place ? <Locator place={p.place} accent={accent} x={W - M - 200} y={150} w={200} /> : null}
      {p.emoji ? <Sticker file={p.emoji.file} size={200} x={W - M - 200} y={textTop - 200} rot={-10} /> : null}
      <div style={{ position: "absolute", left: M, top: textTop, width: INNER }}>
        <Title p={p} fitted={title} color={WHITE} accent={accent} />
        {deck ? (
          <div style={{ marginTop: 22, display: "flex", gap: 20 }}>
            <div style={{ width: 6, backgroundColor: second, flexShrink: 0 }} />
            <Deck fitted={deck} color={rgba(WHITE, 0.86)} />
          </div>
        ) : null}
      </div>
      <Footer color={rgba(WHITE, 0.85)} />
    </AbsoluteFill>
  );
};

export const IgCardLab: React.FC<IgCardLabProps> = (p) => {
  const ready = useV2FontsReady();
  if (!ready) return <AbsoluteFill style={{ backgroundColor: PAPER }} />;
  const label = sectionStyle(p.seccion).label;
  if (p.kind === "duro") return <Duro p={p} label={label} />;
  if (p.kind === "dato") return <Dato p={p} label={label} />;
  if (p.kind === "servicio") return <Servicio p={p} label={label} />;
  return <Portada p={p} label={label} />;
};
