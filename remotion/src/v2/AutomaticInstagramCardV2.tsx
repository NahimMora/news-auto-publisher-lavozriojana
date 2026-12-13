// AutomaticInstagramCardV2 — post 1080×1350 del Visual System V2
// (revisión 2026-10-18: "portada", más elementos y menos aire vacío).
//
//   · Foto a sangre arriba que se funde con el fondo; el titular la monta en
//     el borde (portada de revista, no tarjeta).
//   · Pestaña de marca (sello + LA VOZ RIOJANA) y pestaña de sección
//     (+ localidad) sobre la foto.
//   · Franja de acento a la izquierda, bajada con barra, trama de puntos y la
//     sección como marca de agua detrás del texto.
//   · Banda de pie con el color de la sección: "Nota completa en
//     lavozriojana.com →", fecha y @lavozriojana.
//
// Variantes por reglas: foto horizontal/cuadrada → foto arriba; foto
// vertical → foto a pantalla completa con el texto sobre un velo; sin foto →
// póster en el color de la sección. Con la rotación T02
// (``T02_LAYOUT_ROTATION_ENABLED``, decidida en Python) llegan además
// "localidad" (portada con la localidad en grande) y "bloque" (bloque de color
// con el titular y la foto debajo). Dos tonos: tinta
// (policiales, deportes, espectáculos, urgentes) y papel (el resto).
// Props compatibles con AutomaticInstagramCardSchema (V1) + opcionales V2.
import React from "react";
import { Edition, editionSchema } from "./Edition";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { z } from "zod";
import { Grain } from "../shared/Grain";
import { Headline } from "./components";
import { Fitted, fit } from "./fit";
import { useV2FontsReady } from "./fonts";
import { Token, tokenize } from "./text";
import { C, IG, SectionStyle, TYPE, V2_FONT_SANS, V2_FONT_SERIF, rgba, sectionStyle } from "./tokens";

export const AUTOMATIC_IG_V2_W = IG.w;
export const AUTOMATIC_IG_V2_H = IG.h;

export const AutomaticInstagramCardV2Schema = z.object({
  edition: editionSchema.optional(),
  titulo: z.string(),
  seccion: z.string(),
  assetFile: z.string().default(""),
  assetOrientation: z.enum(["landscape", "portrait", "square"]).optional(),
  highlightTerms: z.array(z.string()).default([]),
  locality: z.string().default(""),
  deck: z.string().default(""),
  deckRequired: z.boolean().optional(),
  // Aceptados por compatibilidad con el contrato V1; V2 no los usa.
  imageTreatment: z.string().default("auto"),
  publicationStyle: z.string().default("automatic"),
  // Opcionales V2.
  assetWidth: z.number().default(0),
  assetHeight: z.number().default(0),
  breaking: z.boolean().default(false),
  update: z.boolean().default(false),
  // "papel"/"tinta" fuerzan el tono; "cintas" fuerza foto completa;
  // "localidad" y "bloque" son los diseños de la rotación T02.
  layout: z.enum(["auto", "papel", "tinta", "cintas", "poster", "localidad", "bloque"]).default("auto"),
  dateLabel: z.string().default(""),
  // Reglas de crecimiento (T02, GROWTH_IMAGE_RULES_ENABLED). Apagado = render
  // idéntico al anterior.
  growth: z.boolean().default(false),
  // Foco vertical de la foto (0–100 %). 50 = centro, el comportamiento previo.
  assetFocusY: z.number().min(0).max(100).default(50),
});

export type AutomaticInstagramCardV2Props = z.infer<typeof AutomaticInstagramCardV2Schema>;

type Layout = "papel" | "tinta" | "cintas" | "poster" | "localidad" | "bloque";

const M = IG.margin; // 64
const INNER_W = IG.w - M * 2;
const STRIPE = 12;
const FOOT_H = 92;

