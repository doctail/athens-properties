import React from 'react';
import {COL, clamp, prog, ease, spring, kick, boil, hash, lerp, Fmt, pick} from './lib';

export const DISPLAY = 'Luckiest';
export const HAND = 'Marker';

// a path that draws itself (stroke-dash), with hand-drawn "boil"
export const Draw: React.FC<{d: string; p: number; t: number; seed: number; w?: number; color?: string; fill?: string; fillOp?: number; dash?: string}> = ({
  d, p, t, seed, w = 6, color = COL.ink, fill = 'none', fillOp = 0, dash,
}) => {
  if (p <= 0) return null;
  const b = boil(t, seed, 1.2);
  return (
    <g transform={`translate(${b.x} ${b.y})`}>
      {fill !== 'none' && fillOp > 0 ? <path d={d} fill={fill} opacity={fillOp} /> : null}
      <path
        d={d}
        pathLength={1}
        fill="none"
        stroke={color}
        strokeWidth={w}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray={dash ?? '1 1'}
        strokeDashoffset={dash ? 0 : 1 - clamp(p)}
        style={dash ? {clipPath: `inset(0 ${100 - clamp(p) * 100}% 0 0)`} : undefined}
      />
    </g>
  );
};

// handwritten text revealed left-to-right like it is being written
export const Hand: React.FC<{text: string; p: number; size: number; color?: string; style?: React.CSSProperties; t: number; seed: number}> = ({
  text, p, size, color = COL.ink, style, t, seed,
}) => {
  if (p <= 0) return null;
  const b = boil(t, seed, 0.9);
  return (
    <div
      style={{
        fontFamily: HAND, fontSize: size, color, whiteSpace: 'nowrap', lineHeight: 1.05,
        clipPath: `inset(-20% ${100 - clamp(p) * 100}% -20% -5%)`,
        transform: `translate(${b.x}px, ${b.y}px) rotate(${b.r}deg)`, ...style,
      }}
    >
      {text}
    </div>
  );
};

// counter: fixed-width digits (no width jitter), the number itself is the motion
export const Odometer: React.FC<{value: number; size: number; color: string; stroke?: string; digits?: number}> = ({value, size, color, stroke = COL.ink}) => {
  const str = Math.floor(Math.max(0, value)).toLocaleString('en-US');
  return (
    <div style={{whiteSpace: 'nowrap', height: size * 1.1, lineHeight: `${size * 1.15}px`}}>
      {str.split('').map((ch, i) => (
        <span key={i} style={{display: 'inline-block', width: ch === ',' ? size * 0.28 : size * 0.64, textAlign: 'center', fontFamily: DISPLAY, fontSize: size, color, WebkitTextStroke: `${size * 0.07}px ${stroke}`, paintOrder: 'stroke fill'}}>
          {ch}
        </span>
      ))}
    </div>
  );
};

const Tape: React.FC<{x: number; w: number; rot: number}> = ({x, w, rot}) => (
  <div style={{position: 'absolute', left: x, top: -22, width: w, height: 44, background: 'rgba(240,226,180,0.85)', transform: `rotate(${rot}deg)`, boxShadow: '0 2px 4px rgba(0,0,0,0.15)'}} />
);

