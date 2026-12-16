// Capa Three.js guiada por el frame de Remotion (sin requestAnimationFrame).
// Misma política que PixiStage: montaje con delayRender, dibujo síncrono por
// frame, `preserveDrawingBuffer`, y liberación de geometrías/materiales/contexto.
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import * as THREE from "three";
import { continueRender, delayRender, useCurrentFrame, useVideoConfig } from "remotion";

export type ThreeScene = { scene: THREE.Scene; camera: THREE.Camera; update: (frame: number) => void };
export type ThreeBuild = (renderer: THREE.WebGLRenderer, size: { w: number; h: number }) => ThreeScene | Promise<ThreeScene>;

function disposeAll(scene: THREE.Scene) {
  scene.traverse((obj) => {
    const mesh = obj as THREE.Mesh;
    mesh.geometry?.dispose();
    const mat = mesh.material as THREE.Material | THREE.Material[] | undefined;
    (Array.isArray(mat) ? mat : mat ? [mat] : []).forEach((m) => {
      Object.values(m).forEach((v) => (v instanceof THREE.Texture ? v.dispose() : null));
      m.dispose();
    });
  });
}

export const ThreeStage: React.FC<{ build: ThreeBuild; style?: React.CSSProperties; label?: string }> = ({ build, style, label = "three" }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const ref = useRef<{ renderer: THREE.WebGLRenderer; s: ThreeScene } | null>(null);
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender(`${label}: montaje WebGL`, { timeoutInMilliseconds: 60000 }));

  useEffect(() => {
    let cancelled = false;
    const renderer = new THREE.WebGLRenderer({
      canvas: canvasRef.current!,
      alpha: true,
      antialias: true,
      preserveDrawingBuffer: true,
      powerPreference: "high-performance",
    });
    renderer.setPixelRatio(1);
    renderer.setSize(width, height, false);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    (async () => {
      const s = await build(renderer, { w: width, h: height });
      if (cancelled) return;
      ref.current = { renderer, s };
      setReady(true);
      continueRender(handle);
    })().catch((err) => {
      console.error(`[${label}]`, err);
      throw err;
    });
    return () => {
      cancelled = true;
      if (ref.current) disposeAll(ref.current.s.scene);
      ref.current = null;
      renderer.dispose();
      renderer.forceContextLoss();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useLayoutEffect(() => {
    if (!ready || !ref.current) return;
    const { renderer, s } = ref.current;
    s.update(frame);
    renderer.render(s.scene, s.camera);
  }, [frame, ready]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ position: "absolute", inset: 0, width, height, ...style }} />;
};