function aspectOf(props: AutomaticInstagramCardV2Props): number {
  if (props.assetWidth > 0 && props.assetHeight > 0) return props.assetWidth / props.assetHeight;
  if (props.assetOrientation === "portrait") return 0.8;
  if (props.assetOrientation === "square") return 1;
  return 1.6;
}

export function resolveCardLayout(props: AutomaticInstagramCardV2Props, style: SectionStyle): Layout {
  if (props.layout !== "auto") return props.assetFile || props.layout === "poster" ? props.layout : "poster";
  if (!props.assetFile) return "poster";
  if (aspectOf(props) <= 0.87) return "cintas";
  return style.tone === "ink" || props.breaking ? "tinta" : "papel";
}

const fitDeck = (text: string, width: number, size: number, maxLines: number): Fitted | null =>
  text
    ? fit({ text, maxWidth: width, maxHeight: maxLines * size * TYPE.deck.lh, min: Math.max(26, size - 4), max: size, weight: 500, lh: TYPE.deck.lh, family: V2_FONT_SERIF, italic: true, maxLines })
    : null;

const fitHeadline = (text: string, width: number, maxHeight: number, min: number, max: number, maxLines = 5) =>
  fit({
    text,
    maxWidth: width,
    maxHeight,
    min,
    max,
    weight: TYPE.cardHeadline.weight,
    lh: TYPE.cardHeadline.lh,
    stretch: TYPE.cardHeadline.stretch,
    tracking: TYPE.cardHeadline.tracking,
    maxLines,
  });

const caps: React.CSSProperties = {
  fontFamily: `"${V2_FONT_SANS}"`,
  fontWeight: 800,
  fontStretch: "semi-condensed",
  letterSpacing: "0.14em",
  textTransform: "uppercase",
  whiteSpace: "nowrap",
  lineHeight: 1,
};

// ── Piezas comunes ──────────────────────────────────────────────────────
// Pestaña de marca: sello + wordmark sobre tinta, pegada al borde izquierdo.
const BrandTab: React.FC<{ accent: string }> = ({ accent }) => (
  <div style={{ position: "absolute", left: 0, top: 44, height: 76, display: "flex", alignItems: "center", gap: 16, padding: `0 26px 0 ${M - 16}px`, backgroundColor: C.ink }}>
    <Img src={staticFile("logo.png")} style={{ width: 56, height: 56, objectFit: "contain" }} />
    <div style={{ display: "flex", alignItems: "baseline", gap: 9, fontFamily: `"${V2_FONT_SANS}"`, fontWeight: 900, fontStretch: "condensed", fontSize: 31, letterSpacing: "0.04em", color: C.white, lineHeight: 1 }}>
      <span>LA VOZ</span>
      <span>RIOJANA</span>
      <span style={{ width: 9, height: 9, backgroundColor: accent, alignSelf: "center" }} />
    </div>
  </div>
);

// Pestaña de sección (+ hasta dos lugares, "Capital · Chilecito") en el color
// de la sección, borde derecho. Con texto largo la letra baja para no pisar la
// marca: el ancho libre es lo que queda a la derecha de la pestaña de marca.
const TAB_TEXT_W = IG.w - 420 - 24 - (M - 8) - 30;
// Actualización de un hecho ya publicado: pestaña ámbar debajo de la sección.
const UPDATE_FILL = "#E3A008";

// Con ``growth`` las piezas chicas suben de cuerpo: a 360 px de ancho (celular)
// el post se ve a 1/3, y 15–19 px quedaban en 5–6 px reales.
const GROWTH_UI = { tabMin: 18, tabMax: 24, footSmall: 28, footBrand: 30, deck: 36 } as const;

