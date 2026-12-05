import React from 'react';
import {Img, staticFile} from 'remotion';
import cues from './cues.json';
import {boil, clamp, ease, hash, kf, lerp, noise, pick, prog, spring, Fmt, kick} from './lib';
import {SEG, uAt, walkPose, DavePose} from './rig';
import {DaveSide} from './Dave';
import {Mammoth} from './Mammoth';
import {DrawPath, INK, Note, PAPER, RED, Stamp, tornRect, TypeSlip, TAPE} from './Ui';

const EV = cues.ev as Record<string, number>;
const WD = cues.words as Record<string, number>;
const W1 = SEG.w1;
const W2 = SEG.w2;
const UCUT = uAt(W1, EV.cut);
const XEND = uAt(W1, 18) - UCUT; // where Dave stops (world x, Dave units)
const daveXw1 = (t: number) => uAt(W1, t) - UCUT;

export const steppeScale = (fmt: Fmt) => pick(fmt, 0.46, 0.56);
const groundY = (fmt: Fmt, H: number) => pick(fmt, 0.8, 0.76) * H;

// big mammoth: walks in from the right and stops in front of Dave
const MX_END = XEND + 1400;
const MIN = 14.6;
const MD = 1500;
const mammothX = (t: number) => MX_END + MD * (1 - ease.out3(prog(t, MIN, EV.bigStop)));

// Dave's world x (both walk segments)
export const daveX = (t: number) => (t < EV.exit ? daveXw1(t) : XEND - uAt(W2, t));

const camX = (t: number, fmt: Fmt, W: number) => {
  const s = steppeScale(fmt);
  // smoothed Dave position (window average: pure function of t)
  let acc = 0;
  const n = 8;
  for (let i = 0; i < n; i++) acc += daveXw1(Math.min(t, 19) - i * 0.06);
  const dx = acc / n;
  const fx0 = pick(fmt, 0.36, 0.3);
  const fx1 = pick(fmt, 0.3, 0.2);
  const fx = lerp(fx0, fx1, ease.inOut(prog(t, 15.5, 17.8)));
  // at the cut the camera matches the map framing exactly (Dave at fx0): use the true position there
  const k = clamp(prog(t, EV.cut, EV.cut + 0.9));
  const base = lerp(daveXw1(t), dx, ease.inOut(k)) + (0.5 - fx) * (W / s);
  // end: drift right a little while Dave walks off to the left
  return base + 260 * ease.inOut(prog(t, 21.9, 23.6)) + kick(t, EV.bigStop, 3, 5) * 18;
};

// layered paper landscape: one ridge path per layer, generated from noise in world units
const ridge = (seed: number, x0: number, x1: number, yBase: number, amp: number, freq: number, bottom: number) => {
  let d = `M${x0} ${bottom} L${x0} ${yBase}`;
  for (let x = x0; x <= x1; x += 60) {
    const y = yBase - amp * (0.6 * noise(x * freq, seed) + 0.4 * noise(x * freq * 2.7, seed + 3));
    d += ` L${x} ${y.toFixed(1)}`;
  }
  return d + ` L${x1} ${bottom} Z`;
};
const LAYERS = {
  glacier: ridge(11, -9000, 14000, -1500, 260, 0.0011, 400),
  hills: ridge(12, -9000, 14000, -980, 130, 0.0016, 400),
  mid: ridge(13, -9000, 14000, -560, 70, 0.002, 1200),
};
// glacier crevasses
const CRACKS = Array.from({length: 60}).map((_, i) => {
  const x = -9000 + i * 390 + hash(i) * 200;
  const y = -1500 + 40 + hash(i + 9) * 160;
  return `M${x} ${y} l ${20 - hash(i + 3) * 40} 70 l ${10 - hash(i + 4) * 20} 60`;
});

