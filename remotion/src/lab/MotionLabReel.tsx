// MotionLabReel — Reel de noticia individual del laboratorio audiovisual.
//
// Compositor: Remotion. Motores gráficos: PixiJS (material documental con
// cámara 2.5D, clima, partículas, reverberación, luz) y Three.js (mapa de La
// Rioja en relieve, objetos 3D de datos). Tipografía y gráficos semánticos en
// DOM/SVG. Todo lo dicta el plan de lab/motion/planner.py: este archivo no
// conoce ninguna noticia en particular.
import React from "react";
import { Audio, Video } from "@remotion/media";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame } from "remotion";
import { useV2FontsReady } from "../v2/fonts";
import { PixiStage } from "./engine/PixiStage";
import { ThreeStage } from "./engine/ThreeStage";
import { buildFrontFx, buildPixiScene } from "./engine/pixiScene";
import { buildKinetic, cameraKick } from "./engine/motionKit";
import { OVERLAY_TYPES, buildOverlay, overlayFiles } from "./engine/overlay";
import { buildCoins, buildMap, projectViewPoint } from "./engine/threeScenes";
import { BrandOpen, Graphic } from "./graphics";
import { Captions, EcoCaptions, ImpactHeadline } from "./typography";
import { K, SAFE, alpha, mono } from "./theme";
import { ease, easeInOut, prog } from "./rand";
import { usePreloaded } from "./preload";
import type { MotionLabProps, SceneT } from "./schema";

export { MotionLabSchema } from "./schema";
export type { MotionLabProps } from "./schema";

export const TR = 10; // cuadros de transición (la escena entrante cubre a la saliente)

function transitionStyle(kind: string, f: number, focusX: number): React.CSSProperties {
  if (kind === "cut" || f >= TR) return {};
  const k = easeInOut(f / TR);
  switch (kind) {
    case "diag": {
      const x = 135 * k; // borde inclinado que barre de izquierda a derecha
      return { clipPath: `polygon(0 0, ${x}% 0, ${x - 35}% 100%, 0 100%)` };
    }
    case "iris":
      return { clipPath: `circle(${k * 125}% at ${focusX * 100}% 45%)` };
    case "push":
      return { transform: `translateY(${(1 - k) * 100}%)` };
    case "zoom":
      return { transform: `scale(${1.3 - 0.3 * k})`, opacity: k, filter: `blur(${(1 - k) * 18}px)` };
    case "shutter":
      return { clipPath: `inset(${(1 - k) * 50}% 0 ${(1 - k) * 50}% 0)` };
    default:
      return {};
  }
}

const Scrim: React.FC<{ y: number; layout: string }> = ({ y, layout }) => {
  const bottom = y > 960;
  if (["map", "datahero", "glass", "cta", "steps"].includes(layout)) return null;
  return (
    <AbsoluteFill
      style={{
        background: bottom
          ? `linear-gradient(180deg, ${alpha(K.ink, 0.55)} 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 45%, ${alpha(K.ink, 0.88)} 78%, ${alpha(K.ink, 0.95)} 100%)`
          : `linear-gradient(180deg, ${alpha(K.ink, 0.9)} 0%, ${alpha(K.ink, 0.6)} 40%, rgba(0,0,0,0) 62%, ${alpha(K.ink, 0.5)} 100%)`,
      }}
    />
  );
};

