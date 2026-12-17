// Composiciones del laboratorio audiovisual (no las usa producción).
import React from "react";
import { CalculateMetadataFunction, Composition, Still } from "remotion";
import { IgCardLab, IgCardLabSchema } from "./IgCardLab";
import { MotionLabProps, MotionLabReel, MotionLabSchema } from "./MotionLabReel";

const calc: CalculateMetadataFunction<MotionLabProps> = ({ props }) => ({
  durationInFrames: Math.max(30, props.totalFrames),
  fps: props.fps || 30,
});

const EMPTY: MotionLabProps = {
  version: "motion-lab/1",
  fps: 30,
  totalFrames: 60,
  seed: 7,
  kind: "um",
  badge: "ÚLTIMO MOMENTO",
  accent: "#D7192A",
  title: "",
  credit: "",
  place: null,
  voice: "",
  music: null,
  sfx: [],
  media: [],
  words: [],
  scenes: [],
  kinetic: [],
  theme: { accent: "#D7192A", second: "#FFFFFF", base: "#0B0D12", pattern: "plain", energy: 0.8, glitch: true, section: "sociedad", register: "urgente" },
};

export const LabCompositions: React.FC = () => (
  <>
  <Composition
    id="MotionLabReel"
    component={MotionLabReel}
    schema={MotionLabSchema}
    defaultProps={EMPTY}
    calculateMetadata={calc}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={60}
  />
  <Still
    id="IgCardLab"
    component={IgCardLab}
    schema={IgCardLabSchema}
    width={1080}
    height={1350}
    defaultProps={{
      version: "ig-lab/1", kind: "portada" as const, titulo: "Titular de prueba", seccion: "Sociedad", assetFile: "", assetFocusY: 50,
      highlightTerms: [], deck: "", locality: "", figure: null, emoji: null, place: null, sensitive: false,
      theme: { accent: "#00A6A6", second: "#FFC83D", base: "#062A2E", pattern: "blueprint" }, tag: "", variant: 0, split: null, showLocality: true,
    }}
  />
  </>
);
