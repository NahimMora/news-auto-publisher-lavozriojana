// Capa PixiJS (v8) guiada por el frame de Remotion.
//
// - Sin ticker propio: `autoStart: false` y `sharedTicker: false`; el estado
//   gráfico se recalcula de forma pura a partir del frame y se dibuja con
//   `app.render()` dentro de un layout effect (antes de la captura).
// - Texturas y montaje asíncronos bloquean la captura con delayRender.
// - `preserveDrawingBuffer` para que la captura de Chrome lea el último cuadro.
// - Se libera el contexto WebGL al desmontar (las Sequence desmontan fuera
//   de su rango, así que nunca hay más de un par de contextos vivos).
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Application, Assets, Texture } from "pixi.js";
import { continueRender, delayRender, useCurrentFrame, useVideoConfig } from "remotion";

export type PixiUpdate = (frame: number) => void;
export type PixiBuild = (app: Application, textures: Record<string, Texture>) => PixiUpdate | Promise<PixiUpdate>;

export const PixiStage: React.FC<{
  build: PixiBuild;
  textures?: Record<string, string>;
  style?: React.CSSProperties;
  label?: string;
}> = ({ build, textures, style, label = "pixi" }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const appRef = useRef<Application | null>(null);
  const updateRef = useRef<PixiUpdate | null>(null);
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender(`${label}: montaje WebGL`, { timeoutInMilliseconds: 60000 }));

  useEffect(() => {
    let cancelled = false;
    const app = new Application();
    (async () => {
      await app.init({
        canvas: canvasRef.current ?? undefined,
        width,
        height,
        backgroundAlpha: 0,
        antialias: true,
        autoStart: false,
        sharedTicker: false,
        preference: "webgl",
        preserveDrawingBuffer: true,
        resolution: 1,
        autoDensity: false,
      });
      const loaded: Record<string, Texture> = {};
      for (const [key, src] of Object.entries(textures ?? {})) {
        loaded[key] = await Assets.load<Texture>(src);
      }
      if (cancelled) return;
      appRef.current = app;
      updateRef.current = await build(app, loaded);
      setReady(true);
      continueRender(handle);
    })().catch((err) => {
      // Sin WebGL no hay cuadro válido: que el render falle visible, no en blanco.
      console.error(`[${label}]`, err);
      throw err;
    });
    return () => {
      cancelled = true;
      appRef.current = null;
      updateRef.current = null;
      try {
        app.destroy({ removeView: false }, { children: true, texture: false, textureSource: false });
      } catch {
        /* ya destruida */
      }
    };
    // Montaje único por instancia: `build` y `textures` no cambian durante la Sequence.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useLayoutEffect(() => {
    if (!ready || !appRef.current || !updateRef.current) return;
    updateRef.current(frame);
    appRef.current.render();
  }, [frame, ready]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ position: "absolute", inset: 0, width, height, ...style }} />;
};