const Tuft: React.FC<{x: number; y: number; h: number; sway: number; c: string; seed: number; ink?: string}> = ({x, y, h, sway, c, seed, ink = INK}) => {
  const blades = 5;
  return (
    <g>
      {Array.from({length: blades}).map((_, i) => {
        const bx = x + (i - 2) * h * 0.12;
        const lean = (i - 2) * 0.22 + sway * (0.8 + 0.4 * hash(seed + i));
        const tx = bx + Math.sin(lean) * h * (0.8 + 0.3 * hash(seed + i * 3));
        const ty = y - Math.cos(lean) * h * (0.8 + 0.3 * hash(seed + i * 3));
        return <path key={i} d={`M${bx - h * 0.05} ${y} Q ${(bx + tx) / 2} ${(y + ty) / 2 - h * 0.1} ${tx} ${ty} Q ${(bx + tx) / 2 + h * 0.06} ${(y + ty) / 2} ${bx + h * 0.05} ${y} Z`} fill={c} stroke={ink} strokeWidth={h * 0.028} strokeLinejoin="round" />;
      })}
    </g>
  );
};

const gustK = (t: number) => kf(t, [[11, 0.35], [13.5, 0.45], [13.85, 1.0], [15.0, 0.8], [16.5, 0.45], [23.6, 0.4]]);

