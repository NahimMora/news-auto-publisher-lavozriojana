// Escenas Three.js: mapa de La Rioja en relieve (contorno oficial IGN) y
// objeto 3D para datos económicos. Cámara y animación son funciones del frame.
import * as THREE from "three";
import { LA_RIOJA_PATH, LA_RIOJA_VIEW } from "../../v2/newscast5/laRioja";
import { ease, easeInOut, hash, prog } from "../rand";
import type { ThreeBuild } from "./ThreeStage";

const VIEW_CX = LA_RIOJA_VIEW.w / 2;
const VIEW_CY = LA_RIOJA_VIEW.h / 2;

function riojaShape(): THREE.Shape {
  const pts = [...LA_RIOJA_PATH.matchAll(/[ML]\s*([\d.]+),([\d.]+)/g)].map((m) => new THREE.Vector2(+m[1] - VIEW_CX, -(+m[2] - VIEW_CY)));
  return new THREE.Shape(pts);
}

function labelTexture(text: string, color = "#ffffff", size = 64, bg = "rgba(0,0,0,0)"): THREE.CanvasTexture {
  const c = document.createElement("canvas");
  const g = c.getContext("2d")!;
  g.font = `900 ${size}px "LVR Archivo", Archivo, sans-serif`;
  const w = Math.ceil(g.measureText(text).width) + size;
  c.width = w;
  c.height = Math.ceil(size * 1.6);
  g.fillStyle = bg;
  g.fillRect(0, 0, c.width, c.height);
  g.font = `900 ${size}px "LVR Archivo", Archivo, sans-serif`;
  g.fillStyle = color;
  g.textBaseline = "middle";
  g.fillText(text, size / 2, c.height / 2);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export type MapData = {
  pin?: { x: number; y: number; label: string } | null;
  alert?: string | null; // color de alerta (amarilla/naranja/roja) si la nota lo dice
  weather?: string | null; // rain | heat | null
  title?: string;
};

// Cámara del mapa (compartida con la capa DOM para anclar rótulos).
export function mapCamera(t: number, aspect: number): THREE.PerspectiveCamera {
  const cam = new THREE.PerspectiveCamera(34, aspect, 10, 8000);
  const e = easeInOut(t);
  const ang = -0.3 + 0.45 * e; // órbita lenta
  // Distancia para que entre la provincia completa (≈1000×1170 unidades) en el ancho vertical.
  const r = 1750 - 250 * e;
  const h = 3900 - 700 * e;
  cam.position.set(Math.sin(ang) * r, h, Math.cos(ang) * r + 200);
  cam.lookAt(0, 0, 120);
  cam.updateMatrixWorld();
  cam.updateProjectionMatrix();
  return cam;
}

export function projectViewPoint(x: number, y: number, t: number, w: number, h: number): { x: number; y: number } {
  const cam = mapCamera(t, w / h);
  const v = new THREE.Vector3(x - VIEW_CX, 64, y - VIEW_CY).project(cam);
  return { x: ((v.x + 1) / 2) * w, y: ((1 - v.y) / 2) * h };
}

export function buildMap(data: MapData, dur: number, seed: number): ThreeBuild {
  return (renderer, { w, h }) => {
    const scene = new THREE.Scene();
    scene.fog = new THREE.Fog(0x070a10, 2600, 5200);
    const group = new THREE.Group();
    group.rotation.x = -Math.PI / 2; // el plano XY del contorno pasa a ser el piso
    scene.add(group);

    const alert = data.alert ? new THREE.Color(data.alert) : null;
    const shape = riojaShape();
    const geo = new THREE.ExtrudeGeometry(shape, { depth: 64, bevelEnabled: true, bevelThickness: 6, bevelSize: 5, bevelSegments: 3, curveSegments: 4 });
    const top = new THREE.MeshStandardMaterial({ color: alert ? 0x3a3a34 : 0x2a3546, roughness: 0.55, metalness: 0.15, emissive: alert ?? new THREE.Color(0x000000), emissiveIntensity: 0 });
    const side = new THREE.MeshStandardMaterial({ color: 0xb0142a, roughness: 0.4, metalness: 0.3 });
    const province = new THREE.Mesh(geo, [top, side]);
    group.add(province);

    // contorno luminoso
    const edgePts = shape.getPoints().map((p) => new THREE.Vector3(p.x, p.y, 72));
    const edge = new THREE.Line(new THREE.BufferGeometry().setFromPoints(edgePts), new THREE.LineBasicMaterial({ color: alert ?? 0xffffff, transparent: true }));
    group.add(edge);

    // piso con retícula
    const grid = new THREE.GridHelper(4200, 42, 0x2a3446, 0x161d29);
    grid.position.y = -2;
    scene.add(grid);

    scene.add(new THREE.AmbientLight(0xbcc8dc, 0.55));
    const key = new THREE.DirectionalLight(0xffffff, 2.1);
    key.position.set(700, 1400, 900);
    scene.add(key);
    const rim = new THREE.PointLight(0xd7192a, 2.5, 3000, 1.2);
    rim.position.set(-900, 300, -600);
    scene.add(rim);

    // rótulo de la provincia
    const lt = labelTexture("LA RIOJA", "#F3EFE6", 72);
    const label = new THREE.Sprite(new THREE.SpriteMaterial({ map: lt, transparent: true, depthTest: false }));
    label.scale.set(lt.image.width * 0.9, lt.image.height * 0.9, 1);
    label.position.set(40, 220, -40); // sobre la provincia, lejos de rótulos y subtítulos
    scene.add(label);

    // pin (sólo si la localidad está en el nomenclador)
    let pin: THREE.Group | null = null;
    let ring: THREE.Mesh | null = null;
    let beam: THREE.Mesh | null = null;
    if (data.pin) {
      pin = new THREE.Group();
      const px = data.pin.x - VIEW_CX;
      const pz = data.pin.y - VIEW_CY;
      pin.position.set(px, 64, pz);
      const head = new THREE.Mesh(new THREE.SphereGeometry(22, 24, 16), new THREE.MeshStandardMaterial({ color: 0xd7192a, emissive: 0x5a0710, roughness: 0.3 }));
      head.position.y = 90;
      const stem = new THREE.Mesh(new THREE.ConeGeometry(14, 80, 20), head.material);
      stem.rotation.x = Math.PI;
      stem.position.y = 42;
      pin.add(head, stem);
      ring = new THREE.Mesh(new THREE.RingGeometry(30, 38, 48), new THREE.MeshBasicMaterial({ color: 0xd7192a, transparent: true, side: THREE.DoubleSide }));
      ring.rotation.x = -Math.PI / 2;
      ring.position.y = 2;
      pin.add(ring);
      beam = new THREE.Mesh(
        new THREE.CylinderGeometry(6, 26, 900, 24, 1, true),
        new THREE.MeshBasicMaterial({ color: 0xff3347, transparent: true, opacity: 0.18, blending: THREE.AdditiveBlending, depthWrite: false }),
      );
      beam.position.y = 450;
      pin.add(beam);
      scene.add(pin);
    }

    // lluvia 3D sobre el mapa (puntos), sólo si la nota es de clima
    let rain: THREE.LineSegments | null = null;
    const N = data.weather === "rain" ? 1600 : 0;
    const base = new Float32Array(N * 3);
    if (N) {
      for (let i = 0; i < N; i++) {
        base[i * 3] = (hash(i, seed) - 0.5) * 1600;
        base[i * 3 + 1] = hash(i + 7, seed) * 1400;
        base[i * 3 + 2] = (hash(i + 13, seed) - 0.5) * 1600;
      }
      const pos = new Float32Array(N * 6);
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      rain = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xe6efff, transparent: true, opacity: 0.85 }));
      scene.add(rain);
    }

    const camera = mapCamera(0, w / h);
    const update = (f: number) => {
      const t = Math.min(1, f / Math.max(1, dur));
      const cam = mapCamera(t, w / h);
      camera.position.copy(cam.position);
      camera.quaternion.copy(cam.quaternion);
      camera.updateMatrixWorld();
      const rise = ease(prog(f, 0, 22));
      province.scale.set(1, 1, 0.05 + 0.95 * rise);
      edge.position.z = (rise - 1) * 64;
      if (alert) {
        top.emissiveIntensity = 0.18 + 0.1 * Math.sin(f / 7);
        (edge.material as THREE.LineBasicMaterial).opacity = 0.7 + 0.3 * Math.sin(f / 6);
      }
      label.material.opacity = ease(prog(f, 10, 14));
      if (pin && ring && beam) {
        const drop = ease(prog(f, 16, 14));
        pin.position.y = 64 + (1 - drop) * 600;
        const pulse = (f % 30) / 30;
        ring.scale.setScalar(1 + pulse * 3.2);
        (ring.material as THREE.MeshBasicMaterial).opacity = (1 - pulse) * drop;
        (beam.material as THREE.MeshBasicMaterial).opacity = 0.2 * drop;
      }
      if (rain) {
        const pos = rain.geometry.getAttribute("position") as THREE.BufferAttribute;
        for (let i = 0; i < N; i++) {
          const y = (((base[i * 3 + 1] - f * 38) % 1400) + 1400) % 1400;
          pos.setXYZ(i * 2, base[i * 3], y + 70, base[i * 3 + 2]);
          pos.setXYZ(i * 2 + 1, base[i * 3] + 10, y + 10, base[i * 3 + 2]);
        }
        pos.needsUpdate = true;
      }
    };
    renderer.setClearColor(0x000000, 0);
    return { scene, camera, update };
  };
}

