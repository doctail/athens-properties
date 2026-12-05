import React from 'react';
import {Img, staticFile} from 'remotion';
import geo from './map.json';
import cues from './cues.json';
import {clamp, ease, hash, kf, lerp, prog, pick, Fmt, boil} from './lib';
import {SEG, walkPose, uAt} from './rig';
import {DaveSide} from './Dave';
import {DrawPath, INK, Note, RED, Stamp, TypeSlip} from './Ui';

const G = geo as any;
const EV = cues.ev as Record<string, number>;
const W1 = SEG.w1;
export const SM = 100 / 1022; // map px per Dave unit (Dave ~2 degrees of latitude tall: a giant on the map)
const U0 = uAt(W1, 0);
const LAND = (G.land as string[]).join(' ');
const ICE = G.ice as string[];
const [R0, R1] = G.route as number[][];
export const daveMap = (t: number) => {
  const u = uAt(W1, t);
  return [R0[0] + (u - U0) * SM, R0[1]];
};
const LBL = G.labels as Record<string, number[]>;

type Cam = {cx: number; cy: number; z: number};
// camera that keeps Dave's feet at screen fraction (fx, fy) with zoom z
const follow = (t: number, z: number, fx: number, fy: number, W: number, H: number): Cam => {
  const [x, y] = daveMap(t);
  return {cx: x + (0.5 - fx) * (W / z), cy: y + (0.5 - fy) * (H / z), z};
};
// zoom-aware blend between two cameras (centre moves at a rate matched to the zoom: no swoop)
const blend = (a: Cam, b: Cam, x: number): Cam => {
  const e = ease.inOut(x);
  const z = Math.exp(lerp(Math.log(a.z), Math.log(b.z), e));
  const w = Math.abs(1 / b.z - 1 / a.z) < 1e-9 ? e : (1 / z - 1 / a.z) / (1 / b.z - 1 / a.z);
  return {cx: lerp(a.cx, b.cx, w), cy: lerp(a.cy, b.cy, w), z};
};

export const mapCam = (t: number, fmt: Fmt, W: number, H: number): Cam => {
  const fx = pick(fmt, 0.4, 0.42);
  const fy = pick(fmt, 0.62, 0.6);
  const zA = pick(fmt, 3.4, 3.2);
  const zB = pick(fmt, 2.2, 2.0);
  const zC = pick(fmt, 1.45, 1.25);
  const wide: Cam = pick(fmt, {cx: 3300, cy: 2500, z: kf(t, [[4.6, 0.26], [8.2, 0.275]])}, {cx: 3150, cy: 2900, z: kf(t, [[4.6, 0.175], [8.2, 0.185]])});
  const zD = pick(fmt, 2.6, 2.4);
  const sx = pick(fmt, 0.36, 0.3);
  const sy = pick(fmt, 0.8, 0.76);
  const zE = pick(fmt, 4.7, (1022 * 0.56) / 100); // Dave 470 px (16:9) / 520 px (9:16) tall = steppe framing
  if (t < 1.2) return follow(t, Math.exp(lerp(Math.log(zA), Math.log(zB), ease.out3(t / 1.2))), fx, fy - 0.0, W, H);
  if (t < EV.pullOut) {
    const z = Math.exp(lerp(Math.log(zB), Math.log(zC), ease.inOut(prog(t, 1.2, EV.pullOut))));
    const c = follow(t, z, fx, fy + 0.1 * ease.inOut(prog(t, 1.2, 3.2)), W, H);
    return c;
  }
  if (t < 5.0) return blend(follow(t, zC, fx, fy + 0.1, W, H), wide, prog(t, EV.pullOut, 5.0));
  if (t < EV.pushIn) return wide;
  if (t < 9.6) return blend(wide, follow(t, zD, fx, fy, W, H), prog(t, EV.pushIn, 9.6));
  if (t < EV.dive) return follow(t, zD, lerp(fx, sx, ease.inOut(prog(t, 9.6, EV.dive))), lerp(fy, sy, ease.inOut(prog(t, 9.6, EV.dive))), W, H);
  const z = Math.exp(lerp(Math.log(zD), Math.log(zE), ease.in3(prog(t, EV.dive, EV.cut))));
  return follow(t, z, sx, sy, W, H);
};

