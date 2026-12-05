import React from 'react';
import {boil, clamp, ease, hash, prog, spring} from './lib';

export const INK = '#3A2A1E';
export const RED = '#C8402B';
export const PAPER = '#F6EEDD';
export const TAPE = 'rgba(226, 204, 150, 0.82)';

// torn-paper polygon around a w x h rectangle (deterministic jitter)
export const tornRect = (w: number, h: number, seed: number, amp = 5, step = 14) => {
  const pts: string[] = [];
  const edge = (x0: number, y0: number, x1: number, y1: number, k: number) => {
    const n = Math.max(2, Math.round(Math.hypot(x1 - x0, y1 - y0) / step));
    for (let i = 0; i < n; i++) {
      const u = i / n;
      const j = (hash(seed + k * 101 + i * 7.3) - 0.5) * 2 * amp;
      const nx = (y1 - y0) / Math.hypot(x1 - x0, y1 - y0);
      const ny = -(x1 - x0) / Math.hypot(x1 - x0, y1 - y0);
      pts.push(`${(x0 + (x1 - x0) * u + nx * j).toFixed(1)},${(y0 + (y1 - y0) * u + ny * j).toFixed(1)}`);
    }
  };
  edge(0, 0, w, 0, 1);
  edge(w, 0, w, h, 2);
  edge(w, h, 0, h, 3);
  edge(0, h, 0, 0, 4);
  return pts.join(' ');
};

// paper slip with typewriter text that types on; tape on top. (x, y) = centre in screen px.
export const TypeSlip: React.FC<{
  t: number; t0: number; t1: number; x: number; y: number; text: string; size?: number; rot?: number; seed?: number; color?: string; bg?: string;
}> = ({t, t0, t1, x, y, text, size = 44, rot = -2, seed = 1, color = INK, bg = PAPER}) => {
  if (t < t0 || t > t1 + 0.3) return null;
  const pIn = spring(t, t0, 2.6, 0.55);
  const out = clamp(1 - prog(t, t1, t1 + 0.25));
  const n = Math.floor(clamp((t - t0 - 0.12) / 0.04, 0, text.length));
  const w = text.length * size * 0.62 + size * 0.9;
  const h = size * 1.55;
  const sc = (0.6 + 0.4 * pIn) * (0.85 + 0.15 * out);
  return (
    <div
      style={{
        position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, opacity: clamp(pIn * 3) * out,
        transform: `rotate(${rot}deg) scale(${sc})`, filter: 'drop-shadow(3px 5px 4px rgba(50,35,20,0.35))',
      }}
    >
      <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <polygon points={tornRect(w, h, seed, 2.2, 10)} fill={bg} />
        <rect x={w * 0.5 - size * 0.9} y={-size * 0.28} width={size * 1.8} height={size * 0.56} fill={TAPE} transform={`rotate(${3 - rot} ${w / 2} 0)`} />
      </svg>
      <div
        style={{
          position: 'absolute', left: 0, top: 0, width: w, height: h, display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: 'Typewriter', fontSize: size, color, letterSpacing: 1, whiteSpace: 'pre',
        }}
      >
        <span>{text.slice(0, n)}</span>
        <span style={{opacity: 0}}>{text.slice(n)}</span>
      </div>
    </div>
  );
};

// red rubber stamp, slams in
export const Stamp: React.FC<{t: number; t0: number; t1: number; x: number; y: number; text: string; size?: number; rot?: number; seed?: number; card?: boolean}> = ({
  t, t0, t1, x, y, text, size = 64, rot = -8, seed = 3, card = false,
}) => {
  if (t < t0 || t > t1 + 0.3) return null;
  const p = clamp((t - t0) / 0.12);
  const sc = p < 1 ? 1.9 - 0.9 * ease.in3(p) : 1 + 0.06 * Math.exp(-(t - t0 - 0.12) * 12) * Math.cos((t - t0) * 40);
  const out = clamp(1 - prog(t, t1, t1 + 0.25));
  const lines = text.split('\n');
  const w = Math.max(...lines.map((l) => l.length)) * size * 0.62 + size * 0.9;
  const h = size * 1.15 * lines.length + size * 0.5;
  return (
    <div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, opacity: clamp(p * 4) * out, transform: `rotate(${rot}deg) scale(${sc})`}}>
      <svg width={w} height={h} style={{position: 'absolute', overflow: 'visible'}}>
        {card && <polygon points={tornRect(w + 40, h + 30, seed, 3, 12)} transform="translate(-20 -15)" fill="#F6EEDD" style={{filter: 'drop-shadow(3px 5px 4px rgba(50,35,20,0.35))'}} />}
        <defs>
          <filter id={`rough${seed}`} x="-5%" y="-5%" width="110%" height="110%">
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} />
            <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.9 1.3" />
            <feComposite in="SourceGraphic" operator="in" />
          </filter>
        </defs>
        <g filter={`url(#rough${seed})`}>
          <rect x={4} y={4} width={w - 8} height={h - 8} rx={10} fill="none" stroke={RED} strokeWidth={size * 0.09} />
          {lines.map((l, i) => (
            <text key={i} x={w / 2} y={size * 0.25 + size * 1.15 * (i + 0.82)} textAnchor="middle" fontFamily="Luckiest" fontSize={size} fill={RED} letterSpacing={2}>
              {l}
            </text>
          ))}
        </g>
      </svg>
    </div>
  );
};

