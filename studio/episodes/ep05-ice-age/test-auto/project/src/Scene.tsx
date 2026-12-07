// EP05 test-auto: Dave (AI puppet kit) walks the Ice Age steppe, meets a mammoth (AI kit), talks (lip sync), flees.
// World units = pixels of the 16:9 AI background plate. Camera, characters and text are pure functions of t.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import cues from './cues.json';
import plan from './steps.json';
import {useAssets} from './assets';
import {clamp, ease, hash, kf, kick, noise, prog, spring, Fmt, pick} from './lib';
import {DaveRig, hipX} from './Dave';
import {Mammoth, bodyU} from './Mammoth';
import {Grain, Note, Stamp, TypeSlip, INK, RED} from './Ui';

const EV = cues.ev as Record<string, number>;
const WD = cues.words as Record<string, number>;
const DV = cues.dave;
const MC = cues.mam;
const W1 = (plan as any).segments.find((s: any) => s.id === 'w1');
const W2 = (plan as any).segments.find((s: any) => s.id === 'w2');
const W1B = (plan as any).segments.find((s: any) => s.id === 'w1b');
const XEND1 = DV.x0 + DV.scale * hipX('w1', W1.t1);
const XEND1B = XEND1 + DV.scale * hipX('w1b', W1B.t1);

// Dave's world state at time t
export const daveAt = (t: number) => {
  if (t < W1B.t0) return {x: DV.x0 + DV.scale * hipX('w1', t), seg: 'w1', dir: 1};
  if (t < W2.t0) return {x: XEND1 + DV.scale * hipX('w1b', t), seg: 'w1b', dir: t < EV.turn ? 1 : -1};
  return {x: XEND1B - DV.scale * hipX('w2', t), seg: 'w2', dir: -1};
};
const mamX = (t: number) => MC.x0 + MC.scale * bodyU(t);

// camera: centre (world) and zoom (screen px per world px)
const PW = 2048, PH = 1152;
const clampCam = (c: {cx: number; cy: number; z: number}, W: number, H: number) => {
  const hw = W / 2 / c.z, hh = H / 2 / c.z;
  const cx = Math.min(PW - hw + 40, Math.max(hw - 40, c.cx));
  return {...c, cx};
};
const camera = (t: number, fmt: Fmt, H: number) => clampCam(camera0(t, fmt, H), fmt === '16x9' ? 1920 : 1080, H);
const camera0 = (t: number, fmt: Fmt, H: number) => {
  const d = daveAt(t).x;
  if (fmt === '16x9') {
    const z = kf(t, [[0, 1.75], [2.2, 1.08], [9.0, 1.08], [11.2, 0.98], [12.2, 0.98], [13.4, 1.18], [16.4, 1.22], [16.75, 1.05], [18.6, 1.05], [20.2, 1.32], [21.5, 1.36]]);
    const follow = d + 260;
    const cx = t < 9 ? follow : kf(t, [[9, follow], [11.2, 1400], [13.4, 1330], [16.4, 1330], [16.75, 1400], [18.6, 1400], [20.2, 1600], [21.5, 1620]]);
    const gy = kf(t, [[0, 0.7], [2.2, 0.8], [21.5, 0.8]]);
    return {cx, cy: DV.y - (gy - 0.5) * (H / z), z};
  }
  const z = kf(t, [[0, 2.3], [2.2, 1.45], [9.0, 1.45], [11.2, 0.95], [12.2, 0.95], [13.4, 0.99], [16.4, 1.0], [16.75, 0.95], [18.6, 0.95], [20.2, 1.35], [21.5, 1.4]]);
  const follow = d + 120;
  const cx = t < 9 ? follow : kf(t, [[9, follow], [11.2, 1450], [13.4, 1440], [16.4, 1440], [16.75, 1470], [18.6, 1470], [20.2, 1640], [21.5, 1650]]);
  return {cx, cy: DV.y - 0.2 * (H / z), z};
};

// background plate in world space, tiled (each file is [plate | mirrored plate], so tiles join seamlessly)
const Plate: React.FC<{fmt: Fmt; left: number; right: number}> = () => {
  const tiles = [];
  for (const kx of [-1, 0, 1])
    tiles.push(<Img key={kx} src={staticFile('bg/plate_ext.jpg')} style={{position: 'absolute', left: kx * PW, top: -700, width: PW, height: PH + 1400, transform: `scaleX(${kx ? -1 : 1})`}} />);
  return <>{tiles}</>;
};