// ---- SHOT 1: cross-section card + FEET OF ICE counter -------------------------------------------
export const IceCard: React.FC<{t: number; fmt: Fmt; ev: any}> = ({t, fmt, ev}) => {
  const W = 820;
  const H = 520;
  const scale = pick(fmt, 0.9, 1.18);
  const left = pick(fmt, 50, 58);
  const top = pick(fmt, 46, 200);
  const inP = spring(t, ev.cardIn - 0.6, 2.6, 0.5);
  const out = ease.in3(prog(t, 4.45, 4.77));
  const shake = kick(t, ev.slam, 9, 7) * 14;
  const pow = 1.6;
  const cp = clamp((t - ev.counterStart) / (ev.counterEnd - ev.counterStart));
  const val = t >= ev.counterEnd ? 10000 : 10000 * cp ** pow;
  const slamS = 1 + 0.35 * kick(t, ev.slam, 3, 5) * (t > ev.slam ? 1 : 0);
  const done = t >= ev.slam;
  const ground = 'M40 430 C 200 426, 420 434, 780 428';
  const sheet = 'M320 430 C 380 418, 430 360, 500 300 C 580 230, 680 196, 780 190';
  const sheetFill = sheet + ' L780 430 Z';
  const dimP = clamp((val / 10000));
  const dimTop = lerp(428, 196, dimP);
  return (
    <div
      style={{
        position: 'absolute', left, top, width: W, height: H, transformOrigin: '0 0',
        transform: `translate(${shake - out * 1200}px, ${(1 - inP) * -700}px) rotate(${-2 + (1 - inP) * -8 + out * -10}deg) scale(${scale})`,
      }}
    >
      <div style={{position: 'absolute', inset: 0, background: COL.paper, borderRadius: 10, boxShadow: '0 14px 30px rgba(20,30,40,0.35)', border: `3px solid ${COL.ink}`}} />
      <Tape x={330} w={150} rot={-4} />
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <Draw d={sheetFill} p={1} t={t} seed={3} w={0} color="none" fill={COL.ice} fillOp={0.85 * clamp((t - ev.sheetDraw - 0.7) / 0.4)} />
        <defs>
          <clipPath id="iceclip">
            <path d={sheetFill} />
          </clipPath>
        </defs>
        {/* hatching inside the ice */}
        <g clipPath="url(#iceclip)">
        {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
          <Draw key={i} d={`M${470 + i * 36} 440 L${560 + i * 36} 150`} p={prog(t, ev.sheetDraw + 0.8 + i * 0.05, ev.sheetDraw + 1.05 + i * 0.05)} t={t} seed={20 + i} w={3} color={COL.iceDeep} />
        ))}
        </g>
        <Draw d={ground} p={prog(t, ev.cardIn + 0.15, ev.cardIn + 0.6)} t={t} seed={1} w={6} />
        <Draw d={sheet} p={prog(t, ev.sheetDraw, ev.sheetDraw + 0.85)} t={t} seed={2} w={7} color={COL.iceDeep} />
        {/* tiny Dave pin */}
        <g opacity={clamp((t - ev.davePin) * 6)} transform={`translate(240 ${430 - 62 * ease.backOut(prog(t, ev.davePin, ev.davePin + 0.35))}) `}>
          <circle cx={0} cy={0} r={13} fill="#F2C9A0" stroke={COL.ink} strokeWidth={4} />
          <rect x={-14} y={14} width={28} height={30} rx={8} fill={COL.mustard} stroke={COL.ink} strokeWidth={4} />
          <rect x={-11} y={44} width={22} height={18} fill="#3D5F95" stroke={COL.ink} strokeWidth={3} />
        </g>
        {/* dimension arrow grows with the counter */}
        {t > 1.4 ? (
          <g>
            <Draw d={`M745 428 L745 ${dimTop}`} p={1} t={t} seed={7} w={5} color={COL.red} />
            <Draw d={`M733 ${dimTop + 16} L745 ${dimTop} L757 ${dimTop + 16}`} p={1} t={t} seed={8} w={5} color={COL.red} />
            <Draw d={`M733 412 L745 428 L757 412`} p={1} t={t} seed={9} w={5} color={COL.red} />
          </g>
        ) : null}
        {/* ice cracks on the slam */}
        {['M600 170 L620 140 L612 120 L640 96', 'M690 180 L720 150 L752 152 L780 120', 'M520 260 L500 236 L470 236'].map((d, i) => (
          <Draw key={i} d={d} p={prog(t, ev.slam + i * 0.06, ev.slam + 0.2 + i * 0.06)} t={t} seed={30 + i} w={4} color={COL.iceDeep} />
        ))}
      </svg>
      <Hand text="DAVE" p={prog(t, ev.davePin + 0.1, ev.davePin + 0.5)} size={34} t={t} seed={4} style={{position: 'absolute', left: 202, top: 446}} />
      <Hand text="NORTH →" p={prog(t, 0.7, 1.1)} size={34} t={t} seed={5} style={{position: 'absolute', left: 600, top: 446}} />
      <Hand text="UP TO ~2 MILES" p={prog(t, ev.slam - 0.35, ev.slam + 0.15)} size={34} color={COL.red} t={t} seed={6} style={{position: 'absolute', left: 452, top: 120}} />
      {/* counter block */}
      <div style={{position: 'absolute', left: 34, top: 26}}>
        <div style={{fontFamily: HAND, fontSize: 38, color: COL.ink, letterSpacing: 1}}>FEET OF ICE</div>
        <div style={{transformOrigin: '0% 60%', transform: `scale(${slamS})`, marginTop: 4}}>
          <Odometer value={val} size={118} color={done ? COL.red : COL.blue} stroke={done ? COL.ink : COL.blue} digits={5} />
        </div>
      </div>
    </div>
  );
};