// a hand-drawn line that draws on (with boil)
export const DrawPath: React.FC<{t: number; t0: number; dur: number; d: string; color?: string; w?: number; t1?: number; dash?: string; seed?: number; fill?: string}> = ({
  t, t0, dur, d, color = INK, w = 6, t1 = 1e9, dash, seed = 0, fill = 'none',
}) => {
  if (t < t0 || t > t1 + 0.25) return null;
  const p = ease.inOut(clamp((t - t0) / dur));
  const b = boil(t, seed, 1.2);
  const out = clamp(1 - prog(t, t1, t1 + 0.25));
  return (
    <path
      d={d}
      pathLength={1}
      fill={fill}
      stroke={color}
      strokeWidth={w}
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeDasharray={dash ? undefined : `${p} 2`}
      opacity={out}
      transform={`translate(${b.x} ${b.y})`}
    />
  );
};

// marker note (handwritten) with optional arrow drawn from the note to a target
export const Note: React.FC<{
  t: number; t0: number; t1: number; x: number; y: number; text: string; size?: number; color?: string; rot?: number; arrow?: [number, number]; seed?: number; W: number; H: number;
}> = ({t, t0, t1, x, y, text, size = 54, color = RED, rot = -4, arrow, seed = 5, W, H}) => {
  if (t < t0 || t > t1 + 0.3) return null;
  const out = clamp(1 - prog(t, t1, t1 + 0.25));
  const n = Math.floor(clamp((t - t0) / 0.05, 0, text.length));
  const b = boil(t, seed, 1.0);
  let arr = null;
  if (arrow) {
    const [ax, ay] = arrow;
    const sx = x + (ax > x ? 1 : -1) * Math.min(Math.abs(ax - x) * 0.25, text.length * size * 0.3);
    const sy = y + (ay > y ? size * 0.6 : -size * 0.6);
    const mx = (sx + ax) / 2 + (ay - sy) * 0.25;
    const my = (sy + ay) / 2 - (ax - sx) * 0.25;
    const ang = Math.atan2(ay - my, ax - mx);
    const p = ease.out3(clamp((t - t0 - 0.25) / 0.35));
    const hd = size * 0.45;
    arr = (
      <g opacity={out} transform={`translate(${b.x} ${b.y})`}>
        <path d={`M${sx} ${sy} Q ${mx} ${my} ${ax} ${ay}`} pathLength={1} strokeDasharray={`${p} 2`} fill="none" stroke={color} strokeWidth={size * 0.11} strokeLinecap="round" />
        {p > 0.97 && (
          <path
            d={`M${ax - hd * Math.cos(ang - 0.5)} ${ay - hd * Math.sin(ang - 0.5)} L ${ax} ${ay} L ${ax - hd * Math.cos(ang + 0.5)} ${ay - hd * Math.sin(ang + 0.5)}`}
            fill="none"
            stroke={color}
            strokeWidth={size * 0.11}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        )}
      </g>
    );
  }
  return (
    <>
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        {arr}
      </svg>
      <div
        style={{
          position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) translate(${b.x}px, ${b.y}px) rotate(${rot}deg)`, opacity: out,
          fontFamily: 'Marker', fontSize: size, color, whiteSpace: 'pre', lineHeight: 1.0, textAlign: 'center',
          textShadow: '0 0 6px rgba(246,238,221,0.9), 0 0 2px rgba(246,238,221,1)',
        }}
      >
        <span>{text.slice(0, n)}</span>
        <span style={{opacity: 0}}>{text.slice(n)}</span>
      </div>
    </>
  );
};

// grain + paper overlay over the whole frame (multiply), boils every 2 frames
export const Grain: React.FC<{t: number; W: number; H: number; src: (k: number) => string; Img: any}> = ({t, W, H, src, Img}) => {
  const k = Math.floor(t * 15) % 3;
  const ox = Math.floor(hash(Math.floor(t * 15)) * 200);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, mixBlendMode: 'multiply', overflow: 'hidden', pointerEvents: 'none'}}>
      <Img src={src(k)} style={{position: 'absolute', left: -ox, top: -ox * 0.7, width: Math.max(W, H) + 220, height: Math.max(W, H) + 220}} />
    </div>
  );
};
