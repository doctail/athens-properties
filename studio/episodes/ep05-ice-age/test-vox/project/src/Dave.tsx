import React from 'react';
import {Img, staticFile} from 'remotion';
import man from '../public/dave/manifest.json';
import {DavePose, ik, LEG} from './rig';
import {COL} from './lib';

const M = man as any;
const UP = M.side_upper;
// hip pivot inside the upper-body image (piece pixels)
const HIPX = UP.hip[0] - UP.x;
const HIPY = UP.hip[1] - UP.y;

const HEM = (UP.hem as number[][]).map((p) => p.join(',')).join(' ');
const JEANS = ['#2A4560', '#355877']; // far, near
const JEANS_HI = ['#30506E', '#3E6488'];
const SHOE = ['#E7DFD0', '#FBF6EC'];
const SOLE = ['#CFC5B4', '#E6DDCC'];
const INK = '#3A2A1E';
const W = 9; // ink width (Dave units)

const Shoe: React.FC<{x: number; y: number; th: number; far: boolean}> = ({x, y, th, far}) => {
  const i = far ? 0 : 1;
  return (
    <g transform={`translate(${x} ${y}) rotate(${th})`}>
      <path d="M-50 60 Q-56 82 -40 83 L 98 83 Q 114 82 110 64 Z" fill={SOLE[i]} stroke={INK} strokeWidth={W * 0.8} strokeLinejoin="round" />
      <path
        d="M-48 66 C-54 40 -44 8 -24 2 L 24 0 C 36 14 52 26 72 33 C 96 41 110 50 108 66 Z"
        fill={SHOE[i]}
        stroke={INK}
        strokeWidth={W * 0.8}
        strokeLinejoin="round"
      />
      <path d="M2 24 L 20 60 M 20 30 L 38 62" stroke={far ? '#BDB3A2' : '#CFC5B3'} strokeWidth={8} strokeLinecap="round" />
      <path d="M30 12 L 40 22 M 44 20 L 54 28 M 58 26 L 66 34" stroke={INK} strokeWidth={4.5} strokeLinecap="round" />
      <path d="M-48 70 L 108 70" stroke={INK} strokeWidth={3.5} opacity={0.6} />
    </g>
  );
};

const Leg: React.FC<{hip: number[]; ankle: number[]; far: boolean; th: number}> = ({hip, ankle, far, th}) => {
  const i = far ? 0 : 1;
  const {knee, ankle: a} = ik(hip[0], hip[1], ankle[0], ankle[1]);
  const T1 = 96;
  const T2 = 86;
  // cuff: band across the shin just above the ankle
  const sx = a[0] - knee[0];
  const sy = a[1] - knee[1];
  const sl = Math.hypot(sx, sy);
  const ux = sx / sl;
  const uy = sy / sl;
  const cx = a[0] - ux * 14;
  const cy = a[1] - uy * 14;
  const nx = -uy;
  const ny = ux;
  const cw = 50;
  const cuff = `M${cx + nx * cw - ux * 12} ${cy + ny * cw - uy * 12} L${cx - nx * cw - ux * 12} ${cy - ny * cw - uy * 12} L${cx - nx * cw + ux * 10} ${cy - ny * cw + uy * 10} L${cx + nx * cw + ux * 10} ${cy + ny * cw + uy * 10} Z`;
  const line = (p: number[], q: number[], w: number, c: string, extra: any = {}) => (
    <line x1={p[0]} y1={p[1]} x2={q[0]} y2={q[1]} stroke={c} strokeWidth={w} strokeLinecap="round" {...extra} />
  );
  // crease along the front of the shin
  const crease = `M${knee[0] + nx * -18 + ux * 30} ${knee[1] + ny * -18 + uy * 30} L${a[0] + nx * -14 - ux * 40} ${a[1] + ny * -14 - uy * 40}`;
  return (
    <g>
      {line(hip, knee, T1 + 2 * W, INK)}
      {line(knee, a, T2 + 2 * W, INK)}
      {line(hip, knee, T1, JEANS[i])}
      {line(knee, a, T2, JEANS[i])}
      <path d={crease} stroke={INK} strokeWidth={4} opacity={0.55} strokeLinecap="round" />
      <path d={`M${hip[0] + 14} ${hip[1] + 20} L${knee[0] + 10} ${knee[1]}`} stroke={JEANS_HI[i]} strokeWidth={14} strokeLinecap="round" opacity={0.7} />
      <Shoe x={a[0]} y={a[1]} th={th} far={far} />
      <path d={cuff} fill={JEANS_HI[i]} stroke={INK} strokeWidth={W * 0.75} strokeLinejoin="round" />
    </g>
  );
};

// Dave in profile. Placed so that track point (pose.u, 0) sits at (x, y) on screen; s = px per Dave unit; dir = facing.
export const DaveSide: React.FC<{
  pose: DavePose;
  x: number;
  y: number;
  s: number;
  dir?: number;
  upperRot?: number;
  upperDy?: number;
  squash?: number;
  extra?: React.ReactNode;
  shadow?: 'ground' | 'paper';
}> = ({pose, x, y, s, dir = 1, upperRot = 0, upperDy = 0, squash = 1, extra, shadow = 'ground'}) => {
  const hip = [0, pose.hip[1]];
  const feet = pose.feet.map((f) => [f.x - pose.u, f.y]);
  const far = 1; // foot 1 is the far leg
  const nearF = 0;
  const hipFar = [hip[0] - 8, hip[1] - 4];
  const ux = hip[0] - HIPX;
  const uy = hip[1] - HIPY + upperDy;
  const sh = (
    <svg style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} width={1} height={1}>
      {shadow === 'ground' && (
        <ellipse cx={(feet[0][0] + feet[1][0]) / 2 + 20} cy={4} rx={150 + Math.abs(feet[0][0] - feet[1][0]) * 0.45} ry={20} fill="#3B2A1E" opacity={0.22} />
      )}
    </svg>
  );
  return (
    <div style={{position: 'absolute', left: x, top: y, width: 0, height: 0, transform: `scale(${s * dir}, ${s})`, transformOrigin: '0 0'}}>
      {sh}
      <div
        style={{
          position: 'absolute', left: 0, top: 0, width: 0, height: 0,
          filter: shadow === 'paper' ? `drop-shadow(${(5 * dir) / s}px ${7 / s}px ${3 / s}px rgba(59,42,30,0.38))` : `drop-shadow(${(3 * dir) / s}px ${3 / s}px ${2 / s}px rgba(59,42,30,0.22))`,
        }}
      >
        <svg style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} width={1} height={1}>
          <Leg hip={hipFar} ankle={feet[far]} far th={pose.feet[far].th} />
          <Leg hip={hip} ankle={feet[nearF]} far={false} th={pose.feet[nearF].th} />
        </svg>
        <div
          style={{
            position: 'absolute', left: ux, top: uy, width: UP.w, height: UP.h,
            transformOrigin: `${HIPX}px ${HIPY}px`,
            transform: `rotate(${pose.lean + upperRot}deg) scale(${1 / squash}, ${squash})`,
          }}
        >
          <Img src={staticFile('dave/side_upper.png')} style={{position: 'absolute', left: 0, top: 0, width: UP.w, height: UP.h}} />
          <svg style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} width={UP.w} height={UP.h}>
            <polyline points={HEM} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          {extra}
        </div>
      </div>
    </div>
  );
};

export const DAVE_H = 1022; // ground to hair top, Dave units
export {COL, LEG};