export const SteppeShot: React.FC<{t: number; fmt: Fmt; W: number; H: number}> = ({t, fmt, W, H}) => {
  const s = steppeScale(fmt);
  const Gy = groundY(fmt, H);
  const cx = camX(t, fmt, W);
  // layer transform: world x -> screen with parallax f; layers sit at depth with their own scale
  const L = (f: number, k: number, yOff: number) => `translate(${W / 2 - cx * f * s * k} ${Gy + yOff}) scale(${s * k})`;
  const wind = gustK(t);
  const sw = (x: number, depth: number) => (0.12 + 0.5 * wind) * (0.6 + 0.4 * Math.sin(t * 3.1 + x * 0.004 + depth)) + 0.08 * noise(t * 2 + x * 0.01, depth);

  // ---- Dave pose / timeline
  const standT = Math.min(t, 18.0);
  let pose: DavePose = t < EV.exit ? walkPose(W1, standT) : walkPose(W2, t);
  let jumpY = 0;
  let crouch = 0;
  let upperRot = 0;
  let squash = 1;
  if (t >= EV.anticip && t < EV.jump) crouch = 70 * ease.out3(prog(t, EV.anticip, EV.jump));
  if (t >= EV.jump && t < EV.land) {
    const p = prog(t, EV.jump, EV.land);
    jumpY = -4 * 190 * p * (1 - p);
    crouch = 70 * (1 - ease.out3(clamp(p * 4)));
    squash = 1 + 0.06 * Math.sin(Math.PI * p);
  }
  if (t >= EV.land && t < EV.land + 0.5) {
    crouch = 55 * Math.exp(-(t - EV.land) * 9) * (1 - Math.exp(-(t - EV.land) * 60));
    squash = 1 - 0.07 * Math.exp(-(t - EV.land) * 10);
  }
  if (crouch) pose = {...pose, hip: [pose.hip[0], pose.hip[1] + crouch]};
  // looks up at the trunk tap, raises the phone, settles
  upperRot += -5 * ease.inOut(prog(t, EV.trunkTap, EV.trunkTap + 0.2)) * (1 - ease.inOut(prog(t, EV.insetIn + 0.6, EV.phoneUp)));
  upperRot += -9 * ease.backOut(prog(t, EV.phoneUp, EV.phoneUp + 0.35)) * (1 - ease.inOut(prog(t, EV.flash + 0.35, EV.turn)));
  // trembling while terrified
  const tremble = t > EV.land && t < EV.phoneUp ? 2.2 * Math.sin(t * 2 * Math.PI * 11) : 0;
  const breath = t > EV.daveStop && t < EV.exit ? Math.sin((t - EV.daveStop) * 2.6) * 3 : 0;
  // paper flip turn: scale x 1 -> -1
  const flip = t < EV.turn ? 1 : t < EV.exit ? Math.cos(Math.PI * prog(t, EV.turn, EV.exit)) : -1;
  const dir = Math.abs(flip) < 0.04 ? (flip < 0 ? -0.04 : 0.04) : flip;
  const dxw = daveX(t);
  const dsx = W / 2 + (dxw - cx) * s;

  // ---- footprints in the snow trail + snow kicked up at each landing
  const steps = [
    ...W1.steps.filter((k) => k.td <= Math.min(t, 18) && k.td > t - 3).map((k) => ({x: k.x1 - UCUT, td: k.td, foot: k.foot, d: 1})),
    ...W2.steps.filter((k) => k.td <= t && k.td > t - 3).map((k) => ({x: XEND - k.x1, td: k.td, foot: k.foot, d: -1})),
  ];
  const prints = steps.map((k, i) => (
    <g key={i} opacity={clamp(1 - (t - k.td) / 3) * 0.5} transform={`translate(${k.x} ${k.foot ? -10 : 12}) scale(${k.d} 1)`}>
      <ellipse cx={28} cy={0} rx={62} ry={11} fill="#8C8A86" />
      <ellipse cx={-40} cy={0} rx={30} ry={10} fill="#8C8A86" />
    </g>
  ));
  const puffs = steps
    .filter((k) => t - k.td < 0.6)
    .map((k, i) =>
      Array.from({length: 7}).map((_, j) => {
        const p = (t - k.td) / 0.6;
        const a = Math.PI * (0.1 + 0.8 * hash(k.td * 13 + j));
        const r = (60 + 120 * hash(k.td * 7 + j)) * ease.out3(p);
        const x = k.x + k.d * (-30 + Math.cos(a) * r * (j % 2 ? 1 : -0.6));
        const y = -Math.sin(a) * r * 0.55 + 140 * p * p;
        return <circle key={i * 10 + j} cx={x} cy={y} r={(10 + 9 * hash(j + k.td)) * (1 - p * 0.5)} fill="#FFFFFF" opacity={(1 - p) * 0.85} />;
      }),
    );

  // ---- big mammoth
  const mx = mammothX(t);
  const md = MX_END + MD - mx; // distance walked
  const mLift = clamp((mammothX(t - 0.05) - mx) / 20);
  let trunk = 0;
  trunk += 28 * ease.inOut(prog(t, EV.trunkTap - 0.25, EV.trunkTap)) * (1 - ease.inOut(prog(t, EV.trunkTap + 0.1, EV.trunkTap + 0.45)));
  trunk += 105 * ease.backOut(prog(t, EV.trumpet - 0.15, EV.trumpet + 0.2)) * (1 - ease.inOut(prog(t, EV.trumpet + 1.1, EV.trumpet + 1.6)));
  let head = 6 * ease.inOut(prog(t, EV.trumpet - 0.15, EV.trumpet + 0.2)) * (1 - ease.inOut(prog(t, EV.trumpet + 1.1, EV.trumpet + 1.6)));
  head += -3 * kick(t, EV.flash, 4, 4);
  head += 1.5 * Math.sin(t * 1.3);
  const blink = (t > EV.flash && t < EV.flash + 0.45) || (t > 19.6 && t < 19.72);

  // ---- far herd (parallax plane 0.42, small): enters from the right on "herds"
  const kH = 0.16;
  const fH = 0.42;
  const cx16 = camX(16.2, fmt, W);
  const herd = [0, 1, 2, 3, 4].map((i) => {
    const sxi = W * (0.04 + 0.115 * i + 0.03 * hash(i + 11));
    const lx = (sxi - W / 2 + cx16 * fH * s * kH) / (s * kH);
    const v = 900 + 150 * hash(i);
    const walked = (t - 10) * v;
    return {x: lx - (t - 16.2) * v, d: walked, sc: 0.85 + 0.3 * hash(i + 5), seed: hash(i + 2), graze: i % 2 === 1};
  });

  const sz = pick(fmt, 1, 1.15);
  const insetX = pick(fmt, W * 0.13, W * 0.26);
  const insetY = pick(fmt, H * 0.36, H * 0.37);
  const exclam = t > EV.jump && t < EV.land + 0.5;

  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'hidden', background: '#DCE7E8'}}>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <defs>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#B9D2DC" />
            <stop offset="0.6" stopColor="#E4ECE6" />
            <stop offset="1" stopColor="#EFEDE2" />
          </linearGradient>
          <pattern id="spaper" patternUnits="userSpaceOnUse" width={1400} height={1400}>
            <image href={staticFile('tex/paper.png')} width={1400} height={1400} />
          </pattern>
          <filter id="storn" x="-1%" y="-5%" width="102%" height="110%">
            <feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="3" seed="9" />
            <feDisplacementMap in="SourceGraphic" scale="12" />
          </filter>
        </defs>
        <rect x={0} y={0} width={W} height={H} fill="url(#sky)" />
        {/* clouds: torn white paper, slow drift */}
        {[0, 1, 2].map((i) => {
          const x = ((hash(i + 1) * W * 1.4 - t * 14 * (1 + i * 0.3) - cx * 0.03 * s) % (W * 1.5) + W * 1.5) % (W * 1.5) - W * 0.25;
          const y = H * (0.08 + 0.12 * hash(i + 4)) * pick(fmt, 1, 1.4);
          const w = 300 + 160 * hash(i + 7);
          return (
            <g key={i} transform={`translate(${x} ${y})`} filter="url(#storn)">
              <ellipse cx={4} cy={8} rx={w / 2} ry={w * 0.16} fill="rgba(80,100,110,0.18)" />
              <ellipse cx={0} cy={0} rx={w / 2} ry={w * 0.16} fill="#FBFCFA" />
              <ellipse cx={-w * 0.12} cy={-w * 0.1} rx={w * 0.24} ry={w * 0.14} fill="#FBFCFA" />
              <ellipse cx={w * 0.14} cy={-w * 0.08} rx={w * 0.2} ry={w * 0.12} fill="#FBFCFA" />
            </g>
          );
        })}
        {/* far glacier wall */}
        <g transform={L(0.12, 0.42, -pick(fmt, 0.06, 0.12) * H)} filter="url(#storn)">
          <path d={LAYERS.glacier} fill="rgba(60,90,110,0.25)" transform="translate(14 18)" />
          <path d={LAYERS.glacier} fill="#F2F7F9" stroke="#7FA6BF" strokeWidth={8} />
          <path d={LAYERS.glacier} fill="url(#spaper)" style={{mixBlendMode: 'multiply'}} />
          {CRACKS.map((d, i) => (
            <path key={i} d={d} stroke="#8DB3CB" strokeWidth={7} fill="none" strokeLinecap="round" />
          ))}
        </g>
        {/* far hills */}
        <g transform={L(0.25, 0.55, -pick(fmt, 0.03, 0.08) * H)} filter="url(#storn)">
          <path d={LAYERS.hills} fill="rgba(60,50,30,0.22)" transform="translate(12 14)" />
          <path d={LAYERS.hills} fill="#CFC39C" stroke="#9D8F69" strokeWidth={7} />
          <path d={LAYERS.hills} fill="url(#spaper)" style={{mixBlendMode: 'multiply'}} />
        </g>
        {/* far herd on the hills */}
        <g transform={L(fH, kH, -pick(fmt, 0.222, 0.208) * H)}>
          {herd.map((m, i) => (
            <g key={i} transform={`translate(${m.x} 0) scale(${m.sc})`}>
              <Mammoth d={m.d} tint="#76665A" seed={m.seed} headRot={m.graze ? -10 + 4 * Math.sin(t * 2 + i) : 0} />
            </g>
          ))}
        </g>
        {/* mid steppe */}
        <g transform={L(0.6, 0.75, -pick(fmt, 0.03, 0.04) * H)} filter="url(#storn)">
          <path d={LAYERS.mid} fill="rgba(60,50,30,0.22)" transform="translate(12 14)" />
          <path d={LAYERS.mid} fill="#D9C185" stroke="#A88E55" strokeWidth={7} />
          <path d={LAYERS.mid} fill="url(#spaper)" style={{mixBlendMode: 'multiply'}} />
          {Array.from({length: 46}).map((_, i) => {
            const x = -4000 + i * 330 + hash(i) * 150;
            return <Tuft key={i} x={x} y={-560 + 140 * hash(i + 2)} h={90 + 50 * hash(i + 3)} sway={sw(x, 1)} c="#C7AA5E" seed={i} />;
          })}
        </g>
        {/* ground plane (Dave's) */}
        <g transform={L(1, 1, 0)}>
          <path d={`M-8000 -330 ${Array.from({length: 120}).map((_, i) => `L${-8000 + i * 180} ${-330 + 30 * noise(i * 0.7, 4)}`).join(' ')} L 14000 -330 L 14000 2600 L -8000 2600 Z`} fill="#E4CB86" stroke="#B09453" strokeWidth={7} />
          <path d={`M-8000 -330 L 14000 -330 L 14000 2600 L -8000 2600 Z`} fill="url(#spaper)" style={{mixBlendMode: 'multiply'}} />
          {/* snow trail: torn white strip */}
          <g filter="url(#storn)">
            <path d={`M-8000 -70 ${Array.from({length: 120}).map((_, i) => `L${-8000 + i * 180} ${-70 + 14 * noise(i * 0.9, 7)}`).join(' ')} L 14000 -70 L 14000 110 ${Array.from({length: 120}).map((_, i) => `L${14000 - i * 180} ${110 + 16 * noise(i * 1.1, 8)}`).join(' ')} Z`} fill="#F4F4EF" stroke="#B9C4C8" strokeWidth={6} />
          </g>
          {/* route dashes along the trail, drawn ahead of Dave */}
          <path d={`M-8000 30 L ${Math.max(-7000, daveXw1(Math.min(t, 18)) + 620)} 30`} stroke={RED} strokeWidth={13} strokeDasharray="70 48" strokeLinecap="round" opacity={0.9} />
          {prints}
          {Array.from({length: 30}).map((_, i) => {
            const x = -3000 + i * 420 + hash(i + 40) * 200;
            return <Tuft key={i} x={x} y={-200 - 90 * hash(i + 41)} h={120 + 60 * hash(i + 42)} sway={sw(x, 2)} c="#D2B566" seed={i + 50} />;
          })}
          {/* big mammoth, behind Dave */}
          <g transform={`translate(${mx} -40)`}>
            <ellipse cx={80} cy={40} rx={980} ry={60} fill="#3B2A1E" opacity={0.2} />
            <Mammoth d={md} liftK={mLift} trunkRot={trunk} headRot={head} blink={blink} />
          </g>
          {puffs}
        </g>
      </svg>
      {/* Dave */}
      <DaveSide
        pose={pose}
        x={dsx + tremble}
        y={Gy + jumpY * s}
        s={s}
        dir={dir}
        upperRot={upperRot}
        upperDy={breath}
        squash={squash}
        shadow="ground"
      />
      {/* foreground grass, fast parallax */}
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, filter: 'blur(2.5px)'}}>
        <g transform={L(1.45, 1.3, pick(fmt, 0.17, 0.2) * H)}>
          {Array.from({length: 30}).map((_, i) => {
            const x = -3000 + i * 700 + hash(i + 70) * 360;
            return <Tuft key={i} x={x} y={0} h={170 + 110 * hash(i + 71)} sway={sw(x, 3) * 1.2} c="#E0BF68" seed={i + 90} ink="#8A6A30" />;
          })}
        </g>
      </svg>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        {/* wind streaks on the gust */}
        {Array.from({length: 9}).map((_, i) => {
          const t0 = 13.55 + i * 0.22 + hash(i) * 0.2;
          const p = (t - t0) / 0.9;
          if (p < 0 || p > 1) return null;
          const y = H * (0.18 + 0.5 * hash(i + 3));
          const x0 = W * (0.0 + 0.6 * hash(i + 5));
          return (
            <path
              key={i}
              d={`M${x0} ${y} c 120 -30 260 30 400 0 s 200 -40 260 -10`}
              pathLength={1}
              strokeDasharray="0.35 2"
              strokeDashoffset={-(ease.inOut(p) * 1.35 - 0.35)}
              stroke="#FFFFFF"
              strokeWidth={6}
              fill="none"
              strokeLinecap="round"
              opacity={0.9 * Math.sin(Math.PI * p)}
              transform={`translate(${p * 300} 0)`}
            />
          );
        })}
        {/* dry snow flurries */}
        {Array.from({length: 40}).map((_, i) => {
          const sp = 60 + 80 * hash(i + 0.3);
          const y = ((hash(i + 0.1) * H + sp * t) % (H + 40)) - 20;
          const x = ((((hash(i + 0.2) * W - t * (200 + 900 * wind) * (0.5 + hash(i + 0.4))) % (W + 40)) + W + 40) % (W + 40)) - 20;
          return <circle key={i} cx={x} cy={y} r={2 + 3 * hash(i + 0.5)} fill="#FFF" opacity={0.8} />;
        })}
        {/* "!" when the trunk taps him */}
        {exclam && (
          <g transform={`translate(${dsx + 10 * s} ${Gy + (jumpY - 1180) * s}) scale(${pick(fmt, 1, 1.1) * (0.6 + 0.4 * spring(t, EV.jump, 4, 0.4))})`}>
            <path d="M-12 -110 L 14 -110 L 6 -20 L -6 -20 Z" fill={RED} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
            <circle cx={0} cy={6} r={12} fill={RED} stroke={INK} strokeWidth={5} />
            <path d="M-60 -90 l -30 -20 M 60 -90 l 30 -20 M -70 -40 l -38 0 M 70 -40 l 38 0" stroke={INK} strokeWidth={6} strokeLinecap="round" />
          </g>
        )}
      </svg>
      {/* ---- annotations */}
      <Checklist t={t} fmt={fmt} W={W} H={H} />
      <Note t={t} t0={EV.grassland} t1={16.1} x={pick(fmt, W * 0.16, W * 0.62)} y={pick(fmt, H * 0.5, H * 0.9)} text="GRASSLAND" size={66 * sz} rot={-3} W={W} H={H} arrow={[pick(fmt, W * 0.12, W * 0.8), pick(fmt, H * 0.66, H * 0.82)]} seed={41} />
      <Note t={t} t0={WD.herds + 0.1} t1={EV.daveStop} x={pick(fmt, W * 0.26, W * 0.42)} y={pick(fmt, H * 0.2, H * 0.3)} text="GRAZING HERDS" size={60 * sz} rot={2} W={W} H={H} arrow={[pick(fmt, W * 0.13, W * 0.14), pick(fmt, H * 0.46, H * 0.47)]} seed={42} color={INK} />
      <Stamp t={t} t0={EV.stamp} t1={EV.phoneUp + 0.3} x={pick(fmt, W * 0.6, W * 0.5)} y={pick(fmt, H * 0.15, H * 0.15)} text={'MAMMOTHS\nINCLUDED'} size={70 * sz} rot={-6} seed={51} card />
      <Inset t={t} x={insetX} y={insetY} r={pick(fmt, 150, 165)} />
      <Polaroid t={t} fmt={fmt} W={W} H={H} />
      {/* camera flash */}
      {t > EV.flash && t < EV.flash + 0.35 && <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, background: '#FFFDF5', opacity: 0.85 * (1 - prog(t, EV.flash, EV.flash + 0.35)) ** 1.5}} />}
    </div>
  );
};