// snow puffs where each foot lands
const Puffs: React.FC<{t: number}> = ({t}) => {
  const out: React.ReactNode[] = [];
  const add = (seg: any, base: (x: number) => number, big: number) =>
    seg.steps.forEach((s: any, i: number) => {
      const a = t - s.td;
      if (a < 0 || a > 0.5) return;
      const x = base(s.x1);
      for (let j = 0; j < 5; j++) {
        const dx = (hash(i * 9 + j) - 0.5) * 50 * big + (j - 2) * 6;
        const r = (5 + 8 * hash(i * 3 + j)) * big * (0.6 + a * 2);
        out.push(<circle key={seg.id + i + '-' + j} cx={x + dx * (0.5 + a * 2)} cy={DV.y + 2 - a * 40 * hash(j + i) * big} r={r} fill="#FFFFFF" opacity={0.85 * (1 - a / 0.5)} />);
      }
    });
  add(W1, (x) => DV.x0 + DV.scale * x + 20, 1);
  add(W1B, (x) => XEND1 + DV.scale * x + 20, 1);
  add(W2, (x) => XEND1B - DV.scale * x - 20, 1.4);
  return <>{out}</>;
};

// screen-space snow at 3 depths, pushed by the wind (gust at EV.gust)
const Snow: React.FC<{t: number; W: number; H: number; cam: number; z: number}> = ({t, W, H, cam, z}) => {
  const flakes = [];
  const gust = 1 + 3 * Math.exp(-(((t - EV.gust - 0.3) / 0.5) ** 2));
  for (let i = 0; i < 110; i++) {
    const depth = i % 3 === 0 ? 1.6 : i % 3 === 1 ? 1.0 : 0.5;
    const sp = (60 + 80 * hash(i)) * depth;
    const wx = hash(i * 7.1) * (W + 200) - (t * sp * 1.6 * gust + cam * z * depth * 0.6) ;
    const x = ((wx % (W + 200)) + W + 200) % (W + 200) - 100;
    const y = ((hash(i * 3.3) * (H + 100) + t * sp) % (H + 100)) - 50 + 10 * noise(t + i, i);
    const r = (1.5 + 2.5 * hash(i * 1.7)) * depth * (H / 1080);
    flakes.push(<circle key={i} cx={x} cy={y} r={r} fill="#FFFFFF" opacity={depth > 1.2 ? 0.75 : 0.9} style={{filter: depth > 1.2 ? 'blur(1.5px)' : undefined}} />);
  }
  return <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>{flakes}</svg>;
};