export const MapShot: React.FC<{t: number; fmt: Fmt; W: number; H: number}> = ({t, fmt, W, H}) => {
  const cam = mapCam(t, fmt, W, H);
  const {z} = cam;
  const vx = cam.cx - W / 2 / z;
  const vy = cam.cy - H / 2 / z;
  const vw = W / z;
  const vh = H / z;
  const toS = (x: number, y: number) => [(x - vx) * z, (y - vy) * z];
  const [dx, dy] = daveMap(t);
  const [dsx, dsy] = toS(dx, dy);
  const pose = walkPose(W1, t);
  const px = 1 / z; // one screen px in map units
  // footprints: plants of the last 2.4 s
  const prints = W1.steps
    .filter((s) => s.td <= t && s.td > t - 2.4 && s.td >= -0.5)
    .map((s, i) => {
      const x = R0[0] + (s.x1 - U0) * SM;
      const a = clamp(1 - (t - s.td) / 2.4);
      const y = R0[1] + (s.foot === 1 ? -3 : 3);
      return (
        <g key={i} opacity={a * 0.55} transform={`translate(${x} ${y})`}>
          <ellipse cx={4} cy={0} rx={6.5} ry={2.6} fill={INK} />
          <ellipse cx={-5.5} cy={0} rx={3} ry={2.4} fill={INK} />
        </g>
      );
    });
  // route: drawn up to just ahead of Dave
  const reveal = clamp(dx + 160, R0[0], R1[0]);
  const hatchY = lerp(G.edge.reduce((m: number, p: number[]) => Math.min(m, p[1]), 1e9) - 100, 6200, ease.inOut(prog(t, EV.noIceHatch, EV.noIceHatch + 1.4)));
  const b = boil(t, 3, 0.8 / z);
  const S = (x: number, y: number) => toS(x, y);
  const lab = (k: string, ox = 0, oy = 0) => S(LBL[k][0] + ox, LBL[k][1] + oy);
  const sz = pick(fmt, 1, 1.15);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'hidden', background: '#9FB9C2'}}>
      <svg width={W} height={H} viewBox={`${vx} ${vy} ${vw} ${vh}`} style={{position: 'absolute', left: 0, top: 0}}>
        <defs>
          <pattern id="mpaper" patternUnits="userSpaceOnUse" width={512} height={512}>
            <image href={staticFile('tex/paper.png')} width={512} height={512} />
          </pattern>
          <pattern id="hatch" patternUnits="userSpaceOnUse" width={26} height={26} patternTransform="rotate(-35)">
            <line x1={0} y1={6} x2={26} y2={6} stroke="#B9822E" strokeWidth={5} strokeLinecap="round" />
          </pattern>
          <pattern id="icehatch" patternUnits="userSpaceOnUse" width={34} height={34} patternTransform="rotate(30)">
            <line x1={4} y1={8} x2={18} y2={8} stroke="#9CC2DA" strokeWidth={3.2} strokeLinecap="round" />
          </pattern>
          <path id="land" d={LAND} fillRule="evenodd" clipRule="evenodd" />
          <clipPath id="landclip">
            <use href="#land" />
          </clipPath>
          <mask id="noice">
            <rect x={-3000} y={-3000} width={13000} height={13000} fill="#000" />
            <rect x={-3000} y={-3000} width={13000} height={hatchY + 3000} fill="#fff" />
            {ICE.map((d, i) => (
              <path key={i} d={d} fill="#000" stroke="#000" strokeWidth={30} />
            ))}
          </mask>
          <filter id="torn" x="-2%" y="-2%" width="104%" height="104%">
            <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="4" />
            <feDisplacementMap in="SourceGraphic" scale="14" />
          </filter>
        </defs>
        {/* sea paper */}
        <rect x={-3000} y={-3000} width={13000} height={13000} fill="#A3BEC7" />
        {/* sea doodles: little hand-drawn waves */}
        {Array.from({length: 70}).map((_, i) => {
          const x = hash(i + 0.1) * 6400 - 100;
          const y = hash(i + 0.2) * 6100;
          return <path key={i} d={`M${x} ${y} q 12 -10 24 0 q 12 10 24 0`} fill="none" stroke="#7E9EAB" strokeWidth={4} strokeLinecap="round" opacity={0.8} />;
        })}
        {/* land: shadow, ink coast (stroke under fill = outer outline only), paper fill */}
        <use href="#land" fill="rgba(52,40,28,0.28)" transform={`translate(${7 * px} ${9 * px})`} />
        <use href="#land" fill="none" stroke={INK} strokeWidth={5.5 * px} strokeLinejoin="round" />
        <use href="#land" fill="#EADCBE" />
        {/* steppe colouring south of the ice (hatch wipes in on "no ice at all") */}
        <g clipPath="url(#landclip)" mask="url(#noice)">
          <rect x={-3000} y={-3000} width={13000} height={13000} fill="#E2C890" opacity={0.75} />
          <rect x={-3000} y={-3000} width={13000} height={13000} fill="url(#hatch)" opacity={0.55} />
        </g>
        {/* ice sheets: white torn paper */}
        <g filter="url(#torn)">
          {ICE.map((d, i) => (
            <path key={'s' + i} d={d} fill="rgba(40,60,80,0.25)" transform={`translate(${8 * px} ${10 * px})`} />
          ))}
          {ICE.map((d, i) => (
            <path key={'i' + i} d={d} fill="#F5F9FB" stroke="#6E9CBB" strokeWidth={3 * px} />
          ))}
          {ICE.map((d, i) => (
            <path key={'h' + i} d={d} fill="url(#icehatch)" />
          ))}
        </g>
        {/* ice edge traced in blue ink */}
        <g transform={`translate(${b.x} ${b.y})`}>
          <DrawPath t={t} t0={EV.iceTrace} dur={1.3} d={'M' + G.edge.map((p: number[]) => p.join(' ')).join(' L')} color="#2F6F9E" w={7 * px} t1={EV.pullOut + 0.6} />
        </g>
        {/* graticule, rivers and steppe grass doodles (the hand-made map layer) */}
        <g opacity={0.4} stroke="#4F6E7A" strokeWidth={1.6 * px} strokeDasharray={`${6 * px} ${6 * px}`}>
          {Array.from({length: 16}).map((_, i) => <line key={'lo' + i} x1={i * 400} y1={-200} x2={i * 400} y2={6400} />)}
          {Array.from({length: 13}).map((_, i) => <line key={'la' + i} x1={-200} y1={(i * 10 - 8) * 50} x2={6400} y2={(i * 10 - 8) * 50} />)}
        </g>
        {(G.rivers as number[][][]).map((r, i) => (
          <path key={'r' + i} d={'M' + r.map((q) => q.join(' ')).join(' L')} fill="none" stroke="#4E86A8" strokeWidth={Math.max(2.2 * px, 3.2)} strokeLinejoin="round" strokeLinecap="round" />
        ))}
        <g mask="url(#noice)" stroke={INK} strokeWidth={1.6} strokeLinecap="round" opacity={0.7}>
          {(G.tufts as number[][]).map(([x, y], i) => (
            <path key={'t' + i} d={`M${x - 4} ${y} l -2 -7 M ${x} ${y} l 0 -9 M ${x + 4} ${y} l 2 -7`} transform={`translate(${b.x * 0.5} ${b.y * 0.5})`} />
          ))}
        </g>
        {/* paper texture over everything on the map (world space) */}
        <rect x={-3000} y={-3000} width={13000} height={13000} fill="url(#mpaper)" style={{mixBlendMode: 'multiply'}} />
        {/* walking route: red dashes drawn ahead of Dave */}
        <path d={`M${R0[0]} ${R0[1] + 2} L ${reveal} ${R0[1] + 2}`} stroke={RED} strokeWidth={Math.max(3.2, 4 * px)} strokeDasharray={`${Math.max(10, 14 * px)} ${Math.max(8, 10 * px)}`} strokeLinecap="round" />
        {prints}
      </svg>
      {/* Dave walking on the map: a paper figure with a soft cast shadow */}
      <DaveSide pose={pose} x={dsx} y={dsy} s={SM * z} shadow="paper" />
      {/* labels (screen space) */}
      <TypeSlip t={t} t0={EV.title} t1={3.9} x={pick(fmt, 300, 300)} y={pick(fmt, 92, 250)} text="20,000 YEARS AGO" size={pick(fmt, 46, 48)} rot={-2.5} seed={11} />
      {(() => {
        const [ix, iy] = S(LBL.mez[0] - 2 * 40, 1250);
        return <TypeSlip t={t} t0={1.3} t1={EV.pullOut + 0.2} x={clamp(ix, 260, W - 260)} y={clamp(iy, pick(fmt, 230, 420), H)} text="ICE SHEET" size={42 * sz} rot={2} seed={12} color="#1F4E79" />;
      })()}
      {(() => {
        const [nx, ny] = [dsx + pick(fmt, 330, 120), dsy + pick(fmt, 150, 240)];
        return <Note t={t} t0={EV.noIceLabel} t1={EV.pullOut + 0.3} x={nx} y={ny} text="NO ICE" size={74 * sz} rot={-5} W={W} H={H} arrow={[nx - pick(fmt, 120, 60), ny - pick(fmt, 105, 120)]} />;
      })()}
      {(() => {
        const [ax, ay] = lab('africa');
        const [sx2, sy2] = lab('asia');
        return (
          <>
            <Stamp t={t} t0={EV.stampAfrica} t1={EV.pushIn + 0.2} x={ax} y={ay + 40 * sz} text={'NO ICE'} size={56 * sz} rot={-9} seed={21} />
            <Stamp t={t} t0={EV.stampAsia} t1={EV.pushIn + 0.2} x={sx2} y={sy2 + 30 * sz} text={'NO ICE'} size={56 * sz} rot={7} seed={22} />
            <TypeSlip t={t} t0={EV.labelsWide - 1.6} t1={EV.pushIn + 0.1} x={ax} y={ay - 60 * sz} text="AFRICA" size={36 * sz} rot={-1} seed={31} />
            <TypeSlip t={t} t0={EV.labelsWide - 0.8} t1={EV.pushIn + 0.1} x={sx2} y={sy2 - 70 * sz} text="ASIA" size={36 * sz} rot={2} seed={32} />
          </>
        );
      })()}
      {(() => {
        const [ex, ey] = lab('europe');
        return <TypeSlip t={t} t0={EV.labelsWide} t1={EV.pushIn + 0.1} x={ex} y={ey} text="EUROPE" size={34 * sz} rot={-2} seed={33} />;
      })()}
      <Note t={t} t0={5.15} t1={EV.pushIn - 0.1} x={dsx + pick(fmt, 150, 110)} y={dsy + pick(fmt, 95, 110)} text="DAVE" size={40 * sz} rot={-6} W={W} H={H} arrow={[dsx + 12, dsy + 12]} seed={14} />
      {/* Dave's patch: red ring scribbled around him + note */}
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <DrawPath
          t={t}
          t0={EV.patchCircle}
          dur={0.55}
          t1={EV.dive - 0.05}
          seed={9}
          color={RED}
          w={8}
          d={(() => {
            const r = 100 * z * 0.75;
            const cx = dsx + 6 * z;
            const cy = dsy - 52 * z;
            let s = '';
            for (let i = 0; i <= 44; i++) {
              const a = -2.2 + (i / 40) * Math.PI * 2;
              const rr = r * (1 + 0.06 * Math.sin(i * 1.7)) * (1 + i * 0.002);
              s += (i ? ' L' : 'M') + `${(cx + Math.cos(a) * rr * 1.18).toFixed(1)} ${(cy + Math.sin(a) * rr).toFixed(1)}`;
            }
            return s;
          })()}
        />
      </svg>
      <Note
        t={t}
        t0={EV.patchLabel}
        t1={EV.dive - 0.05}
        x={dsx + pick(fmt, 470, 250)}
        y={dsy - pick(fmt, 330, 420)}
        text={"DAVE'S PATCH"}
        size={68 * sz}
        rot={-4}
        W={W}
        H={H}
        arrow={[dsx + pick(fmt, 160, 120), dsy - pick(fmt, 200, 260)]}
      />
    </div>
  );
};