const SceneView: React.FC<{ s: SceneT; props: MotionLabProps; last: boolean }> = ({ s, props, last }) => {
  const f = useCurrentFrame();
  const abs = s.from + f;
  const byId = Object.fromEntries(props.media.map((m) => [m.id, m]));
  const first = s.media[0] ? byId[s.media[0].id] : undefined;
  const textures: Record<string, string> = {};
  s.media.forEach((m) => {
    const md = byId[m.id];
    if (md?.kind === "photo") textures[m.id] = staticFile(md.file);
  });
  const video = first?.kind === "video" ? first : undefined;
  const capEnd = s.from + (s.captions.until ?? s.dur);
  const words = props.words.filter((w) => w.f >= s.from && w.f < s.from + s.dur);
  const capWords = words.filter((w) => w.f < capEnd);
  const map = s.graphics.find((g) => g.type === "map3d");
  const coins = s.graphics.find((g) => g.type === "coins3d");
  const pin = (map?.data.pin as { x: number; y: number; label: string } | null) ?? null;
  const anchor = pin ? projectViewPoint(pin.x, pin.y, Math.min(1, f / s.dur), 1080, 1920) : null;
  const hasFront = s.fx.some((x) => x.type === "rain" || x.type === "embers");
  const photos = props.media.filter((m) => m.kind === "photo").map((m) => m.file);
  const head = s.graphics.find((g) => g.type === "headline");
  const exit = last ? 1 - prog(f, s.dur - 12, 12) : 1;
  const overlay = s.graphics.filter((g) => OVERLAY_TYPES.includes(g.type));
  const overlayTex = Object.fromEntries(overlayFiles(s, photos).map((x) => [x, staticFile(x)]));
  const anchorAt = pin ? (lf: number) => projectViewPoint(pin.x, pin.y, Math.min(1, lf / s.dur), 1080, 1920) : null;
  return (
    <AbsoluteFill style={{ ...transitionStyle(s.transition, f, first?.focusX ?? 0.5), opacity: exit, backgroundColor: props.theme.base }}>
      {video ? (
        <AbsoluteFill style={{ transform: `scale(${1.08 + 0.06 * (f / s.dur)})` }}>
          <Video src={staticFile(video.file)} muted objectFit="cover" style={{ width: "100%", height: "100%", maxWidth: "none" }} />
        </AbsoluteFill>
      ) : null}
      <PixiStage label={`escena ${s.id}`} textures={textures} build={buildPixiScene({ scene: s, media: props.media, seed: props.seed, accent: props.accent, theme: props.theme })} />
      <Scrim y={s.captions.y} layout={s.layout} />
      {map ? (
        <ThreeStage
          label="mapa 3D"
          build={buildMap({ pin, alert: (map.data.alert as string) ?? null, weather: (map.data.weather as string) ?? null }, s.dur, props.seed)}
        />
      ) : null}
      {coins ? <ThreeStage label="monedas 3D" build={buildCoins(s.dur, props.seed)} style={{ transform: "translateY(150px)" }} /> : null}
      <AbsoluteFill style={{ transform: ["datahero", "glass", "steps"].includes(s.layout) ? `scale(${1 + 0.035 * (f / s.dur)}) translateY(${-14 * (f / s.dur)}px)` : undefined }}>
        {s.graphics
          .filter((g) => !["map3d", "coins3d", "headline", ...OVERLAY_TYPES].includes(g.type))
          .map((g, i) => (
            <Graphic key={i} g={g} f={f} accent={props.accent} anchor={g.type === "chips" && g.data.anchor === "pin" ? anchor : null} photos={photos} />
          ))}
      </AbsoluteFill>
      {overlay.length ? (
        <PixiStage
          label={`componentes ${s.id}`}
          textures={overlayTex}
          build={buildOverlay({ scene: s, seed: props.seed, accent: props.accent, second: props.theme.second, photos, anchorAt })}
        />
      ) : null}
      {head ? (
        <ImpactHeadline
          text={String(head.data.text)}
          keys={(head.data.keys as string[]) ?? []}
          frame={f}
          y={Number(head.data.y)}
          accent={(head.data.color as string) ?? props.accent}
        />
      ) : null}
      {s.captions.eco !== undefined && s.captions.until !== undefined ? (
        <EcoCaptions words={words.filter((w) => w.f >= capEnd)} frame={abs} y={s.captions.eco} accent={props.accent} from={capEnd} />
      ) : null}
      {abs < capEnd + (s.captions.eco !== undefined ? 0 : 6) ? <Captions words={capWords} frame={abs} style={s.captions.style} y={s.captions.y} align={s.captions.align} accent={props.accent} photo={first?.kind === "photo" ? first.file : undefined} /> : null}
      {hasFront ? <PixiStage label={`frente ${s.id}`} build={buildFrontFx({ scene: s, seed: props.seed })} /> : null}
    </AbsoluteFill>
  );
};

const Hud: React.FC<{ props: MotionLabProps }> = ({ props }) => {
  const f = useCurrentFrame();
  const total = props.totalFrames;
  const show = ease(prog(f, 24, 10)) * (1 - prog(f, total - 40, 12));
  return (
    <>
      <div style={{ position: "absolute", left: SAFE.left, right: 1080 - SAFE.right, top: 214, height: 6, background: alpha(K.white, 0.2), opacity: show }}>
        <div style={{ width: `${(f / total) * 100}%`, height: "100%", background: props.accent }} />
      </div>
      {props.credit ? (
        <div style={{ position: "absolute", right: 1080 - SAFE.right, top: 236, ...mono(20, alpha(K.white, 0.75)), opacity: show }}>{props.credit}</div>
      ) : null}
    </>
  );
};

const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const ready = usePreloaded(staticFile("newscast/grain.png"));
  if (!ready) return null;
  return (
    <AbsoluteFill
      style={{
        // eslint-disable-next-line @remotion/no-background-image -- precargada con usePreloaded
        backgroundImage: `url(${staticFile("newscast/grain.png")})`,
        backgroundPosition: `${(f * 37) % 300}px ${(f * 53) % 300}px`,
        opacity: 0.07,
        mixBlendMode: "overlay",
        pointerEvents: "none",
      }}
    />
  );
};

export const MotionLabReel: React.FC<MotionLabProps> = (props) => {
  const ready = useV2FontsReady();
  const f = useCurrentFrame();
  if (!ready) return null;
  const music = props.music;
  const kick = cameraKick(props.kinetic, f);
  const dbToGain = (db: number) => Math.pow(10, db / 20);
  return (
    <AbsoluteFill style={{ backgroundColor: K.ink }}>
      <AbsoluteFill style={{ transform: `translate(${kick.x}px, ${kick.y}px) scale(${kick.scale}) rotate(${kick.rot}rad)` }}>
        {props.scenes.map((s, i) => (
          <Sequence key={s.id} from={s.from} durationInFrames={s.dur + (i < props.scenes.length - 1 ? TR : 0)} layout="none">
            <SceneView s={s} props={props} last={i === props.scenes.length - 1} />
          </Sequence>
        ))}
      </AbsoluteFill>
      <PixiStage label="kit de movimiento" build={buildKinetic({ events: props.kinetic, seed: props.seed, accent: props.accent })} />
      <Grain />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)" }} />
      <Hud props={props} />
      <BrandOpen frame={f} badge={props.badge} accent={props.accent} live={props.kind === "um"} />
      {props.voice ? <Audio src={staticFile(props.voice)} /> : null}
      {music ? (
        <Audio
          src={staticFile(music.file)}
          loop
          volume={(fr) => dbToGain(music.gainDb) * Math.min(1, fr / 8) * (1 - prog(fr, props.totalFrames - 30, 30)) * (fr > props.totalFrames - 75 ? 1.6 : 1)}
        />
      ) : null}
      {props.sfx.map((x, i) => (
        <Sequence key={i} from={x.at} layout="none">
          <Audio src={staticFile(x.file)} volume={() => dbToGain(x.gainDb)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