const SectionTab: React.FC<{ style: SectionStyle; locality: string; fill?: string; update?: boolean; growth?: boolean }> = ({ style, locality, fill, update, growth }) => {
  const chars = style.label.length + locality.length;
  const size = Math.max(growth ? GROWTH_UI.tabMin : 15, Math.min(growth ? GROWTH_UI.tabMax : 22, Math.floor(TAB_TEXT_W / (chars * 0.68))));
  return (
    <>
      <div style={{ position: "absolute", right: 0, top: 54, height: 56, display: "flex", alignItems: "center", gap: 14, padding: `0 ${M - 8}px 0 24px`, backgroundColor: fill ?? style.field, ...caps, fontSize: size, color: C.white }}>
        <span>{style.label}</span>
        {locality ? (
          <>
            <span style={{ width: 2, height: 22, backgroundColor: rgba(C.white, 0.55) }} />
            <span style={{ fontWeight: 600, letterSpacing: "0.1em" }}>{locality}</span>
          </>
        ) : null}
      </div>
      {update ? (
        <div style={{ position: "absolute", right: 0, top: 110, height: 46, display: "flex", alignItems: "center", padding: `0 ${M - 8}px 0 22px`, backgroundColor: UPDATE_FILL, ...caps, fontSize: 21, fontWeight: 900, color: C.ink }}>
          Actualización
        </div>
      ) : null}
    </>
  );
};

// Banda de pie: llamado a la nota + fecha + cuenta.
const FooterBand: React.FC<{ color: string; dateLabel: string; growth?: boolean }> = ({ color, dateLabel, growth }) => {
  const small: React.CSSProperties = growth ? { letterSpacing: "0.1em" } : {};
  const mute = rgba(C.white, growth ? 0.86 : 0.78);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: FOOT_H, backgroundColor: color, display: "flex", alignItems: "center", justifyContent: "space-between", padding: `0 ${M}px 0 ${M}px` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <span style={{ ...caps, ...small, fontSize: growth ? GROWTH_UI.footSmall : 21, color: mute }}>Nota completa en</span>
        <span style={{ ...caps, ...small, fontSize: growth ? GROWTH_UI.footBrand : 23, color: C.white }}>lavozriojana.com</span>
        <span style={{ ...caps, fontSize: 26, color: C.white, letterSpacing: 0 }}>→</span>
      </div>
      {/* Con ``growth`` el llamado a la nota sube a 28–30 px y la fecha se omite:
          Instagram ya muestra la fecha del post y las dos no entran legibles. */}
      {growth ? null : <span style={{ ...caps, fontSize: 19, color: mute }}>{dateLabel || "@lavozriojana"}</span>}
    </div>
  );
};

const LeftStripe: React.FC<{ color: string; top?: number }> = ({ color, top = 0 }) => (
  <div style={{ position: "absolute", left: 0, top, bottom: FOOT_H, width: STRIPE, backgroundColor: color }} />
);

// Trama de puntos (referencia a la impresión), desvanecida hacia arriba.
const Halftone: React.FC<{ color: string; top: number; height: number; opacity?: number }> = ({ color, top, height, opacity = 1 }) => (
  <div
    style={{
      position: "absolute",
      right: 0,
      top,
      width: IG.w * 0.55,
      height,
      backgroundImage: `radial-gradient(${color} 1.7px, transparent 2px)`,
      backgroundSize: "15px 15px",
      maskImage: "linear-gradient(200deg, black 0%, transparent 70%)",
      WebkitMaskImage: "linear-gradient(200deg, black 0%, transparent 70%)",
      opacity,
    }}
  />
);

const Watermark: React.FC<{ label: string; bottom: number; color: string }> = ({ label, bottom, color }) => {
  const text = label.toLocaleUpperCase("es-AR");
  const fitted = fit({ text, maxWidth: INNER_W + 40, maxHeight: 220, min: 80, max: 220, weight: 900, lh: 1, stretch: "condensed", tracking: -0.01, maxLines: 1 });
  return (
    <div
      style={{
        position: "absolute",
        left: M - 6,
        bottom,
        fontFamily: `"${V2_FONT_SANS}"`,
        fontWeight: 900,
        fontStretch: "condensed",
        fontSize: fitted.fontSize,
        lineHeight: 0.8,
        letterSpacing: "-0.01em",
        color: "transparent",
        WebkitTextStroke: `2px ${color}`,
        whiteSpace: "nowrap",
      }}
    >
      {text}
    </div>
  );
};

