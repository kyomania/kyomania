// cardmarket.pro "Die Karte" v7 — the real 3D layer (Three.js r160).
// Everything drawn here is a pure function of the timeline time t (HyperFrames hf-seek protocol).
// Text stays in HTML; this canvas holds the cards: the holo hero card, the card that flies
// through the words, the catalogue wall and the three Trade · Track · Collect cards.
import * as THREE from "three";
import { RoomEnvironment } from "./lib/three/addons/environments/RoomEnvironment.js";

const W = 1080, H = 1350, FOV = 35, D = 16;
const U = (2 * D * Math.tan((FOV / 2) * Math.PI / 180)) / H; // world units per CSS px on the z=0 plane
const BT = window.__BT, bt = (k) => BT.ph + k * BT.P;
const DEG = Math.PI / 180;

// ---------- easing + keyframe helpers ----------
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const E = {
  lin: (x) => x,
  expoOut: (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x)),
  expoIn: (x) => (x <= 0 ? 0 : Math.pow(2, 10 * x - 10)),
  expoInOut: (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2),
  p3InOut: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  p2Out: (x) => 1 - (1 - x) * (1 - x),
  p2In: (x) => x * x,
  p1InOut: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
  sine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
};
const seg = (t, a, b, ease = E.lin) => ease(clamp((t - a) / (b - a)));
const mix = (a, b, k) => a + (b - a) * k;
// value from a list of [time, value, ease] keys (ease applies to the segment ending at that key)
const key = (t, keys) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, v1, e] = keys[i];
    if (t <= t1) { const [t0, v0] = keys[i - 1]; return mix(v0, v1, (e || E.lin)(clamp((t - t0) / (t1 - t0)))); }
  }
  return keys[keys.length - 1][1];
};
const px = (x) => (x - W / 2) * U, py = (y) => -(y - H / 2) * U;

// ---------- renderer, light, environment ----------
const canvas = document.getElementById("gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x000000, 0);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0x07090b, 18, 70);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(FOV, W / H, 0.1, 300);

scene.add(new THREE.AmbientLight(0xffffff, 0.18));
const keyL = new THREE.DirectionalLight(0xfff0dc, 2.6); scene.add(keyL);
const rimL = new THREE.DirectionalLight(0x5ee0d2, 3.2); rimL.position.set(-7, 3, -6); scene.add(rimL);
const fillL = new THREE.DirectionalLight(0x9fd8ff, 0.7); fillL.position.set(-5, -4, 7); scene.add(fillL);

// ---------- card textures (drawn once with canvas 2D) ----------
const CW = 2.5, CH = 3.5, TH = 0.045, R = 0.16; // card size in world units
const TW = 640, TH2 = 896; // texture size, same 5:7 ratio
const rr = (c, x, y, w, h, r) => { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); };
const tex = (draw) => { const cv = document.createElement("canvas"); cv.width = TW; cv.height = TH2; draw(cv.getContext("2d")); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };

function drawFront(c, icon, o) {
  const s = TW / 360; // design space of the v6 HTML card (360 x 504)
  c.save(); rr(c, 0, 0, TW, TH2, 30 * s); c.clip();
  let g = c.createLinearGradient(0, 0, TW * 0.6, TH2); g.addColorStop(0, "#10302c"); g.addColorStop(0.75, "#07090b"); c.fillStyle = g; c.fillRect(0, 0, TW, TH2);
  // art window
  const ax = 18 * s, ay = 18 * s, aw = TW - 36 * s, ah = (o.artH || 300) * s;
  c.save(); rr(c, ax, ay, aw, ah, 18 * s); c.clip();
  g = c.createRadialGradient(ax + aw * 0.3, ay + ah * 0.2, 0, ax + aw * 0.3, ay + ah * 0.2, aw * 1.1);
  g.addColorStop(0, o.artA || "#1f7a70"); g.addColorStop(0.55, o.artB || "#0d2d2a"); g.addColorStop(1, "#07090b"); c.fillStyle = g; c.fillRect(ax, ay, aw, ah);
  c.strokeStyle = "rgba(94,224,210,.14)"; c.lineWidth = 1.5;
  for (let x = ax; x < ax + aw; x += 26 * s) { c.beginPath(); c.moveTo(x, ay); c.lineTo(x, ay + ah); c.stroke(); }
  for (let y = ay; y < ay + ah; y += 26 * s) { c.beginPath(); c.moveTo(ax, y); c.lineTo(ax + aw, y); c.stroke(); }
  const iw = (o.iconW || 150) * s, ih = iw * (icon.height / icon.width);
  c.shadowColor = "rgba(0,0,0,.55)"; c.shadowBlur = 30 * s; c.shadowOffsetY = 16 * s;
  c.drawImage(icon, ax + (aw - iw) / 2, ay + (ah - ih) / 2, iw, ih);
  c.restore();
  c.strokeStyle = "rgba(94,224,210,.45)"; c.lineWidth = 1.5 * s; rr(c, ax, ay, aw, ah, 18 * s); c.stroke();
  // labels
  c.textBaseline = "top";
  if (o.name) { c.fillStyle = "#f1f4f3"; c.font = `800 ${32 * s}px Inter`; c.fillText(o.name, 24 * s, (o.artH || 300) * s + 40 * s); c.fillStyle = "#5ee0d2"; c.font = `${30 * s}px Inter`; c.fillText("★", TW - 54 * s, (o.artH || 300) * s + 38 * s); }
  c.fillStyle = "#5ee0d2"; c.font = `${14 * s}px "JetBrains Mono"`;
  c.fillText(o.meta, 24 * s, (o.artH || 300) * s + (o.name ? 86 : 40) * s);
  c.fillStyle = "rgba(241,244,243,.5)"; c.font = `${13 * s}px "JetBrains Mono"`;
  c.fillText("TCG · SPORTS", 24 * s, TH2 - 38 * s); const yr = "2026"; c.fillText(yr, TW - 24 * s - c.measureText(yr).width, TH2 - 38 * s);
  c.restore();
  c.strokeStyle = "#5ee0d2"; c.lineWidth = 8 * s; rr(c, 4 * s, 4 * s, TW - 8 * s, TH2 - 8 * s, 28 * s); c.stroke();
}
function drawBack(c, word) {
  c.fillStyle = "#5ee0d2"; rr(c, 0, 0, TW, TH2, 30 * (TW / 360)); c.fill();
  if (word) { c.fillStyle = "#07090b"; c.font = `900 ${118}px Inter`; c.textBaseline = "alphabetic"; c.fillText(word, 52, TH2 - 60); }
}
function drawTile(c) {
  const s = TW / 360; rr(c, 0, 0, TW, TH2, 30 * s); c.save(); c.clip();
  const g = c.createLinearGradient(0, 0, TW * 0.6, TH2); g.addColorStop(0, "#12302d"); g.addColorStop(0.8, "#07090b"); c.fillStyle = g; c.fillRect(0, 0, TW, TH2);
  c.fillStyle = "rgba(94,224,210,.10)"; rr(c, 18 * s, 18 * s, TW - 36 * s, 300 * s, 18 * s); c.fill(); c.restore();
  c.strokeStyle = "rgba(94,224,210,.55)"; c.lineWidth = 6 * s; rr(c, 3 * s, 3 * s, TW - 6 * s, TH2 - 6 * s, 28 * s); c.stroke();
}

// ---------- geometry: rounded card faces with 0..1 UVs, plus an extruded edge ----------
function cardShape() {
  const s = new THREE.Shape(), x = -CW / 2, y = -CH / 2;
  s.moveTo(x + R, y); s.lineTo(x + CW - R, y); s.quadraticCurveTo(x + CW, y, x + CW, y + R);
  s.lineTo(x + CW, y + CH - R); s.quadraticCurveTo(x + CW, y + CH, x + CW - R, y + CH);
  s.lineTo(x + R, y + CH); s.quadraticCurveTo(x, y + CH, x, y + CH - R); s.lineTo(x, y + R); s.quadraticCurveTo(x, y, x + R, y);
  return s;
}
const SHAPE = cardShape();
const faceGeo = (() => { const g = new THREE.ShapeGeometry(SHAPE, 6); const p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + CW / 2) / CW, (p.getY(i) + CH / 2) / CH); return g; })();
const edgeGeo = new THREE.ExtrudeGeometry(SHAPE, { depth: TH, bevelEnabled: false, curveSegments: 6 }); edgeGeo.translate(0, 0, -TH / 2);