const Checklist: React.FC<{t: number; fmt: Fmt; W: number; H: number}> = ({t, fmt, W, H}) => {
  const t0 = EV.listIn;
  const t1 = EV.grassland + 0.9;
  if (t < t0 || t > t1 + 0.3) return null;
  const sz = pick(fmt, 1, 1.15);
  const w = 330 * sz;
  const h = 250 * sz;
  const x = pick(fmt, 70, (W - w) / 2 - 150);
  const y = pick(fmt, 60, H * 0.1);
  const pIn = spring(t, t0, 2.6, 0.55);
  const out = clamp(1 - prog(t, t1, t1 + 0.25));
  const items: [string, number][] = [
    ['COLD', EV.cold],
    ['DRY', EV.dry],
    ['WINDY', EV.windy],
  ];
  const b = boil(t, 77, 0.8);
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, opacity: clamp(pIn * 3) * out, transform: `rotate(-2.5deg) translateY(${(1 - pIn) * -40}px)`, filter: 'drop-shadow(4px 6px 5px rgba(50,35,20,0.35))'}}>
      <svg width={w} height={h} style={{position: 'absolute', overflow: 'visible'}}>
        <polygon points={tornRect(w, h, 61, 3, 12)} fill={PAPER} />
        {[0, 1, 2].map((i) => (
          <line key={i} x1={20 * sz} x2={w - 20 * sz} y1={(78 + i * 66) * sz} y2={(78 + i * 66) * sz} stroke="#B8CCD8" strokeWidth={2} />
        ))}
        <rect x={w / 2 - 60 * sz} y={-16 * sz} width={120 * sz} height={34 * sz} fill={TAPE} transform={`rotate(4 ${w / 2} 0)`} />
        {items.map(([, te], i) => {
          const p = ease.out3(clamp((t - te - 0.15) / 0.25));
          const cy = (52 + i * 66) * sz;
          const cxx = w - 70 * sz;
          return p > 0 ? (
            <path
              key={i}
              d={`M${cxx - 22 * sz} ${cy} L ${cxx - 4 * sz} ${cy + 20 * sz} L ${cxx + 34 * sz} ${cy - 26 * sz}`}
              pathLength={1}
              strokeDasharray={`${p} 2`}
              fill="none"
              stroke={RED}
              strokeWidth={9 * sz}
              strokeLinecap="round"
              strokeLinejoin="round"
              transform={`translate(${b.x} ${b.y})`}
            />
          ) : null;
        })}
      </svg>
      {items.map(([label, te], i) => {
        const n = Math.floor(clamp((t - te + 0.1) / 0.05, 0, label.length));
        return (
          <div key={i} style={{position: 'absolute', left: 30 * sz, top: (24 + i * 66) * sz, fontFamily: 'Typewriter', fontSize: 46 * sz, color: INK, whiteSpace: 'pre'}}>
            <span>{label.slice(0, n)}</span>
            <span style={{opacity: 0}}>{label.slice(n)}</span>
          </div>
        );
      })}
    </div>
  );
};