// speech bubble anchored at (x, y) screen = tail tip
const Bubble: React.FC<{t: number; t0: number; t1: number; x: number; y: number; parts: [number, string][]; size: number; shake?: number; maxW: number; W: number}> = ({t, t0, t1, x, y, parts, size, shake = 0, maxW, W}) => {
  if (t < t0 || t > t1 + 0.25) return null;
  const pin = spring(t, t0, 3, 0.5);
  const out = clamp(1 - prog(t, t1, t1 + 0.2));
  const sx = shake * noise(t * 30, 1) * 6, sy = shake * noise(t * 30, 2) * 6;
  const text = parts.filter(([tt]) => t >= tt).map(([, s]) => s).join(' ');
  const full = parts.map(([, s]) => s).join(' ');
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(${sx}px, ${sy}px) scale(${pin * out})`, transformOrigin: '0 0'}}>
      <div style={{position: 'absolute', left: Math.min(W - 30 - maxW - x, Math.max(30 - x, -40)), bottom: 26, width: maxW, background: '#FFFDF6', border: `5px solid ${INK}`, borderRadius: 38, padding: `${size * 0.35}px ${size * 0.55}px`,
        fontFamily: 'Luckiest', fontSize: size, color: INK, lineHeight: 1.1, boxShadow: '4px 6px 0 rgba(58,42,30,0.25)'}}>
        <span>{text}</span><span style={{opacity: 0}}>{full.slice(text.length)}</span>
      </div>
      <svg width={60} height={40} style={{position: 'absolute', left: 0, top: -32, overflow: 'visible'}}>
        <path d="M6 0 L 0 34 L 34 4" fill="#FFFDF6" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        <rect x={4} y={-6} width={34} height={8} fill="#FFFDF6" />
      </svg>
    </div>
  );
};

const Check: React.FC<{t: number; x: number; y: number; size: number}> = ({t, x, y, size}) => {
  if (t < EV.listIn || t > EV.listOut + 0.3) return null;
  const pin = spring(t, EV.listIn, 2.6, 0.55), out = clamp(1 - prog(t, EV.listOut, EV.listOut + 0.25));
  const items: [string, number][] = [['COLD', WD.cold], ['DRY', WD.dry], ['WINDY', WD.windy]];
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `rotate(2deg) scale(${pin * out})`, transformOrigin: '50% 0', background: '#F6EEDD', padding: `${size * 0.4}px ${size * 0.7}px`,
      boxShadow: '3px 5px 6px rgba(50,35,20,0.35)', fontFamily: 'Typewriter', fontSize: size, color: INK, lineHeight: 1.35}}>
      {items.map(([s, tt], i) => (
        <div key={i} style={{display: 'flex', alignItems: 'center', gap: size * 0.4}}>
          <span style={{display: 'inline-block', width: size * 0.8, height: size * 0.8, border: `3px solid ${INK}`, position: 'relative'}}>
            {t > tt && <span style={{position: 'absolute', left: -size * 0.05, top: -size * 0.55, fontFamily: 'Marker', color: RED, fontSize: size * 1.25, transform: `scale(${spring(t, tt, 4, 0.4)})`}}>✓</span>}
          </span>
          <span>{s}</span>
        </div>
      ))}
    </div>
  );
};

export const AutoScene: React.FC<{fmt: Fmt}> = ({fmt}) => {
  useAssets();
  const f = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const t = f / fps;
  const cam = camera(t, fmt, H);
  const shake = 14 * kick(t, EV.trumpet, 6, 4) + 6 * kick(t, EV.stamp, 9, 7) + 5 * kick(t, EV.land, 8, 7);
  const sx = shake * noise(t * 40, 5), sy = shake * noise(t * 40, 6);
  const toS = (wx: number, wy: number): [number, number] => [(wx - cam.cx) * cam.z + W / 2 + sx, (wy - cam.cy) * cam.z + H / 2 + sy];
  const left = cam.cx - W / 2 / cam.z - 50, right = cam.cx + W / 2 / cam.z + 50;
  const dv = daveAt(t);
  const scared = t >= EV.scared;
  // jump: anticipation crouch, air, squash on landing
  const jp = prog(t, EV.jump, EV.land);
  const lift = t >= EV.jump && t < EV.land ? 520 * Math.sin(Math.PI * jp) : 0;
  const squash = clamp(0.8 * (prog(t, EV.scared, EV.jump) - prog(t, EV.jump, EV.jump + 0.05))) + 0.9 * Math.max(0, kick(t, EV.land, 4, 9));
  const turn = t < EV.turn ? 1 : t < EV.turn + 0.12 ? Math.cos(Math.PI * prog(t, EV.turn, EV.turn + 0.12)) * -1 : -1;
  const dirSc = t < EV.turn ? 1 : turn === 0 ? 0.05 : turn;
  const shiver = clamp(prog(t, EV.gust, EV.gust + 0.3) - prog(t, EV.gust + 1.2, EV.gust + 1.6)) + (t > EV.land && t < W2.t0 ? 1 : 0);
  const look = t > EV.look && t < EV.scared ? kf(t, [[EV.look, 0], [EV.look + 0.3, -6]]) : 0;
  const trumpet = prog(t, EV.trumpet - 0.15, EV.trumpet + 0.2) - prog(t, EV.trumpet + 1.4, EV.trumpet + 2.0);
  const dvS = toS(dv.x, DV.y);
  const mS = toS(mamX(t), MC.y);
  const headS = toS(dv.x + 40, DV.y - 430);
  const fs = pick(fmt, 1, 1.25);
  const world = {position: 'absolute' as const, left: 0, top: 0, transformOrigin: '0 0', transform: `translate(${W / 2 + sx}px, ${H / 2 + sy}px) scale(${cam.z}) translate(${-cam.cx}px, ${-cam.cy}px)`};
  return (
    <AbsoluteFill style={{background: '#CFE0EA', overflow: 'hidden'}}>
      <div style={world}>
        <Plate fmt={fmt} left={left} right={right} />
        {/* contact shadows */}
        <svg width={1} height={1} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
          <ellipse cx={dv.x} cy={DV.y + 4} rx={95 * (1 - 0.4 * clamp(lift / 520))} ry={14} fill="rgba(40,60,90,0.22)" />
          <ellipse cx={mamX(t) - 40} cy={MC.y + 6} rx={300} ry={26} fill="rgba(40,60,90,0.22)" />
        </svg>
        <div style={{position: 'absolute', left: 0, top: 0, transform: `translate(${MC.x0}px, ${MC.y}px) scale(${MC.scale})`, transformOrigin: '0 0'}}>
          <Mammoth t={t} trumpet={trumpet} look={t > EV.camHold ? 4 * Math.sin((t - EV.camHold) * 3) : 0} />
        </div>
        <svg width={1} height={1} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
          <Puffs t={t} />
        </svg>
        <div style={{position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', transform: `translate(${dv.x}px, ${DV.y}px) scale(${DV.scale * dirSc}, ${DV.scale})`}}>
          <DaveRig seg={dv.seg} t={t} face={scared ? 'scared' : 'calm'} lift={lift} squash={squash} look={look} shiver={shiver} />
        </div>
      </div>
      <Snow t={t} W={W} H={H} cam={cam.cx} z={cam.z} />
      {/* ---- paper UI ---- */}
      <TypeSlip t={t} t0={EV.title} t1={EV.titleOut} x={pick(fmt, 360, 540)} y={pick(fmt, 120, 230)} text="20,000 YEARS AGO" size={44 * fs} rot={-3} />
      <Note t={t} t0={EV.patchNote} t1={EV.steppeNote + 1.6} x={pick(fmt, 1340, 640)} y={pick(fmt, 200, 420)} text={'EASTERN EUROPE:\nFROZEN STEPPE'} size={50 * fs} rot={-4} W={W} H={H}
        arrow={[toS(dv.x + 200, DV.y + 10)[0], toS(dv.x + 200, DV.y + 10)[1]]} />
      <Check t={t} x={pick(fmt, 1480, 640)} y={pick(fmt, 180, 330)} size={44 * fs} />
      <Note t={t} t0={EV.herdNote} t1={EV.mamStop + 0.4} x={pick(fmt, 1250, 560)} y={pick(fmt, 200, 380)} text="GRAZING HERDS" size={54 * fs} rot={3} W={W} H={H}
        arrow={[toS(mamX(t) - 60, MC.y - 430)[0], toS(mamX(t) - 60, MC.y - 430)[1]]} />
      <Bubble t={t} t0={EV.bubble1} t1={EV.bubble1Out} x={headS[0] + pick(fmt, 30, 10)} y={headS[1] - pick(fmt, 60, 50)} size={46 * fs} maxW={pick(fmt, 470, 520)} W={W}
        parts={[[WD.okay, 'OKAY.'], [WD.big, 'BIG HAIRY ELEPHANT.'], [WD.totally, 'TOTALLY FINE.']]} />
      <Stamp t={t} t0={EV.stamp} t1={EV.trumpet + 0.15} x={pick(fmt, W / 2, W / 2)} y={pick(fmt, 190, 360)} text="MAMMOTHS INCLUDED" size={68 * fs * pick(fmt, 1, 0.78)} rot={-6} card />
      <Bubble t={t} t0={EV.bubble2} t1={EV.bubble2Out} x={headS[0] + pick(fmt, -60, -20)} y={headS[1] - pick(fmt, 90, 80)} size={58 * fs} shake={1} maxW={pick(fmt, 540, 600)} W={W}
        parts={[[WD.nope1, 'NOPE.'], [WD.nope2, 'NOPE,'], [WD.nope3, 'NOPE,'], [WD.nope4, 'NOPE!']]} />
      {t > EV.scared && t < EV.land + 0.2 && (
        <div style={{position: 'absolute', left: headS[0] + 60 * cam.z, top: headS[1] - 40 * cam.z - lift * cam.z * DV.scale, fontFamily: 'Luckiest', fontSize: 120 * fs, color: RED,
          transform: `scale(${spring(t, EV.scared, 4, 0.35)})`, textShadow: '4px 4px 0 #3A2A1E'}}>!</div>
      )}
      <TypeSlip t={t} t0={EV.endSlip} t1={EV.end} x={pick(fmt, 520, 540)} y={pick(fmt, 960, 1560)} text="TIME SURVIVED: 19 SECONDS" size={40 * fs * pick(fmt, 1, 0.85)} rot={2} seed={4} />
      <Grain t={t} W={W} H={H} Img={Img} src={(k: number) => staticFile(`tex/grain${k}.png`)} />
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 62%, rgba(30,40,60,0.22) 100%)'}} />
    </AbsoluteFill>
  );
};