const DeckBlock: React.FC<{ fitted: Fitted; color: string; accent: string }> = ({ fitted, color, accent }) => (
  <div style={{ display: "flex", gap: 22 }}>
    <div style={{ width: 6, backgroundColor: accent, flexShrink: 0 }} />
    <div style={{ fontFamily: `"${V2_FONT_SERIF}"`, fontStyle: "italic", fontWeight: 500, fontSize: fitted.fontSize, lineHeight: `${fitted.lineHeight}px`, color }}>
      {fitted.lines.map((l, i) => (
        <div key={i} style={{ whiteSpace: "nowrap" }}>
          {l}
        </div>
      ))}
    </div>
  </div>
);

const StaticHeadline: React.FC<{ fitted: Fitted; tokens: Token[]; color: string; accent: string }> = ({ fitted, tokens, color, accent }) => (
  <Headline
    fitted={fitted}
    tokens={tokens}
    color={color}
    accent={accent}
    weight={TYPE.cardHeadline.weight}
    stretch={TYPE.cardHeadline.stretch}
    tracking={TYPE.cardHeadline.tracking}
    mode="none"
    start={0}
    stagger={0}
  />
);

interface TextPlan {
  headline: Fitted;
  deck: Fitted | null;
  height: number;
}

const DECK_GAP = 26;

// Con ``growth`` se intenta primero un plan más legible en el celular:
// titular de 4 líneas como máximo y ≥ 64 px, bajada de 36 px. Si no entra,
// se usa el plan anterior completo (nunca se corta ni se achica de más).
function planGrowth(title: string, deckText: string, room: number, width: number, maxSize: number): TextPlan | null {
  const deck3 = fitDeck(deckText, width - 28, GROWTH_UI.deck, 3);
  const deck2 = fitDeck(deckText, width - 28, GROWTH_UI.deck, 2);
  const attempts: [Fitted | null, number][] = [
    [deck3, 72],
    [deck2, 64],
    [null, 64],
  ];
  for (const [deck, min] of attempts) {
    const deckH = deck ? deck.height + DECK_GAP : 0;
    const headline = fitHeadline(title, width, room - deckH, min, maxSize, 4);
    if (!headline.overflow) return { headline, deck, height: headline.height + deckH };
  }
  return null;
}

// Titular protagonista: primero con bajada y tamaño grande; si no entra,
// se achica; recién al final se omite la bajada (nunca se corta el titular).
function planText(title: string, deckText: string, room: number, width: number, maxSize = 96, growth = false): TextPlan {
  const grown = growth ? planGrowth(title, deckText, room, width, maxSize) : null;
  if (grown) return grown;
  const deck3 = fitDeck(deckText, width - 28, TYPE.deck.size, 3);
  const deck2 = fitDeck(deckText, width - 28, TYPE.deck.size, 2);
  const attempts: [Fitted | null, number][] = [
    [deck3, 72],
    [deck2, 64],
    [deck2, TYPE.cardHeadline.min],
    [null, TYPE.cardHeadline.min],
  ];
  for (const [deck, min] of attempts) {
    const deckH = deck ? deck.height + DECK_GAP : 0;
    const headline = fitHeadline(title, width, room - deckH, min, maxSize, 5);
    if (!headline.overflow) return { headline, deck, height: headline.height + deckH };
  }
  const headline = fitHeadline(title, width, room, 40, 60, 6);
  return { headline, deck: null, height: headline.height };
}