// reaction close-up: torn paper circle with the model-sheet expression, terrified -> proud
const Inset: React.FC<{t: number; x: number; y: number; r: number}> = ({t, x, y, r}) => {
  const t0 = EV.insetIn;
  const t1 = EV.photoIn + 0.25;
  if (t < t0 || t > t1 + 0.25) return null;
  const pIn = spring(t, t0, 3.0, 0.45);
  const out = clamp(1 - prog(t, t1, t1 + 0.22));
  const proud = t > EV.phoneUp - 0.05;
  const shake = proud ? 0 : 5 * Math.sin(t * 2 * Math.PI * 9);
  const pop = proud ? 1 + 0.12 * Math.exp(-(t - EV.phoneUp) * 8) : 1;
  const src = proud ? 'dave/head_proud.png' : 'dave/head_terrified.png';
  const pts = Array.from({length: 36})
    .map((_, i) => {
      const a = (i / 36) * Math.PI * 2;
      const rr = r * (1 + (hash(i * 3.3) - 0.5) * 0.06);
      return `${(r + Math.cos(a) * rr).toFixed(1)},${(r + Math.sin(a) * rr).toFixed(1)}`;
    })
    .join(' ');
  return (
    <div
      style={{
        position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, opacity: out,
        transform: `translate(${shake}px, 0) scale(${pIn * pop * (0.8 + 0.2 * out)}) rotate(${-4 + 3 * Math.sin(t)}deg)`,
        filter: 'drop-shadow(5px 8px 6px rgba(50,35,20,0.4))',
      }}
    >
      <svg width={2 * r} height={2 * r} style={{position: 'absolute', overflow: 'visible'}}>
        <defs>
          <clipPath id="insetclip">
            <polygon points={pts} />
          </clipPath>
        </defs>
        <polygon points={pts} fill="#F2E3C4" stroke="#FFFFFF" strokeWidth={14} />
        <g clipPath="url(#insetclip)">
          <rect x={0} y={0} width={2 * r} height={2 * r} fill={proud ? '#F6D58A' : '#C9DCE6'} />
          {Array.from({length: 14}).map((_, i) => {
            const a = (i / 14) * Math.PI * 2 + t * 0.5;
            return <path key={i} d={`M${r} ${r} L ${r + Math.cos(a) * r * 1.5} ${r + Math.sin(a) * r * 1.5} L ${r + Math.cos(a + 0.18) * r * 1.5} ${r + Math.sin(a + 0.18) * r * 1.5} Z`} fill="#FFFFFF" opacity={0.35} />;
          })}
        </g>
        <polygon points={pts} fill="none" stroke={INK} strokeWidth={5} />
      </svg>
      <div style={{position: 'absolute', left: 0, top: 0, width: 2 * r, height: 2 * r, clipPath: `polygon(${pts.split(' ').map((p) => p.split(',').map((v) => v + 'px').join(' ')).join(',')})`}}>
        <Img src={staticFile(src)} style={{position: 'absolute', left: r * 0.05, top: r * 0.12, width: r * 1.9, height: (r * 1.9 * 500) / 352}} />
      </div>
    </div>
  );
};