// Pila de monedas: acompaña un monto (ilustrativo, nunca una escala del dato).
export function buildCoins(dur: number, seed: number): ThreeBuild {
  return (renderer, { w, h }) => {
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(30, w / h, 10, 6000);
    scene.add(new THREE.AmbientLight(0xffffff, 0.6));
    const key = new THREE.DirectionalLight(0xfff1d6, 2.6);
    key.position.set(400, 900, 600);
    scene.add(key);
    const rim = new THREE.PointLight(0xd7192a, 3.5, 2500, 1.1);
    rim.position.set(-500, 200, -300);
    scene.add(rim);
    const fill = new THREE.PointLight(0x88aaff, 1.2, 2500, 1.2);
    fill.position.set(500, 100, 400);
    scene.add(fill);
    const gold = new THREE.MeshStandardMaterial({ color: 0xf2c14e, metalness: 0.45, roughness: 0.3, emissive: 0x3a2400 });
    const edgeMat = new THREE.MeshStandardMaterial({ color: 0xd49a2a, metalness: 0.5, roughness: 0.35 });
    scene.add(new THREE.HemisphereLight(0xfff4dc, 0x332211, 1.4));
    const geo = new THREE.CylinderGeometry(70, 70, 14, 64);
    const cols = [
      { x: -170, z: 40, n: 9 },
      { x: 0, z: -60, n: 14 },
      { x: 170, z: 50, n: 11 },
    ];
    const coins: { m: THREE.Mesh; at: number; y: number; spin: number }[] = [];
    cols.forEach((c, ci) => {
      for (let k = 0; k < c.n; k++) {
        const m = new THREE.Mesh(geo, [edgeMat, gold, gold]);
        m.position.set(c.x + (hash(ci * 50 + k, seed) - 0.5) * 6, 0, c.z);
        scene.add(m);
        coins.push({ m, at: 6 + k * 2.2 + ci * 4, y: 8 + k * 15, spin: hash(ci * 70 + k, seed) * Math.PI });
      }
    });
    const update = (f: number) => {
      const t = Math.min(1, f / Math.max(1, dur));
      const ang = 0.6 - 0.9 * easeInOut(t);
      camera.position.set(Math.sin(ang) * 1250, 520 + 120 * t, Math.cos(ang) * 1250);
      camera.lookAt(0, 110, 0);
      coins.forEach((c) => {
        const k = ease(prog(f, c.at, 10));
        c.m.position.y = c.y + (1 - k) * 700;
        c.m.rotation.y = c.spin + (1 - k) * 6;
        c.m.rotation.z = (1 - k) * 0.6;
        c.m.visible = f >= c.at - 1;
      });
    };
    renderer.setClearColor(0x000000, 0);
    return { scene, camera, update };
  };
}
