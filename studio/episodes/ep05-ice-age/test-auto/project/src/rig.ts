// Dave's 2D walk rig: pure functions of time. Units = kit px of the AI puppet kit, ground y = 0, y down.
// Feet come from the footstep plan (steps.json); legs are solved by 2-bone IK from hip to ankle.
import plan from './steps.json';
import {clamp, ease} from './lib';

export type Step = {foot: number; tl: number; td: number; x0: number; x1: number};
export type Seg = {id: string; dir: number; t0: number; t1: number; lift: number; swing: number; init: number[]; u: number[]; steps: Step[]};
const P = plan as any;
export const SEG: Record<string, Seg> = Object.fromEntries(P.segments.map((s: Seg) => [s.id, s]));
const HZ = P.hz as number;

export const LEG = {thigh: 400, shin: 388, ankleH: 122, heel: -82, toe: 220, hipStand: 885}; // kit px (AI puppet kit)
const R = (LEG.thigh + LEG.shin) * 0.985;

export const uAt = (s: Seg, t: number) => {
  const x = (clamp(t, s.t0, s.t1) - s.t0) * HZ;
  const i = Math.min(s.u.length - 2, Math.floor(x));
  return s.u[i] + (s.u[i + 1] - s.u[i]) * (x - i);
};

const rot = (x: number, y: number, deg: number) => {
  const a = (deg * Math.PI) / 180;
  return [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
};
// ankle position for a foot whose flat-plant ankle x is X, rotated by th degrees about heel (th<0) or toe (th>0)
const ankleRot = (X: number, th: number) => {
  if (th < 0) {
    const hx = X + LEG.heel;
    const [dx, dy] = rot(-LEG.heel, -LEG.ankleH, th);
    return [hx + dx, dy];
  }
  const tx = X + LEG.toe;
  const [dx, dy] = rot(-LEG.toe, -LEG.ankleH, th);
  return [tx + dx, dy];
};

const HEEL_STRIKE = 0.11; // s, toe comes down after contact
const HEEL_OFF = 0.17; // s before lift, heel rises (pivot on toe)
const TH_OFF = 30; // deg at toe-off
const TH_ON = -16; // deg at heel strike

export type FootPose = {x: number; y: number; th: number; planted: boolean; land?: number};

export const footPose = (s: Seg, f: number, t: number): FootPose => {
  const st = s.steps.filter((k) => k.foot === f);
  let cur: Step | null = null;
  let next: Step | null = null;
  for (let i = 0; i < st.length; i++) {
    if (st[i].tl <= t) cur = st[i];
    else {
      next = st[i];
      break;
    }
  }
  if (cur && t < cur.td) {
    // swing
    const p = (t - cur.tl) / (cur.td - cur.tl);
    const [ax0, ay0] = ankleRot(cur.x0, TH_OFF);
    const [ax1, ay1] = ankleRot(cur.x1, TH_ON);
    const e = ease.inOut(p);
    const x = ax0 + (ax1 - ax0) * (0.15 * p + 0.85 * e);
    const lift = s.lift * Math.sin(Math.PI * Math.pow(p, 0.85)) * (Math.abs(cur.x1 - cur.x0) > 60 ? 1 : 0.5);
    const y = ay0 + (ay1 - ay0) * p - lift;
    // toe: drops from +30 to a slight toe-down at mid swing, then toe-up for the heel strike
    const th = p < 0.45 ? TH_OFF + (-4 - TH_OFF) * ease.out3(p / 0.45) : -4 + (TH_ON + 4) * ease.inOut((p - 0.45) / 0.55);
    return {x, y, th, planted: false};
  }
  const X = cur ? cur.x1 : s.init[f];
  let th = 0;
  if (cur && t - cur.td < HEEL_STRIKE) th = TH_ON * (1 - ease.out3((t - cur.td) / HEEL_STRIKE));
  if (next && t > next.tl - HEEL_OFF) th = TH_OFF * ease.in3(clamp((t - (next.tl - HEEL_OFF)) / HEEL_OFF)) ** 0.8;
  const [x, y] = ankleRot(X, th);
  return {x, y, th, planted: true, land: cur ? cur.td : undefined};
};

const hipHeightRaw = (s: Seg, t: number) => {
  const hx = uAt(s, t);
  let h = LEG.hipStand;
  for (const f of [0, 1]) {
    const fp = footPose(s, f, t);
    if (!fp.planted) continue;
    const dx = fp.x - hx;
    // hip height above ground reachable from this planted ankle (fp.y < 0: ankle above ground)
    h = Math.min(h, Math.sqrt(Math.max(0, R * R - dx * dx)) - fp.y);
  }
  return h;
};
// hip height above ground (smoothed over +-1.5 frames, pure in t) + a stylised walk bob
export const hipHeight = (s: Seg, t: number) => {
  const a = [-0.04, -0.02, 0, 0.02, 0.04].map((d) => hipHeightRaw(s, t + d));
  return (a[0] + 2 * a[1] + 3 * a[2] + 2 * a[3] + a[4]) / 9;
};

// 2-bone IK, knee forward (+x)
export const ik = (hx: number, hy: number, ax: number, ay: number) => {
  const L1 = LEG.thigh;
  const L2 = LEG.shin;
  let dx = ax - hx;
  let dy = ay - hy;
  let d = Math.hypot(dx, dy);
  const dm = (L1 + L2) * 0.9995;
  if (d > dm) {
    dx *= dm / d;
    dy *= dm / d;
    d = dm;
  }
  const a = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
  const base = Math.atan2(dy, dx);
  // two solutions base +- a; choose the one with the knee in front (larger x)
  const k1 = [hx + L1 * Math.cos(base - a), hy + L1 * Math.sin(base - a)];
  const k2 = [hx + L1 * Math.cos(base + a), hy + L1 * Math.sin(base + a)];
  const knee = k1[0] > k2[0] ? k1 : k2;
  return {knee, ankle: [hx + dx, hy + dy]};
};

// full pose of a walk segment at time t (track coordinates: x along the walk, y up negative, ground 0)
export type DavePose = {hip: [number, number]; feet: FootPose[]; lean: number; bob: number; u: number};
export const walkPose = (s: Seg, t: number): DavePose => {
  const u = uAt(s, t);
  const h = hipHeight(s, t);
  const feet = [footPose(s, 0, t), footPose(s, 1, t)];
  // speed for lean
  const v = (uAt(s, t + 0.02) - uAt(s, t - 0.02)) / 0.04;
  const lean = 3 * clamp(v / 900, 0, 1.6);
  return {hip: [u, -h], feet, lean, bob: LEG.hipStand - h, u};
};