// the photo Dave just took: polaroid taped on the page
const Polaroid: React.FC<{t: number; fmt: Fmt; W: number; H: number}> = ({t, fmt, W, H}) => {
  const t0 = EV.photoIn;
  if (t < t0) return null;
  const sz = pick(fmt, 1, 1.1);
  const w = 330 * sz;
  const h = 400 * sz;
  const pIn = ease.backOut(clamp((t - t0) / 0.4));
  const x = pick(fmt, W - w - 90, W - w - 70);
  const y = pick(fmt, 70, H * 0.08);
  const dev = clamp((t - t0 - 0.1) / 1.0); // photo "develops"
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: w, height: h,
        transform: `translate(${(1 - pIn) * 300}px, ${(1 - pIn) * -260}px) rotate(${lerp(25, 5, pIn)}deg)`,
        filter: 'drop-shadow(6px 9px 7px rgba(50,35,20,0.4))',
      }}
    >
      <svg width={w} height={h} style={{position: 'absolute', overflow: 'visible'}}>
        <rect x={0} y={0} width={w} height={h} fill="#FBF8F1" stroke="#D9D0BE" strokeWidth={2} />
        <rect x={22 * sz} y={22 * sz} width={w - 44 * sz} height={w - 44 * sz} fill="#CFE0E6" />
        <g clipPath="url(#polclip)">
          <defs>
            <clipPath id="polclip">
              <rect x={22 * sz} y={22 * sz} width={w - 44 * sz} height={w - 44 * sz} />
            </clipPath>
          </defs>
          <rect x={22 * sz} y={(22 + 200) * sz} width={w - 44 * sz} height={120 * sz} fill="#E4CB86" />
          <g transform={`translate(${w * 0.95} ${h * 0.9}) scale(${0.2 * sz})`}>
            <Mammoth d={0} liftK={0} blink trunkRot={10} />
          </g>
          <rect x={22 * sz} y={22 * sz} width={w - 44 * sz} height={w - 44 * sz} fill="#2B2420" opacity={0.9 * (1 - dev)} />
        </g>
        <rect x={w / 2 - 55 * sz} y={-14 * sz} width={110 * sz} height={32 * sz} fill={TAPE} transform={`rotate(-5 ${w / 2} 0)`} />
      </svg>
      <div style={{position: 'absolute', left: 0, top: w - 10 * sz, width: w, textAlign: 'center', fontFamily: 'Marker', fontSize: 27 * sz, color: INK, lineHeight: 1.05, opacity: clamp((t - t0 - 0.5) / 0.3)}}>
        NO SIGNAL.
        <br />
        GREAT SHOT.
      </div>
    </div>
  );
};
export {kick};
