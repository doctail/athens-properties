import React from 'react';
import {Img, staticFile} from 'remotion';
import manifest from '../public/kit/manifest.json';
import {hash, noise, clamp} from './lib';

export type Cam = {cx: number; cy: number; z: number};
type Box = {src: string; x: number; y: number; w: number; h: number};
const M = manifest as any;
export const kit = (shot: string, k: string): Box => M.shots[shot][k];
export const CANVAS = {w: 2752, h: 2576};

// One depth plane. f = parallax factor (far < 1 < near): it follows the camera by f.
export const Plane: React.FC<{cam: Cam; cam0: Cam; f: number; W: number; H: number; children: React.ReactNode}> = ({
  cam, cam0, f, W, H, children,
}) => {
  const z = cam0.z * Math.pow(cam.z / cam0.z, f);
  const cx = cam0.cx + (cam.cx - cam0.cx) * f;
  const cy = cam0.cy + (cam.cy - cam0.cy) * f;
  return (
    <div
      style={{
        position: 'absolute', left: 0, top: 0, width: CANVAS.w, height: CANVAS.h, transformOrigin: '0 0',
        transform: `translate(${W / 2 - cx * z}px, ${H / 2 - cy * z}px) scale(${z})`,
      }}
    >
      {children}
    </div>
  );
};

export const KitImg: React.FC<{shot: string; k: string; style?: React.CSSProperties}> = ({shot, k, style}) => {
  const b = kit(shot, k);
  return (
    <Img
      src={staticFile(`kit/${shot}/${b.src}`)}
      style={{position: 'absolute', left: b.x, top: b.y, width: b.w, height: b.h, ...style}}
    />
  );
};

export type Pose = {dx?: number; dy?: number; rot?: number; sx?: number; sy?: number; skew?: number; px?: number; py?: number};

// A cut-out character/object with a pivot (px, py are 0..1 of its box; default: feet).
export const Puppet: React.FC<{shot: string; k: string; pose: Pose; children?: React.ReactNode; opacity?: number}> = ({
  shot, k, pose, children, opacity = 1,
}) => {
  const b = kit(shot, k);
  const {dx = 0, dy = 0, rot = 0, sx = 1, sy = 1, skew = 0, px = 0.5, py = 1} = pose;
  return (
    <div
      style={{
        position: 'absolute', left: b.x, top: b.y, width: b.w, height: b.h, opacity,
        transformOrigin: `${px * 100}% ${py * 100}%`,
        transform: `translate(${dx}px, ${dy}px) rotate(${rot}deg) skewX(${skew}deg) scale(${sx}, ${sy})`,
      }}
    >
      <Img src={staticFile(`kit/${shot}/${b.src}`)} style={{position: 'absolute', left: 0, top: 0, width: b.w, height: b.h}} />
      {children}
    </div>
  );
};

// Sprite overlay inside a puppet (blink / chatter frames). idx -1 = nothing drawn.
export const Overlay: React.FC<{shot: string; parent: string; k: string; idx: number}> = ({shot, parent, k, idx}) => {
  const p = kit(shot, parent);
  const o = M.shots[shot][k];
  return (
    <>
      {o.frames.map((f: string, i: number) => (
        <Img
          key={f}
          src={staticFile(`kit/${shot}/${f}`)}
          style={{position: 'absolute', left: o.x - p.x, top: o.y - p.y, width: o.w, height: o.h, opacity: i === idx ? 1 : 0}}
        />
      ))}
    </>
  );
};

// blink: frames 0,1,2 (half, mostly, closed) over ~0.16 s
export const blinkIdx = (t: number, times: number[]) => {
  for (const b of times) {
    const x = t - b;
    if (x >= 0 && x < 0.2) {
      const seq = [0, 1, 2, 2, 1, 0];
      return seq[Math.min(5, Math.floor(x * 30))];
    }
  }
  return -1;
};

// breathing + shiver for a standing cut-out
export const alivePose = (t: number, seed: number, shiver: number, breath = 1): Pose => {
  const br = Math.sin((t * 2 * Math.PI) / 2.4 + seed) * breath;
  const jx = shiver * (noise(t * 28, seed) * 0.7 + Math.sin(t * 2 * Math.PI * 13 + seed) * 0.5);
  const jy = shiver * 0.35 * noise(t * 31, seed + 3);
  return {dx: jx * 4, dy: jy * 3, rot: shiver * 0.35 * noise(t * 22, seed + 7), sx: 1 - 0.004 * br, sy: 1 + 0.009 * br};
};

export const seeded = (i: number, k: number) => hash(i * 13.37 + k * 7.13);
export const c01 = clamp;