// ── Foto arriba (papel / tinta) ─────────────────────────────────────────
const PhotoTop: React.FC<{ props: AutomaticInstagramCardV2Props; style: SectionStyle; ink: boolean; tokens: Token[] }> = ({ props, style, ink, tokens }) => {
  const bg = ink ? C.ink : C.paper;
  const textColor = ink ? C.white : C.paperInk;
  const aspect = aspectOf(props);
  const textW = INNER_W;
  const textBottom = IG.h - FOOT_H - 40;
  const overlap = 96; // el titular monta el borde inferior de la foto
  // Recorte máximo de la foto: ~40 % del ancho sobre su proporción natural.
  const natural = IG.w / aspect;
  const maxPhoto = Math.round(Math.min(1000, Math.max(560, natural * 1.65)));
  // El titular manda: se busca la foto más alta que deja un titular ≥ 70 px.
  let plan: TextPlan | null = null;
  for (let h = Math.min(maxPhoto, 820); h >= 520; h -= 20) {
    const candidate = planText(props.titulo, props.deck, textBottom - (h - overlap), textW, 96, props.growth);
    if (props.deckRequired && !candidate.deck) continue;
    if (candidate.headline.fontSize >= 70 || h === 520) {
      plan = candidate;
      break;
    }
  }
  if (!plan) plan = planText(props.titulo, props.deck, textBottom - (520 - overlap), textW, 96, props.growth);
  if (props.deckRequired && (!plan.deck || plan.deck.overflow || plan.headline.overflow)) throw new Error("No entra la bajada obligatoria");
  // El texto queda anclado abajo y la foto crece hasta alcanzarlo: sin
  // huecos con titulares cortos.
  const textTop = textBottom - plan.height;
  const photoH = Math.min(maxPhoto, textTop + overlap);
  const fadeFrom = photoH - overlap - 170;
  return (
    <AbsoluteFill style={{ backgroundColor: bg }}>
      <Halftone color={ink ? rgba(C.white, 0.09) : rgba(C.paperInk, 0.1)} top={photoH} height={Math.max(0, IG.h - photoH - FOOT_H)} />
      <div style={{ position: "absolute", left: 0, top: 0, width: IG.w, height: photoH, overflow: "hidden", backgroundColor: C.ink2 }}>
        <Img src={staticFile(props.assetFile)} style={{ width: "100%", height: "100%", objectFit: "cover", ...(props.growth ? { objectPosition: `50% ${props.assetFocusY}%` } : {}) }} />
      </div>
      {/* Fundido de la foto hacia el fondo, para que el titular la monte */}
      <div style={{ position: "absolute", left: 0, top: fadeFrom, width: IG.w, height: photoH - fadeFrom + 2, background: `linear-gradient(180deg, ${rgba(bg, 0)} 0%, ${rgba(bg, 0.72)} 52%, ${rgba(bg, 0.97)} 86%, ${bg} 100%)` }} />
      <BrandTab accent={style.accent} />
      <SectionTab style={style} locality={props.locality} update={props.update} growth={props.growth} />
      <LeftStripe color={style.accent} top={photoH - overlap - 10} />
      <div style={{ position: "absolute", left: M, top: textTop, width: textW }}>
        <StaticHeadline fitted={plan.headline} tokens={tokens} color={textColor} accent={style.accent} />
        {plan.deck ? (
          <div style={{ marginTop: DECK_GAP }}>
            <DeckBlock fitted={plan.deck} color={ink ? rgba(C.white, 0.8) : C.paperMute} accent={style.accent} />
          </div>
        ) : null}
      </div>
      <FooterBand color={ink ? style.field : C.ink} dateLabel={props.dateLabel} growth={props.growth} />
      <Grain opacity={ink ? 0.04 : 0.05} />
    </AbsoluteFill>
  );
};

