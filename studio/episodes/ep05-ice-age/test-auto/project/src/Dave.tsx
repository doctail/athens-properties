// Dave as a cut-out puppet built from AI-generated pieces (vidIQ image_generate "puppet kit" + face edits).
// Legs: 2-bone IK on the shared footstep plan (feet planted by construction). Arms: swing opposite to the legs,
// elbow lags 2-3 frames (follow-through). Hood: pre-warped torso picked from the lagged vertical speed of the hip.
// Head: lags the torso; mouth from visemes.json (voice), eyes blink / terrified. Every value is a pure function of t.
import React from 'react';
import {Img, staticFile} from 'remotion';
import rigJ from '../public/rig/rig.json';
import vis from './visemes.json';
import {SEG, walkPose, ik, LEG, DavePose} from './rig';
import {clamp, ease, kick, prog, noise} from './lib';

const RJ = rigJ as any;
const D2R = Math.PI / 180;
type P2 = [number, number];
const add = (a: P2, b: P2): P2 => [a[0] + b[0], a[1] + b[1]];
const sub = (a: P2, b: P2): P2 => [a[0] - b[0], a[1] - b[1]];
const rot = (v: P2, deg: number): P2 => {
  const a = deg * D2R;
  return [v[0] * Math.cos(a) - v[1] * Math.sin(a), v[0] * Math.sin(a) + v[1] * Math.cos(a)];
};
const ang = (v: P2) => Math.atan2(v[1], v[0]) / D2R;

// one image piece: its pivot (piece px) lands on `at`, rotated by r degrees
const Piece: React.FC<{src: string; piv: P2; at: P2; r?: number; dim?: boolean; z?: number}> = ({src, piv, at, r = 0, dim}) => (
  <Img
    src={staticFile('rig/' + src)}
    style={{
      position: 'absolute', left: 0, top: 0, transformOrigin: '0 0',
      transform: `translate(${at[0]}px, ${at[1]}px) rotate(${r}deg) translate(${-piv[0]}px, ${-piv[1]}px)`,
      filter: dim ? 'brightness(0.78) saturate(0.9)' : undefined,
    }}
  />
);

const thighRest = ang(sub(RJ.thigh.knee, RJ.thigh.hip));
const shinRest = ang(sub(RJ.shin.ankle, RJ.shin.knee));

export type DaveState = {
  seg: string | null; // walk segment driving the legs (clamped in time outside it)
  t: number;
  face: 'calm' | 'scared';
  lift: number; // extra jump height (kit px, up positive)
  squash: number; // 0 = none, >0 squash on landing
  look: number; // head tilt degrees (+ = down)
  shiver: number; // 0..1
};

const blinkAt = [1.9, 4.6, 7.4, 9.9, 11.7, 14.6];
const mouthAt = (t: number) => {
  const f = String(Math.round(t * 30));
  return ((vis as any).frames[f] as string) || null;
};

