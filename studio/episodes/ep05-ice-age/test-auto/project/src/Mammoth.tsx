// Woolly mammoth puppet from the AI kit (body, trunk, front leg, back leg). Faces LEFT, walks left.
// 4-beat gait: each foot is planted at a fixed world x for 60% of its cycle (no skating), swings to the next plant.
// Pure function of t. Units: mammoth kit px; ground y = 0 at the feet.
import React from 'react';
import {Img, staticFile} from 'remotion';
import cues from './cues.json';
import {clamp, ease, kick, prog, noise} from './lib';

const MC = cues.mam;
const LEGLEN = 400; // hip (top) -> sole (bottom)
// body piece anchors (body px)
const BODY = {frontHip: [431, 700], backHip: [841, 700], snout: [182, 350]};
const LEGPIV = {fleg: [126, 20], bleg: [138, 20]};
const TRUNKPIV = [117, 22];
const P = MC.period;

// body x in its own units (kit px) along the walk: from 0 to -dist, eased to a stop
const dist = (MC.x0 - MC.x1) / MC.scale;
export const bodyU = (t: number) => {
  const p = clamp((t - MC.t0) / (MC.t1 - MC.t0));
  // constant speed, then ease-out over the last 30%
  const k = 0.7;
  const v = 1 / (k + (1 - k) / 2);
  const u = p < k ? v * p : v * k + v * (1 - k) * (1 - (1 - (p - k) / (1 - k)) ** 2) / 2;
  return -dist * u;
};

const legFoot = (t: number, phase: number, hipOff: number) => {
  const c = (t - MC.t0) / P + phase;
  const k = Math.floor(c);
  const f = c - k;
  const plant = (kk: number) => bodyU(MC.t0 + (kk - phase + 0.3) * P) + hipOff;
  const X0 = plant(k);
  if (f < 0.6) return {x: X0, y: 0};
  const X1 = plant(k + 1);
  const s = (f - 0.6) / 0.4;
  const lift = 60 * Math.sin(Math.PI * s) * clamp(Math.abs(X1 - X0) / 120);
  return {x: X0 + (X1 - X0) * ease.inOut(s), y: -lift};
};

export const Mammoth: React.FC<{t: number; trumpet: number; look: number}> = ({t, trumpet, look}) => {
  const u = bodyU(t);
  const walking = t > MC.t0 && t < MC.t1;
  const bob = walking ? 8 * Math.cos(((t - MC.t0) / P) * 4 * Math.PI) : 3 * Math.sin(t * 2.2);
  const bodyTop = -1080 + bob; // hips (body y 700) sit one leg length (380) above the ground
  const legs = [
    {src: 'bleg', hip: BODY.backHip, ph: 0.0, dim: true},
    {src: 'fleg', hip: BODY.frontHip, ph: 0.25, dim: true},
    {src: 'bleg', hip: BODY.backHip, ph: 0.5, dim: false},
    {src: 'fleg', hip: BODY.frontHip, ph: 0.75, dim: false},
  ];
  const tr = clamp(trumpet);
  const trunkR = 8 * Math.sin(t * 1.7) + 4 * noise(t * 0.8, 9) + 118 * ease.out3(tr) - 20 * kick(t, cues.ev.trumpet, 3, 3) * (tr > 0 ? 1 : 0);
  const headTilt = -6 * ease.out3(tr) + look;
  return (
    <div style={{position: 'absolute', left: 0, top: 0}}>
      {legs.map((L, i) => {
        const off = (L.dim ? -40 : 0);
        const hx = u + L.hip[0] + off - 500;
        const ft = legFoot(t, L.ph, L.hip[0] + off - 500);
        const hy = bodyTop + L.hip[1];
        const a = (Math.atan2(ft.x - hx, ft.y - hy) * 180) / Math.PI; // 0 = straight down
        const piv = (LEGPIV as any)[L.src];
        return (
          <Img
            key={i}
            src={staticFile(`mam/${L.src}.png`)}
            style={{
              position: 'absolute', left: 0, top: 0, transformOrigin: '0 0',
              transform: `translate(${hx}px, ${hy + ft.y * 0.6}px) rotate(${-a}deg) translate(${-piv[0]}px, ${-piv[1]}px)`,
              filter: L.dim ? 'brightness(0.72)' : undefined,
            }}
          />
        );
      })}
      <div style={{position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', transform: `translate(${u - 500}px, ${bodyTop}px) rotate(${headTilt * 0.25}deg)`}}>
        <Img
          src={staticFile('mam/trunk.png')}
          style={{
            position: 'absolute', left: 0, top: 0, transformOrigin: '0 0',
            transform: `translate(${BODY.snout[0]}px, ${BODY.snout[1]}px) rotate(${trunkR}deg) translate(${-TRUNKPIV[0]}px, ${-TRUNKPIV[1]}px)`,
          }}
        />
        <Img src={staticFile('mam/body.png')} style={{position: 'absolute', left: 0, top: 0}} />
      </div>
    </div>
  );
};

// foot-down times of the near feet (for the thump SFX), same formula as the picture
export const mammothFootfalls = () => {
  const out: number[] = [];
  for (const ph of [0, 0.25, 0.5, 0.75]) for (let k = -2; k < 12; k++) {
    const tl = MC.t0 + (k - ph + 1) * P; // swing ends at cycle k+1 start
    if (tl > MC.t0 && tl < MC.t1 + 0.3) out.push(tl);
  }
  return out;
};