// ── Foto vertical a pantalla completa ───────────────────────────────────
const FullPhoto: React.FC<{ props: AutomaticInstagramCardV2Props; style: SectionStyle; tokens: Token[] }> = ({ props, style, tokens }) => {
  const textBottom = IG.h - FOOT_H - 44;
  const plan = planText(props.titulo, props.deck, 560, INNER_W, 88, props.growth);
  const textTop = textBottom - plan.height;
  const veilTop = textTop - 300;
  return (
    <AbsoluteFill style={{ backgroundColor: C.ink }}>
      <Img src={staticFile(props.assetFile)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", ...(props.growth ? { objectPosition: `50% ${props.assetFocusY}%` } : {}) }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: IG.w, height: 260, background: `linear-gradient(180deg, ${rgba(C.ink, 0.55)} 0%, ${rgba(C.ink, 0)} 100%)` }} />
      <div style={{ position: "absolute", left: 0, top: veilTop, width: IG.w, bottom: 0, background: `linear-gradient(180deg, ${rgba(C.ink, 0)} 0%, ${rgba(C.ink, 0.78)} 32%, ${rgba(C.ink, 0.94)} 62%, ${C.ink} 100%)` }} />
      <BrandTab accent={style.accent} />
      <SectionTab style={style} locality={props.locality} update={props.update} growth={props.growth} />
      <LeftStripe color={style.accent} top={textTop - 24} />
      <div style={{ position: "absolute", left: M, top: textTop, width: INNER_W }}>
        <StaticHeadline fitted={plan.headline} tokens={tokens} color={C.white} accent={style.accent} />
        {plan.deck ? (
          <div style={{ marginTop: DECK_GAP }}>
            <DeckBlock fitted={plan.deck} color={rgba(C.white, 0.84)} accent={style.accent} />
          </div>
        ) : null}
      </div>
      <FooterBand color={style.field} dateLabel={props.dateLabel} growth={props.growth} />
      <Grain opacity={0.04} />
    </AbsoluteFill>
  );
};

// ── Rotación T02: portada con localidad (T02-N-A2) ─────────────────────
// Foto arriba con el foco de la nota, la localidad en un bloque rojo grande
// sobre el borde de la foto y el titular protagonista debajo.
const LOC_PHOTO_H = 760;
const LocalityCover: React.FC<{ props: AutomaticInstagramCardV2Props; style: SectionStyle; tokens: Token[] }> = ({ props, style, tokens }) => {
  const ink = style.tone === "ink" || props.breaking;
  const bg = ink ? C.ink : C.paper;
  const textColor = ink ? C.white : C.paperInk;
  const textTop = LOC_PHOTO_H + 70;
  const textBottom = IG.h - 128;
  const plan = planText(props.titulo, "", textBottom - textTop, INNER_W, 96, props.growth);
  const place = (props.locality || "").toLocaleUpperCase("es-AR");
  const placeFit = fit({ text: place || style.label.toLocaleUpperCase("es-AR"), maxWidth: 560, maxHeight: 60, min: 36, max: 54, weight: 900, lh: 1, stretch: "condensed", tracking: 0, maxLines: 1 });
  return (
    <AbsoluteFill style={{ backgroundColor: bg }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: IG.w, height: LOC_PHOTO_H, overflow: "hidden", backgroundColor: C.ink2 }}>
        <Img src={staticFile(props.assetFile)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `50% ${props.assetFocusY}%` }} />
      </div>
      <div style={{ position: "absolute", left: 0, top: 0, width: IG.w, height: 220, background: `linear-gradient(180deg, ${rgba(C.ink, 0.55)} 0%, ${rgba(C.ink, 0)} 100%)` }} />
      <BrandTab accent={style.accent} />
      <div style={{ position: "absolute", left: M - 8, top: LOC_PHOTO_H - 62, display: "flex", alignItems: "stretch", height: 96 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, padding: "0 28px", backgroundColor: C.red, color: C.white, fontFamily: `"${V2_FONT_SANS}"`, fontWeight: 900, fontStretch: "condensed", fontSize: placeFit.fontSize, lineHeight: 1, whiteSpace: "nowrap" }}>
          <svg viewBox="0 0 24 24" style={{ width: placeFit.fontSize * 0.8, height: placeFit.fontSize * 0.8 }}><path fill={C.white} d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.6A2.6 2.6 0 1 1 12 6.4a2.6 2.6 0 0 1 0 5.2z" /></svg>
          <span>{place || style.label.toLocaleUpperCase("es-AR")}</span>
        </div>
        {place ? <div style={{ display: "flex", alignItems: "center", padding: "0 22px", backgroundColor: ink ? C.white : C.paperInk, color: ink ? C.ink : C.white, ...caps, fontSize: 26, letterSpacing: "0.1em" }}>{style.label}</div> : null}
      </div>
      {props.update ? (
        <div style={{ position: "absolute", right: 0, top: 54, height: 50, display: "flex", alignItems: "center", padding: `0 ${M - 8}px 0 22px`, backgroundColor: UPDATE_FILL, ...caps, fontSize: 22, fontWeight: 900, color: C.ink }}>Actualización</div>
      ) : null}
      <div style={{ position: "absolute", left: M, top: textTop, width: INNER_W }}>
        <StaticHeadline fitted={plan.headline} tokens={tokens} color={textColor} accent={style.accent} />
      </div>
      <div style={{ position: "absolute", left: M, right: M, bottom: 40, borderTop: `4px solid ${style.accent}`, paddingTop: 18, display: "flex", justifyContent: "space-between", ...caps, fontSize: 26, letterSpacing: "0.08em", color: ink ? rgba(C.white, 0.78) : C.paperMute }}>
        <span>Nota completa en lavozriojana.com</span>
        <span>@lavozriojana.ok</span>
      </div>
      <Grain opacity={ink ? 0.04 : 0.05} />
    </AbsoluteFill>
  );
};

