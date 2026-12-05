import React from 'react';
import cues from './cues.json';
import {hash, kf, clamp, prog, ease} from './lib';

const WIND = cues.wind as [number, number][];
export const wind = (t: number) => kf(t, WIND, (x) => x);
// integral of wind (px of drift), numeric, pure function of t
export const windInt = (t: number) => {
  let s = 0;
  const dt = 0.05;
  for (let x = 0; x < t; x += dt) s += wind(x) * Math.min(dt, t - x);
  return s;
};

type SnowLayer = {n: number; r: [number, number]; vy: [number, number]; drift: number; op: number; par: number; soft?: boolean};
const LAYERS: SnowLayer[] = [
  {n: 90, r: [2, 3.6], vy: [50, 90], drift: 260, op: 0.85, par: 0.25},
  {n: 45, r: [4, 6.5], vy: [110, 170], drift: 520, op: 0.95, par: 0.55},
  {n: 12, r: [13, 24], vy: [260, 380], drift: 1100, op: 0.55, par: 1.1, soft: true},
];

// screen-space snow, three depths; wind pushes it sideways, camera pan shifts it by depth
export const Snow: React.FC<{t: number; W: number; H: number; camX: number; only?: 'back' | 'front'}> = ({t, W, H, camX, only}) => {
  const wi = windInt(t);
  const layers = LAYERS.map((L, li) => ({L, li})).filter(({li}) => (only === 'front' ? li === 2 : only === 'back' ? li < 2 : true));
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      <defs>
        <radialGradient id="soft">
          <stop offset="0%" stopColor="#fff" stopOpacity="1" />
          <stop offset="55%" stopColor="#fff" stopOpacity="0.6" />
          <stop offset="100%" stopColor="#fff" stopOpacity="0" />
        </radialGradient>
      </defs>
      {layers.map(({L, li}) =>
        Array.from({length: Math.round(L.n * (W * H) / (1920 * 1080))}).map((_, i) => {
          const s = li * 1000 + i;
          const r = L.r[0] + (L.r[1] - L.r[0]) * hash(s + 0.1);
          const vy = L.vy[0] + (L.vy[1] - L.vy[0]) * hash(s + 0.2);
          const pw = W + 80;
          const ph = H + 80;
          const y = (((hash(s + 0.3) * ph + vy * t) % ph) + ph) % ph - 40;
          const sway = 22 * Math.sin(t * (0.8 + hash(s + 0.4)) * 2 + hash(s + 0.5) * 6);
          const x = (((hash(s + 0.6) * pw + wi * L.drift * (0.7 + 0.6 * hash(s + 0.7)) + sway - camX * L.par) % pw) + pw) % pw - 40;
          return L.soft ? (
            <circle key={s} cx={x} cy={y} r={r} fill="url(#soft)" opacity={L.op} />
          ) : (
            <circle key={s} cx={x} cy={y} r={r} fill="#fff" opacity={L.op * (0.7 + 0.3 * hash(s + 0.8))} />
          );
        }),
      )}
    </svg>
  );
};

// wind streaks: hand-drawn swirls that travel across (stroke-dash window along the path)
const SHAPES = [
  'M0 60 C 180 40, 360 90, 560 55 S 860 30, 900 70 C 930 100, 880 125, 855 100 C 840 85, 865 70, 880 82',
  'M0 50 C 220 80, 420 20, 640 50 S 900 70, 1000 45',
  'M0 70 C 160 50, 300 90, 470 60 C 600 38, 700 60, 760 80 C 800 95, 790 120, 765 112 C 745 105, 752 88, 770 92',
];
export const Wind: React.FC<{t: number; W: number; H: number; yMin?: number; yMax?: number}> = ({t, W, H, yMin = 0.08, yMax = 0.85}) => {
  const out: React.ReactNode[] = [];
  const period = 0.16;
  const k1 = Math.floor(t / period);
  for (let k = k1 - 8; k <= k1; k++) {
    if (k < 0) continue;
    const t0 = k * period;
    const life = 1.05;
    const x = (t - t0) / life;
    if (x < 0 || x > 1) continue;
    if (hash(k + 0.11) > wind(t0) * 0.55) continue;
    const shape = SHAPES[Math.floor(hash(k + 0.22) * SHAPES.length)];
    const y = (yMin + (yMax - yMin) * hash(k + 0.33)) * H;
    const sc = (0.55 + 0.6 * hash(k + 0.44)) * (W / 1920);
    const x0 = -200 + hash(k + 0.55) * W * 0.6;
    const head = ease.inOut(x) * 1.35;
    out.push(
      <path
        key={k}
        d={shape}
        pathLength={1}
        transform={`translate(${x0 + x * 260 * sc} ${y}) scale(${sc * 1.25} ${sc})`}
        fill="none"
        stroke="#fff"
        strokeWidth={4.5 / sc}
        strokeLinecap="round"
        strokeDasharray="0.32 2"
        strokeDashoffset={-(head - 0.32)}
        opacity={0.8 * Math.sin(Math.PI * x)}
      />,
    );
  }
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      {out}
    </svg>
  );
};

// breath vapour puff in canvas coords (placed inside a Plane)
export const Puff: React.FC<{t: number; t0: number; x: number; y: number; dir?: number; scale?: number}> = ({t, t0, x, y, dir = 1, scale = 1}) => {
  const p = (t - t0) / 1.3;
  if (p < 0 || p > 1) return null;
  return (
    <svg style={{position: 'absolute', left: x - 400, top: y - 300, overflow: 'visible'}} width={800} height={600}>
      <defs>
        <radialGradient id="puffg">
          <stop offset="0%" stopColor="#fff" stopOpacity="0.95" />
          <stop offset="60%" stopColor="#fff" stopOpacity="0.5" />
          <stop offset="100%" stopColor="#fff" stopOpacity="0" />
        </radialGradient>
      </defs>
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const pi = clamp(p * 1.25 - i * 0.05);
        const e = ease.out3(pi);
        const cx = 400 + dir * (30 + e * (150 + i * 30)) * scale + Math.sin(i * 2.1) * 25 * e * scale;
        const cy = 300 + (-10 - e * (40 + i * 18) + Math.cos(i * 1.7) * 18) * scale;
        const r = (22 + e * (60 + i * 10)) * scale;
        return <circle key={i} cx={cx} cy={cy} r={r} fill="url(#puffg)" opacity={(1 - pi) * 0.85 * clamp(pi * 8)} />;
      })}
    </svg>
  );
};

export const within = (t: number, a: number, b: number) => t >= a && t < b;
export const fadeWin = (t: number, a: number, b: number, f = 0.25) => clamp(prog(t, a, a + f)) * clamp(1 - prog(t, b - f, b));