// ---- SHOT 2: callback note + DEAL stamp ------------------------------------------------------------
export const NoteStamp: React.FC<{t: number; fmt: Fmt; ev: any}> = ({t, fmt, ev}) => {
  if (t < ev.noteIn - 0.05) return null;
  const inP = spring(t, ev.noteIn, 3.0, 0.45);
  const blow = ease.in3(prog(t, 9.25, 9.95));
  const left = pick(fmt, 1150, 150);
  const top = pick(fmt, 90, 210);
  const sc = pick(fmt, 1, 1.12);
  const st = t - ev.stamp;
  const stampS = st < 0 ? 0 : st < 0.1 ? lerp(2.6, 0.92, ease.in3(st / 0.1)) : 1 - 0.08 * kick(t, ev.stamp + 0.1, 6, 9);
  const shake = kick(t, ev.stamp + 0.1, 11, 9) * 10;
  return (
    <div
      style={{
        position: 'absolute', left, top, width: 640, height: 330, transformOrigin: '50% 0%',
        transform: `translate(${(1 - inP) * 120 + blow * 1400 + shake}px, ${(1 - inP) * -500 - blow * 260}px) rotate(${3 + (1 - inP) * 25 + blow * 70}deg) scale(${sc})`,
      }}
    >
      <div style={{position: 'absolute', inset: 0, background: '#FFE27A', boxShadow: '0 16px 26px rgba(20,30,40,0.35)', border: `3px solid ${COL.ink}`}} />
      <Tape x={245} w={150} rot={3} />
      <Hand text="LAST TIME WE SAID:" p={prog(t, ev.noteIn + 0.15, ev.noteIn + 0.6)} size={38} t={t} seed={11} style={{position: 'absolute', left: 34, top: 40}} />
      <Hand text={'"WATCH HIM'} p={prog(t, ev.noteIn + 0.55, ev.noteIn + 0.95)} size={70} t={t} seed={12} style={{position: 'absolute', left: 34, top: 100}} />
      <Hand text={'SHIVER."'} p={prog(t, ev.shiverOn - 0.1, ev.shiverOn + 0.3)} size={86} color={COL.red} t={t} seed={13} style={{position: 'absolute', left: 34, top: 180}} />
      {st > 0 ? (
        <div
          style={{
            position: 'absolute', left: 330, top: 150, padding: '6px 26px', border: `9px solid ${COL.red}`, borderRadius: 14,
            color: COL.red, fontFamily: DISPLAY, fontSize: 104, lineHeight: '110px', transform: `rotate(-14deg) scale(${stampS})`,
            opacity: 0.92, mixBlendMode: 'multiply',
          }}
        >
          DEAL!
        </div>
      ) : null}
    </div>
  );
};