// ── Rotación T02: bloque de color (T02-N-C2) ────────────────────────────
// Bloque del color de la sección con el titular arriba; el bloque toma la
// altura del texto y la foto ocupa todo lo que queda (mínimo 520 px).
const BLOCK_MIN_PHOTO = 520;
const ColorBlock: React.FC<{ props: AutomaticInstagramCardV2Props; style: SectionStyle; tokens: Token[] }> = ({ props, style, tokens }) => {
  const headTop = 150;
  const room = IG.h - BLOCK_MIN_PHOTO - headTop - 44;
  const plan = planText(props.titulo, "", room, INNER_W, 96, props.growth);
  const photoTop = headTop + plan.height + 44;
  const boxAccent = style.field === C.red ? C.ink : C.red;
  return (
    <AbsoluteFill style={{ backgroundColor: style.field }}>
      <Halftone color={rgba(C.white, 0.12)} top={0} height={photoTop} />
      <BrandTab accent={style.field === C.red ? C.white : C.red} />
      <div style={{ position: "absolute", right: M - 8, top: 66, ...caps, fontSize: 26, color: rgba(C.white, 0.9) }}>{style.label}</div>
      {props.update ? (
        <div style={{ position: "absolute", right: 0, top: 104, height: 44, display: "flex", alignItems: "center", padding: `0 ${M - 8}px 0 22px`, backgroundColor: UPDATE_FILL, ...caps, fontSize: 20, fontWeight: 900, color: C.ink }}>Actualización</div>
      ) : null}
      <div style={{ position: "absolute", left: M, top: headTop, width: INNER_W }}>
        <StaticHeadline fitted={plan.headline} tokens={tokens} color={C.white} accent={boxAccent} />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: photoTop, bottom: 0, overflow: "hidden", backgroundColor: C.ink2 }}>
        <Img src={staticFile(props.assetFile)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `50% ${props.assetFocusY}%` }} />
      </div>
      {props.locality ? (
        <div style={{ position: "absolute", left: M - 8, top: photoTop - 30, display: "flex", alignItems: "center", gap: 10, backgroundColor: C.white, color: C.ink, padding: "10px 22px 8px", fontFamily: `"${V2_FONT_SANS}"`, fontWeight: 900, fontStretch: "condensed", fontSize: 44, lineHeight: 1, whiteSpace: "nowrap" }}>
          <svg viewBox="0 0 24 24" style={{ width: 34, height: 34 }}><path fill={C.red} d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.6A2.6 2.6 0 1 1 12 6.4a2.6 2.6 0 0 1 0 5.2z" /></svg>
          <span>{props.locality}</span>
        </div>
      ) : null}
      <div style={{ position: "absolute", right: 0, bottom: 0, backgroundColor: C.ink, padding: "18px 30px", ...caps, fontSize: 26, letterSpacing: "0.08em", color: C.white }}>Nota completa en lavozriojana.com</div>
      <Grain opacity={0.04} />
    </AbsoluteFill>
  );
};