export const DaveRig: React.FC<DaveState> = ({seg, t, face, lift, squash, look, shiver}) => {
  const S = SEG[seg || 'w1'];
  const pose: DavePose = walkPose(S, t);
  const poseLag: DavePose = walkPose(S, t - 0.09);
  const hip: P2 = [0, pose.hip[1]]; // local: x relative to the hip track
  const ox = pose.hip[0];
  const sh = shiver * (noise(t * 18, 3) * 6);
  // torso: lean forward with speed + a counter-bob, shiver
  const lean = pose.lean + 1.2 * Math.sin(t * 2 * Math.PI * 0.4) * 0.2 + sh * 0.3;
  const T = RJ.torso;
  const tp = (k: string): P2 => add(hip, rot(sub(T[k], T.hip), lean));
  const neck = tp('neck');
  const shoulder = tp('shoulder');
  // hood: vertical speed of the hip 0.1 s ago -> displacement index
  const vy = (walkPose(S, t - 0.1).hip[1] - walkPose(S, t - 0.133).hip[1]) / 0.033;
  const hoodK = Math.round(clamp(2 + (vy / 220) * 2 + lift * 0.0 - squash * 2, 0, 4));
  // legs
  const legs = [0, 1].map((f) => {
    const fp = pose.feet[f];
    const A: P2 = [fp.x - ox, fp.y];
    const {knee} = ik(hip[0], hip[1], A[0], A[1]);
    const K: P2 = [knee[0], knee[1]];
    return {A, K, th: fp.th};
  });
  // arms: swing against the opposite leg, from the lagged pose (follow-through)
  const stride = 300;
  const arm = (side: number) => {
    const f = 1 - side; // near arm (side 0) follows the far foot (1)
    const fx = (poseLag.feet[f].x - poseLag.hip[0]) / stride;
    const moving = clamp(Math.abs(poseLag.feet[0].x - poseLag.feet[1].x) / 120);
    const a1 = -26 * clamp(fx, -1.2, 1.2) * moving - 4 + sh;
    const fwd = clamp(-fx, 0, 1.2);
    const a2 = 34 - 26 * fwd * moving + (face === 'scared' ? -34 : 0);
    return {a1: face === 'scared' && seg === 'w2' ? a1 * 1.6 - 25 : a1, a2};
  };
  const legEls = (side: number) => {
    const L = legs[side];
    const dim = side === 1;
    return (
      <React.Fragment key={'leg' + side}>
        <Piece src="shoe.png" piv={RJ.shoe.ankle} at={L.A} r={L.th} dim={dim} />
        <Piece src="shin.png" piv={RJ.shin.knee} at={L.K} r={ang(sub(L.A, L.K)) - shinRest} dim={dim} />
        <Piece src="thigh.png" piv={RJ.thigh.hip} at={hip} r={ang(sub(L.K, hip)) - thighRest} dim={dim} />
      </React.Fragment>
    );
  };
  const armEls = (side: number) => {
    const {a1, a2} = arm(side);
    const dim = side === 1;
    const off: P2 = side === 1 ? [-28, 6] : [0, 0];
    const Sp = add(shoulder, off);
    const E = add(Sp, rot(sub(RJ.uarm.elbow, RJ.uarm.shoulder), a1 + lean));
    return (
      <React.Fragment key={'arm' + side}>
        <Piece src="farm.png" piv={RJ.farm.elbow} at={E} r={a1 + a2 + lean} dim={dim} />
        <Piece src="uarm.png" piv={RJ.uarm.shoulder} at={Sp} r={a1 + lean} dim={dim} />
      </React.Fragment>
    );
  };
  // head: lags the torso bob (overlap), looks at things
  const headR = lean * 0.4 + look + (pose.hip[1] - poseLag.hip[1]) * 0.05 + sh * 0.5;
  const scared = face === 'scared';
  const blink = !scared && blinkAt.some((b) => t >= b && t < b + 0.1);
  const m = mouthAt(t);
  const mouth = m === 'A' ? (scared ? 'terrified' : 'ah') : m === 'O' ? 'oo' : m === 'E' ? 'ee' : scared ? 'terrified' : null;
  const eyes = scared ? 'terrified' : blink ? 'blink' : null;
  const H = RJ.head;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, transform: `translate(0px, ${-lift}px) scale(${1 + squash * 0.12}, ${1 - squash * 0.15})`, transformOrigin: '0 0'}}>
      {armEls(1)}
      {legEls(1)}
      {legEls(0)}
      <Piece src={`torso_${hoodK}.png`} piv={T.hip} at={hip} r={lean} />
      <div style={{position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', transform: `translate(${neck[0]}px, ${neck[1]}px) rotate(${headR}deg) translate(${-H.neck[0]}px, ${-H.neck[1]}px)`}}>
        <Img src={staticFile('rig/head.png')} style={{position: 'absolute', left: 0, top: 0}} />
        {eyes && <Img src={staticFile(`rig/eyes_${eyes}.png`)} style={{position: 'absolute', left: 0, top: 0}} />}
        {mouth && <Img src={staticFile(`rig/mouth_${mouth}.png`)} style={{position: 'absolute', left: 0, top: 0}} />}
      </div>
      {armEls(0)}
    </div>
  );
};

// world placement of the hip track: returns screen-free world x of the hip for a segment time
export const hipX = (seg: string, t: number) => walkPose(SEG[seg], t).hip[0];