// holo foil: hue and a bright band follow the card's angle to the camera
const holoMat = () => new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
  uniforms: { uStrength: { value: 1 }, uShift: { value: 0 }, uOpacity: { value: 1 } },
  vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
    void main(){ vUv=uv; vN=normalize(normalMatrix*normal); vec4 mv=modelViewMatrix*vec4(position,1.); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV; uniform float uStrength; uniform float uShift; uniform float uOpacity;
    vec3 hsv(vec3 c){ vec3 p=abs(fract(c.xxx+vec3(0.,2./3.,1./3.))*6.-3.); return c.z*mix(vec3(1.),clamp(p-1.,0.,1.),c.y); }
    void main(){
      float ang = vN.x*1.6 + vN.y*0.9 - vV.x*0.6;
      float h = fract(vUv.x*0.55 + vUv.y*0.85 + ang*0.75 + uShift);
      vec3 col = hsv(vec3(h, 0.62, 1.0));
      float lines = 0.72 + 0.28*sin((vUv.x*1.3 + vUv.y)*150.0);
      float d = vUv.x*0.75 + vUv.y*0.65 - (0.7 + ang*1.1);
      float band = exp(-d*d*16.0);
      float a = uStrength*(0.10 + 0.55*band)*lines;
      gl_FragColor = vec4(col*a + vec3(0.9,1.0,1.0)*band*band*0.28*uStrength, 1.0)*uOpacity;
    }`,
});

const edgeMat = () => new THREE.MeshStandardMaterial({ color: 0x0d2a27, metalness: 0.6, roughness: 0.35, emissive: 0x5ee0d2, emissiveIntensity: 0.25, transparent: true });
const frontMat = (map) => new THREE.MeshPhysicalMaterial({ map, metalness: 0.25, roughness: 0.32, clearcoat: 1, clearcoatRoughness: 0.08, iridescence: 0.9, iridescenceIOR: 1.5, iridescenceThicknessRange: [250, 700], envMapIntensity: 0.9, transparent: true });

function makeCard(frontTex, backTex, backBasic) {
  const g = new THREE.Group();
  const edge = new THREE.Mesh(edgeGeo, edgeMat()); g.add(edge);
  const f = new THREE.Mesh(faceGeo, frontMat(frontTex)); f.position.z = TH / 2 + 0.002; g.add(f);
  const h = new THREE.Mesh(faceGeo, holoMat()); h.position.z = TH / 2 + 0.004; g.add(h);
  const bm = backBasic
    ? new THREE.MeshBasicMaterial({ map: backTex, toneMapped: false, fog: false, transparent: true })
    : new THREE.MeshStandardMaterial({ map: backTex, emissiveMap: backTex, emissive: 0xffffff, emissiveIntensity: 0.18, metalness: 0, roughness: 0.6, envMapIntensity: 0.12, transparent: true });
  const b = new THREE.Mesh(faceGeo, bm); b.rotation.y = Math.PI; b.position.z = -TH / 2 - 0.002; g.add(b);
  g.userData = { holo: h.material, mats: [edge.material, f.material, h.material, bm] };
  scene.add(g);
  return g;
}
const setOpacity = (card, o) => card.userData.mats.forEach((m) => { if (m.uniforms) m.uniforms.uOpacity.value = o; else m.opacity = o; });

// ---------- build ----------
let hero, fly, minis = [], wallDark, wallMint, wallMats;
async function build() {
  const icon = new Image(); icon.src = "assets/icon.png"; await icon.decode();
  await Promise.all(["800 32px Inter", "900 100px Inter", "14px \"JetBrains Mono\""].map((f) => document.fonts.load(f).catch(() => {})));
  hero = makeCard(tex((c) => drawFront(c, icon, { name: "Lieblingskarte", meta: "Nº 001 · HOLO" })), tex((c) => drawBack(c, "")), true);
  fly = makeCard(tex((c) => drawFront(c, icon, { meta: "Nº 002", artH: 330, iconW: 170 })), tex((c) => drawBack(c, "")), false);
  [["Trade.", "Nº 003", "#1f7a70"], ["Track.", "Nº 004", "#2a6f9a"], ["Collect.", "Nº 005", "#5a4bb0"]].forEach(([w, n, a]) => {
    minis.push(makeCard(tex((c) => drawFront(c, icon, { meta: n, artH: 330, iconW: 160, artA: a })), tex((c) => drawBack(c, w)), true));
  });
  // catalogue wall: 30 x 20 cards, every ninth one mint
  const cols = 30, rows = 20, gx = CW + 0.4, gy = CH + 0.45, dark = [], mint = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) ((r * cols + c) % 9 === 4 ? mint : dark).push([(c - (cols - 1) / 2) * gx, (r - (rows - 1) / 2) * gy]);
  const tileTex = tex(drawTile);
  const mk = (list, mat) => { const m = new THREE.InstancedMesh(faceGeo, mat, list.length); const o = new THREE.Object3D(); list.forEach(([x, y], i) => { o.position.set(x, y, 0); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }); scene.add(m); return m; };
  wallMats = [
    new THREE.MeshStandardMaterial({ map: tileTex, metalness: 0.3, roughness: 0.45, transparent: true, envMapIntensity: 0.6 }),
    new THREE.MeshStandardMaterial({ color: 0x2a9f94, metalness: 0.1, roughness: 0.55, emissive: 0x1d6f68, emissiveIntensity: 0.35, envMapIntensity: 0.3, transparent: true }),
  ];
  wallDark = mk(dark, wallMats[0]); wallMint = mk(mint, wallMats[1]);
  renderAt(0);
  await renderer.compileAsync(scene, camera);
  renderAt(0);
  const px1 = new Uint8Array(4); renderer.getContext().readPixels(0, 0, 1, 1, renderer.getContext().RGBA, renderer.getContext().UNSIGNED_BYTE, px1);
}

// ---------- the shot list, as functions of t ----------
function place(card, x, y, z, rx, ry, rz, s) { card.position.set(x, y, z); card.rotation.set(rx * DEG, ry * DEG, rz * DEG, "YXZ"); card.scale.setScalar(s); }

function renderAt(t) {
  if (!hero) return;
  // camera: locked to the HTML grid (z = 16) except while flying over the wall
  camera.position.set(0, 0, D); camera.rotation.set(0, 0, 0); camera.fov = FOV;
  // key light sweeps across so highlights travel over the cards
  keyL.position.set(Math.cos(0.5 + t * 0.55) * 9, 6 + Math.sin(t * 0.4) * 2, 8);

  // 0 hook: hero card spins in, settles, flips to its mint back, then the camera dives into it
  hero.visible = t < bt(4) + 0.02;
  if (hero.visible) {
    const a = seg(t, 0, 1.0, E.expoOut);
    let ry = mix(-372, 0, a), rx = mix(14, 0, a), rz = mix(-18, -6, a), z = mix(-7, 0, a);
    const b = seg(t, 1.0, 1.45, E.sine); rz = mix(rz, 0, b); ry = mix(ry, -12, b);
    const f = seg(t, bt(3), bt(3) + 0.36, E.p3InOut); ry = mix(ry, 180, f);
    const dive = seg(t, 1.6, bt(4), E.expoIn); z = mix(z, 15.2, dive);
    place(hero, 0, mix(0, -0.02, dive), z, rx, ry, rz, 1);
    hero.userData.holo.uniforms.uShift.value = t * 0.15;
  }

  // 1 a holo card flies through the words (between the HTML layers)
  fly.visible = t > 2.55 && t < 3.9;
  if (fly.visible) {
    const k = seg(t, 2.6, 3.85, E.p1InOut);
    place(fly, px(mix(1150, -440, k)), py(mix(1060, 70, k)), mix(1.5, 0, k), mix(24, -14, k), mix(48, -38, k), mix(28, -22, k), 0.66);
    fly.userData.holo.uniforms.uShift.value = k * 0.6;
  }

  // 2 the catalogue wall: the camera pulls back from a few cards to thousands
  const wallOn = t > 4.25 && t < 6.2;
  wallDark.visible = wallMint.visible = wallOn;
  if (wallOn) {
    const k = seg(t, 4.25, 6.2, E.p2Out);
    const op = Math.min(seg(t, 4.25, 4.7, E.p2Out), 1 - seg(t, 5.82, 6.12, E.p2In));
    wallMats.forEach((m) => (m.opacity = op * 0.8));
    [wallDark, wallMint].forEach((m) => { m.position.set(mix(3, -1, k), mix(-2, 1, k), -8); m.rotation.set(-0.42, 0.34, mix(-0.18, -0.06, k)); });
    camera.position.set(mix(1.5, 0, k), mix(-1, 0.5, k), mix(4, 32, k));
    camera.lookAt(mix(2.5, -0.5, k), mix(-1.5, 0.5, k), -9);
  }

  // 5 three cards rise, flip on the half beats, then merge into one at the centre
  const mOn = t > bt(24) - 0.05 && t < 12.76;
  minis.forEach((m, i) => {
    m.visible = mOn;
    if (!mOn) return;
    const s0 = bt(24) + i * 0.06;
    const rise = seg(t, s0, s0 + 0.5, E.expoOut);
    const flip = seg(t, bt(24.5 + i * 0.5), bt(24.5 + i * 0.5) + 0.32, E.p3InOut);
    const merge = seg(t, bt(26), bt(26) + 0.3, E.expoIn);
    const x0 = [228, 540, 852][i];
    const x = px(mix(x0, 540, merge));
    const y = py(675) + mix(-520 * U, 0, rise) + Math.sin(t * 2.2 + i) * 0.04 * (1 - merge);
    const z = mix(0, [-0.12, 0.05, -0.24][i], merge);
    const s = 0.84 * mix(1, 0.8, merge) * mix(1, 0.7, seg(t, 12.56, 12.74, E.p2In));
    place(m, x, y, z, 0, mix(0, 180, flip), mix((i - 1) * 10, 0, rise) + mix(0, -8, merge), s);
    setOpacity(m, Math.min(rise * 1.4, 1) * (1 - seg(t, 12.56, 12.74, E.p2In)));
    m.userData.holo.uniforms.uShift.value = t * 0.2 + i * 0.3;
  });

  camera.updateProjectionMatrix();
  renderer.render(scene, camera);
}

window.__hf = window.__hf || {};
window.__hf.buildReady = window.__hf.buildReady || {};
window.__hf.buildReady.three = build();
window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
window.__render3d = renderAt;
