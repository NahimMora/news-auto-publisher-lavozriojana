// Precarga una imagen antes de la captura (para usos CSS que Remotion no espera,
// como el texto con foto adentro o el grano en mosaico).
import { useEffect, useState } from "react";
import { continueRender, delayRender } from "remotion";

export function usePreloaded(src: string | undefined): boolean {
  const [ok, setOk] = useState(!src);
  const [handle] = useState(() => (src ? delayRender(`precarga ${src}`) : null));
  useEffect(() => {
    if (!src || handle === null) return;
    const img = new Image();
    img.src = src;
    img
      .decode()
      .catch(() => undefined)
      .then(() => {
        setOk(true);
        continueRender(handle);
      });
  }, [src, handle]);
  return ok;
}