// ── Póster: sin fotografía ──────────────────────────────────────────────
const Poster: React.FC<{ props: AutomaticInstagramCardV2Props; style: SectionStyle; tokens: Token[] }> = ({ props, style, tokens }) => {
  const top = 200;
  const textBottom = IG.h - FOOT_H - 60;
  const plan = planText(props.titulo, props.deck, textBottom - top, INNER_W, 132, props.growth);
  const textTop = Math.max(top, textBottom - plan.height);
  const boxAccent = style.field === C.red ? C.ink : C.red;
  return (
    <AbsoluteFill style={{ backgroundColor: style.field }}>
      <AbsoluteFill style={{ background: `radial-gradient(120% 80% at 85% 10%, ${rgba(C.white, 0.12)} 0%, ${rgba(C.white, 0)} 60%)` }} />
      <Halftone color={rgba(C.white, 0.16)} top={150} height={520} />
      <Watermark label={style.label} bottom={IG.h - 150 - 200} color={rgba(C.white, 0.12)} />
      <BrandTab accent={style.field === C.red ? C.white : C.red} />
      <SectionTab style={style} locality={props.locality} fill={C.ink} update={props.update} growth={props.growth} />
      <div style={{ position: "absolute", left: M, top: textTop - 44, width: 120, height: 10, backgroundColor: C.white }} />
      <div style={{ position: "absolute", left: M, top: textTop, width: INNER_W }}>
        <StaticHeadline fitted={plan.headline} tokens={tokens} color={C.white} accent={boxAccent} />
        {plan.deck ? (
          <div style={{ marginTop: DECK_GAP }}>
            <DeckBlock fitted={plan.deck} color={rgba(C.white, 0.9)} accent={C.white} />
          </div>
        ) : null}
      </div>
      <FooterBand color={C.ink} dateLabel={props.dateLabel} growth={props.growth} />
      <Grain opacity={0.05} />
    </AbsoluteFill>
  );
};

export const AutomaticInstagramCardV2: React.FC<AutomaticInstagramCardV2Props> = (props) => {
  const ready = useV2FontsReady();
  const style = sectionStyle(props.seccion);
  if (!ready) return <AbsoluteFill style={{ backgroundColor: C.paper }} />;
  const tokens = tokenize(props.titulo, props.highlightTerms, 1);
  if (props.edition) return <Edition {...props.edition} file={props.assetFile} title={props.titulo} deck={props.deck} />;
  const layout = resolveCardLayout(props, style);
  if (layout === "poster") return <Poster props={props} style={style} tokens={tokens} />;
  if (layout === "cintas") return <FullPhoto props={props} style={style} tokens={tokens} />;
  if (layout === "localidad") return <LocalityCover props={props} style={style} tokens={tokens} />;
  if (layout === "bloque") return <ColorBlock props={props} style={style} tokens={tokens} />;
  return <PhotoTop props={props} style={style} ink={layout === "tinta"} tokens={tokens} />;
};
