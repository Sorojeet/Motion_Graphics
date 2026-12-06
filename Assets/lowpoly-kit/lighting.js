// Lighting presets for lowpoly-kit scenes (outdoor, world-scale), matching the New_videos engine presets:
//   FLAT LIGHT  — even, shadowless, poster-like; colours read exactly as picked
//   KEY LIGHT   — one strong warm sun, hard shadows, low ambient; dramatic
//   FILL + RIM  — warm key, cool fill, bright rim from behind the subject (relative to camera)
//   GLOW + FOG  — dark, foggy, dim moonlight, glowing point lights + bloom
// Usage:
//   import { makeLighting } from './lighting.js';
//   const L = makeLighting(scene, renderer, { sky, bloom, size: 40 });   // sky = skyDome(...) uniforms, bloom = UnrealBloomPass
//   L.glow([x,y,z], 0xff9a40, 30, 18);                                     // optional glow (only lit under glow-fog)
//   // every frame, after the camera is placed:
//   L.update(camera, 'key')  or  L.update(camera, { 'fill-rim': .7, 'glow-fog': .3 })
//   L.blend(t, [[0,'flat'],[8,'key',1.5],[20,'glow-fog',0]]) -> weights for a timeline (seconds, preset, fade)
import * as THREE from 'three';
const C = (h) => new THREE.Color(h);
export const PRESETS = {
  'flat': { skyTop: 0xbcd4f0, skyLow: 0xf2f4f6, fog: 0.0012, exposure: 1.1, bloom: 0.0,
    hemi: [0xffffff, 0xdfe4ee, 1.7], dirs: [{ color: 0xffffff, i: 0.9, dir: [2, 4, 5], shadow: false }] },
  'key': { skyTop: 0x3a4a78, skyLow: 0xf0a878, fog: 0.0016, exposure: 1.0, bloom: 0.15,
    hemi: [0x9fb4d8, 0x20160f, 0.45], dirs: [{ color: 0xffe0b0, i: 4.2, dir: [5, 4, 2], shadow: true }] },
  'fill-rim': { skyTop: 0x1b2140, skyLow: 0x5a6aa0, fog: 0.006, exposure: 1.05, bloom: 0.25,
    hemi: [0xbcd7ff, 0x2a2030, 0.5], dirs: [{ color: 0xffe2b8, i: 3.0, dir: [4, 5, 4], shadow: true, cam: 'key' },
      { color: 0x9cc0ff, i: 1.0, dir: [-5, 1, 3], shadow: false, cam: 'fill' }, { color: 0x8fd0ff, i: 4.5, dir: [-2, 3, -6], shadow: false, cam: 'rim' }] },
  'glow-fog': { skyTop: 0x05070f, skyLow: 0x0b0f1e, fog: 0.035, exposure: 1.15, bloom: 0.9,
    hemi: [0x3a4a80, 0x0a0608, 0.35], dirs: [{ color: 0x7f9cff, i: 0.9, dir: [-3, 6, 2], shadow: true }] },
};
export function makeLighting(scene, renderer, { sky = null, bloom = null, size = 40 } = {}) {
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  scene.fog = new THREE.FogExp2(0x000000, 0.002);
  const parts = {};
  for (const [name, p] of Object.entries(PRESETS)) {
    const g = new THREE.Group(); g.name = 'lighting-' + name; scene.add(g);
    const hemi = new THREE.HemisphereLight(p.hemi[0], p.hemi[1], p.hemi[2]); g.add(hemi);
    const dirs = p.dirs.map((d) => { const l = new THREE.DirectionalLight(d.color, d.i);
      if (d.shadow) { l.castShadow = true; l.shadow.mapSize.set(2048, 2048); Object.assign(l.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 1, far: 400 }); l.shadow.bias = -0.0006; l.shadow.normalBias = 0.06; }
      g.add(l); g.add(l.target); return { l, d }; });
    parts[name] = { g, hemi, dirs, glows: [], p };
  }
  const tmp = new THREE.Vector3(), fwd = new THREE.Vector3(), right = new THREE.Vector3();
  const api = {
    parts,
    glow(pos, color = 0xff9a40, intensity = 30, distance = 18, orb = 0) {
      const l = new THREE.PointLight(color, intensity, distance, 2); l.position.set(...pos); l.userData.base = intensity;
      if (orb) l.add(new THREE.Mesh(new THREE.IcosahedronGeometry(orb, 1), new THREE.MeshBasicMaterial({ color })));
      parts['glow-fog'].g.add(l); parts['glow-fog'].glows.push(l); return l;
    },
    weights(x) { return typeof x === 'string' ? { [x]: 1 } : { ...x }; },
    blend(t, timeline) {
      let w = api.weights(timeline[0][1]);
      for (let i = 1; i < timeline.length; i++) { const [st, target, fade = 1] = timeline[i]; if (t < st) break;
        const k = fade > 0 ? Math.min(1, (t - st) / fade) : 1, s = k * k * (3 - 2 * k), to = api.weights(target), out = {};
        for (const n of new Set([...Object.keys(w), ...Object.keys(to)])) out[n] = (w[n] || 0) * (1 - s) + (to[n] || 0) * s; w = out; }
      return w;
    },
    update(camera, which) {
      const W = api.weights(which); let tot = 0; const top = C(0), low = C(0); let fog = 0, exp = 0, bl = 0;
      camera.getWorldDirection(fwd); fwd.y = 0; if (fwd.lengthSq() < 1e-6) fwd.set(0, 0, -1); fwd.normalize(); right.crossVectors(fwd, new THREE.Vector3(0, 1, 0));
      for (const [name, P] of Object.entries(parts)) {
        const w = W[name] || 0; tot += w; P.g.visible = w > 0.001;
        P.hemi.intensity = P.p.hemi[2] * w;
        for (const { l, d } of P.dirs) {
          l.intensity = d.i * w; l.castShadow = !!d.shadow && w > 0.5;
          if (d.cam) { // directions relative to the camera: key front-side, fill other side, rim from behind the subject
            const k = d.cam === 'key' ? [.7, .9, .55] : d.cam === 'fill' ? [-.9, .25, .45] : [-.25, .45, -1.0];
            tmp.copy(right).multiplyScalar(k[0]).addScaledVector(fwd, -k[2]); tmp.y = k[1]; tmp.normalize().multiplyScalar(60);
          } else tmp.set(...d.dir).normalize().multiplyScalar(60);
          l.position.copy(camera.position).add(tmp); l.target.position.copy(camera.position);
        }
        for (const g of P.glows) g.intensity = g.userData.base * w;
        top.add(C(P.p.skyTop).multiplyScalar(w)); low.add(C(P.p.skyLow).multiplyScalar(w));
        fog += P.p.fog * w; exp += P.p.exposure * w; bl += P.p.bloom * w;
      }
      if (tot > 0) { top.multiplyScalar(1 / tot); low.multiplyScalar(1 / tot); fog /= tot; exp /= tot; bl /= tot; }
      if (sky) { sky.top.value.copy(top); sky.low.value.copy(low); }
      scene.fog.color.copy(low); scene.fog.density = fog; renderer.toneMappingExposure = exp;
      if (bloom) { bloom.strength = bl; bloom.threshold = W['glow-fog'] > .5 ? .7 : .85; }
    },
  };
  return api;
}