// ---- WARMTH gauge (shots 3-5) -----------------------------------------------------------------------
export const Warmth: React.FC<{t: number; fmt: Fmt; ev: any}> = ({t, fmt, ev}) => {
  if (t < ev.gaugeIn - 0.05 || t > ev.title + 0.4) return null;
  // on screen while the coat leaves (shot 3 into 4), out for the close-up gags, back when the coat flies again
  const inP = t < 15 ? spring(t, ev.gaugeIn, 2.8, 0.5) : spring(t, ev.coatToCam, 2.8, 0.5);
  const outP = t < 15 ? ease.in3(prog(t, ev.arrow - 0.3, ev.arrow)) : ease.in3(prog(t, ev.title - 0.1, ev.title + 0.3));
  const dr = ease.inOut(prog(t, ev.drain0, ev.drain1));
  let v = lerp(100, 8, dr);
  if (t > ev.drain1) v = 8 + 1.2 * Math.sin(t * 5);
  const low = v < 30;
  const alarm = Math.max(kick(t, ev.alarm1, 8, 6), kick(t, ev.alarm2, 8, 6), 0);
  const flash = low && Math.floor(t * 4) % 2 === 0 && t < 13.5;
  const W = 600;
  const left = pick(fmt, 60, 90);
  const top = pick(fmt, 880, 1400);
  const sc = pick(fmt, 1.0, 1.15);
  const mix = (a: number[], b: number[], x: number) => `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], x))).join(',')})`;
  const c1 = mix([240, 120, 30], [120, 200, 240], dr);
  const c2 = mix([250, 190, 60], [190, 235, 250], dr);
  const frostP = prog(t, ev.drain1 - 0.2, ev.drain1 + 0.8);
  return (
    <div
      style={{
        position: 'absolute', left, top, width: W, height: 140, transformOrigin: '0 50%',
        transform: `translate(${(1 - inP) * -800 - outP * 900}px, 0) rotate(${alarm * 3}deg) scale(${sc})`,
      }}
    >
      <div style={{position: 'absolute', left: 4, top: -8, fontFamily: DISPLAY, fontSize: 52, color: COL.white, WebkitTextStroke: `6px ${COL.ink}`, paintOrder: 'stroke fill', letterSpacing: 2}}>WARMTH</div>
      <div style={{position: 'absolute', left: 0, top: 56, width: 440, height: 64, borderRadius: 32, background: 'rgba(255,255,255,0.9)', border: `6px solid ${COL.ink}`, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${clamp(v / 100) * 100}%`, background: `linear-gradient(90deg, ${c1}, ${c2})`}} />
        {[1, 2, 3].map((i) => (
          <div key={i} style={{position: 'absolute', left: `${i * 25}%`, top: 8, bottom: 8, width: 4, background: 'rgba(59,42,30,0.35)'}} />
        ))}
      </div>
      <div style={{position: 'absolute', left: 462, top: 38, fontFamily: DISPLAY, fontSize: 84, lineHeight: '92px', color: flash ? COL.red : low ? COL.ice : COL.mustard, WebkitTextStroke: `5px ${COL.ink}`, paintOrder: 'stroke fill'}}>
        {Math.round(v)}%
      </div>
      {/* frost crystals growing on the gauge */}
      <svg width={600} height={160} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        {[[40, 60], [120, 120], [260, 56], [380, 124], [430, 70]].map(([x, y], i) => {
          const p = clamp(frostP * 1.6 - i * 0.15);
          if (p <= 0) return null;
          const r = 20 * ease.backOut(p);
          return (
            <g key={i} transform={`translate(${x} ${y}) rotate(${i * 17})`} stroke="#fff" strokeWidth={4} strokeLinecap="round" opacity={0.95}>
              {[0, 60, 120].map((a) => (
                <line key={a} x1={-r * Math.cos((a * Math.PI) / 180)} y1={-r * Math.sin((a * Math.PI) / 180)} x2={r * Math.cos((a * Math.PI) / 180)} y2={r * Math.sin((a * Math.PI) / 180)} />
              ))}
            </g>
          );
        })}
      </svg>
      {low && t < 13.2 ? (
        <div style={{position: 'absolute', left: 300, top: -58, fontFamily: DISPLAY, fontSize: 56, color: COL.red, WebkitTextStroke: `4px ${COL.white}`, paintOrder: 'stroke fill', transform: `scale(${1 + 0.15 * Math.max(0, alarm)})`, opacity: flash ? 1 : 0.85}}>
          LOW!
        </div>
      ) : null}
    </div>
  );
};

// ---- SHOT 4: "100% COTTON" arrow + 20,000 YEARS AGO --------------------------------------------------
export const CottonLabel: React.FC<{t: number; fmt: Fmt; ev: any}> = ({t, fmt, ev}) => {
  if (t < ev.arrow - 0.05 || t > 16.75) return null;
  const left = pick(fmt, 1370, 70);
  const top = pick(fmt, 740, 1420);
  const out = ease.in3(prog(t, 16.45, 16.7));
  // arrow from the label down-left to the hoodie
  const arrowD = pick(fmt, 'M10 120 C -60 150, -120 190, -190 230', 'M480 50 C 540 70, 580 120, 600 190');
  const headD = pick(fmt, 'M-160 205 L-192 232 L-150 240', 'M570 170 L600 194 L608 156');
  return (
    <div style={{position: 'absolute', left, top, opacity: 1 - out}}>
      <svg width={10} height={10} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <Draw d={arrowD} p={prog(t, ev.arrow + 0.25, ev.arrow + 0.6)} t={t} seed={41} w={18} color={COL.ink} />
        <Draw d={headD} p={prog(t, ev.arrow + 0.55, ev.arrow + 0.7)} t={t} seed={42} w={18} color={COL.ink} />
        <Draw d={arrowD} p={prog(t, ev.arrow + 0.25, ev.arrow + 0.6)} t={t} seed={41} w={9} color={COL.white} />
        <Draw d={headD} p={prog(t, ev.arrow + 0.55, ev.arrow + 0.7)} t={t} seed={42} w={9} color={COL.white} />
      </svg>
      <div>
        <Hand text="100% COTTON" p={prog(t, ev.arrow, ev.arrow + 0.45)} size={pick(fmt, 70, 78)} color={COL.white} t={t} seed={43} style={{WebkitTextStroke: `12px ${COL.ink}`, paintOrder: 'stroke fill'}} />
        <Hand text="(USELESS)" p={prog(t, ev.useless, ev.useless + 0.3)} size={pick(fmt, 62, 68)} color={COL.red} t={t} seed={44} style={{marginLeft: 60, marginTop: 4, WebkitTextStroke: `11px ${COL.white}`, paintOrder: 'stroke fill'}} />
      </div>
    </div>
  );
};

export const YearsAgo: React.FC<{t: number; fmt: Fmt; ev: any}> = ({t, fmt, ev}) => {
  if (t < ev.years0 - 0.1 || t > 16.75) return null;
  const inP = spring(t, ev.years0 - 0.05, 3, 0.5);
  const v = t >= ev.years1 ? 20000 : 20000 * ease.out3(prog(t, ev.years0, ev.years1));
  const slam = t > ev.years1 ? 1 + 0.3 * kick(t, ev.years1, 3, 5) : 1;
  const out = ease.in3(prog(t, 16.45, 16.75));
  const left = pick(fmt, 70, 80);
  const top = pick(fmt, 60, 230);
  const size = pick(fmt, 130, 150);
  return (
    <div style={{position: 'absolute', left, top, transformOrigin: '0 0', transform: `translate(${(1 - inP) * -600 - out * 900}px,0) rotate(-3deg)`}}>
      <div style={{transformOrigin: '10% 60%', transform: `scale(${slam})`}}>
        <Odometer value={v} size={size} color={COL.mustard} digits={5} />
      </div>
      <div style={{fontFamily: DISPLAY, fontSize: size * 0.46, color: COL.white, WebkitTextStroke: `5px ${COL.ink}`, paintOrder: 'stroke fill', marginTop: -6, letterSpacing: 2, opacity: clamp((t - ev.years0 - 0.3) * 4)}}>
        YEARS AGO
      </div>
    </div>
  );
};

// ---- SHOT 5: kinetic question -----------------------------------------------------------------------
export const Question: React.FC<{t: number; fmt: Fmt; ev: any}> = ({t, fmt, ev}) => {
  if (t < ev.wHow - 0.05) return null;
  const out = ease.in3(prog(t, ev.title - 0.15, ev.title + 0.1));
  const word = (txt: string, t0: number, size: number, color: string, rot: number, extra?: React.CSSProperties) => {
    const s = spring(t, t0, 3.4, 0.38);
    if (t < t0) return <span style={{display: 'inline-block', opacity: 0, fontSize: size, ...extra}}>{txt}</span>;
    return (
      <span style={{display: 'inline-block', fontFamily: DISPLAY, fontSize: size, color, WebkitTextStroke: `${size * 0.06}px ${COL.ink}`, paintOrder: 'stroke fill', transform: `translateY(${(1 - s) * 60}px) scale(${0.4 + 0.6 * s}) rotate(${rot}deg)`, margin: '0 0.12em', textShadow: `0 ${size * 0.06}px 0 ${COL.ink}`, ...extra}}>
        {txt}
      </span>
    );
  };
  const big = pick(fmt, 190, 200);
  const small = pick(fmt, 84, 96);
  const sv = kick(t, ev.wSurvive + 0.05, 9, 7) * 8;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: pick(fmt, 40, 230), textAlign: 'center', lineHeight: 1.0, transform: `translateY(${-out * 700}px)`}}>
      <div>
        {word('HOW', ev.wHow, small, COL.white, -3)}
        {word('DID', ev.wHow + 0.22, small, COL.white, 2)}
        {word('PEOPLE', ev.wPeople, small, COL.white, -2)}
      </div>
      <div style={{transform: `translateX(${sv}px)`}}>{word('SURVIVE', ev.wSurvive, big, COL.mustard, -2)}</div>
      <div>{word('THE ICE AGE?', ev.wIceAge, small * 1.15, COL.ice, 2, {WebkitTextStroke: `${small * 0.1}px ${COL.blue}`})}</div>
    </div>
  );
};

// ---- SHOT 6: title ------------------------------------------------------------------------------------
export const Title: React.FC<{t: number; fmt: Fmt; ev: any; W: number; H: number}> = ({t, fmt, ev, W, H}) => {
  if (t < ev.title - 0.02) return null;
  const dim = clamp((t - ev.title) * 5) * 0.6;
  const letters = 'THE ICE AGE'.split('');
  const size = pick(fmt, 230, 160);
  const cy = pick(fmt, H * 0.42, H * 0.36);
  const ser = spring(t, ev.series, 3.2, 0.45);
  return (
    <div style={{position: 'absolute', inset: 0}}>
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 45%, rgba(15,35,60,${dim * 0.6}) 0%, rgba(10,25,45,${dim * 1.6}) 100%)`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: cy - size * 1.05, textAlign: 'center'}}>
        <Hand text="DAVE VS HISTORY" p={prog(t, ev.title + 0.05, ev.title + 0.45)} size={pick(fmt, 64, 70)} color={COL.mustard} t={t} seed={61} style={{display: 'inline-block', textShadow: `0 3px 0 ${COL.ink}`}} />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: cy - size * 0.5, textAlign: 'center', whiteSpace: 'nowrap'}}>
        {letters.map((ch, i) => {
          const t0 = ev.title + 0.02 + i * 0.035;
          const s = spring(t, t0, 3.0, 0.4);
          const r = (hash(i + 3) - 0.5) * 8;
          return (
            <span key={i} style={{display: 'inline-block', width: ch === ' ' ? size * 0.3 : undefined, fontFamily: DISPLAY, fontSize: size, color: COL.white, WebkitTextStroke: `${size * 0.09}px ${COL.blue}`, paintOrder: 'stroke fill', textShadow: `0 ${size * 0.06}px 0 ${COL.blue}, 0 0 50px rgba(150,210,240,0.6)`, transform: `translateY(${(1 - s) * -300}px) rotate(${r * (1 - s) + r * 0.2}deg)`, opacity: t < t0 ? 0 : 1}}>
              {ch === ' ' ? ' ' : ch}
            </span>
          );
        })}
      </div>
      {t > ev.series ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: cy + size * 0.62, textAlign: 'center'}}>
          <span style={{display: 'inline-block', padding: '8px 30px', background: COL.mustard, border: `6px solid ${COL.ink}`, borderRadius: 12, fontFamily: DISPLAY, fontSize: pick(fmt, 64, 62), color: COL.ink, transform: `rotate(-3deg) scale(${0.3 + 0.7 * ser})`}}>
            HOW DID THEY DO IT?
          </span>
        </div>
      ) : null}
    </div>
  );
};
