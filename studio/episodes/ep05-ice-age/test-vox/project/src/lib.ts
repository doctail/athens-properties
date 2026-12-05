// Pure functions of time only: every frame is computed from t, nothing is carried between frames.
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const prog = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
export const lerp = (a: number, b: number, x: number) => a + (b - a) * x;

export const ease = {
  out3: (x: number) => 1 - (1 - clamp(x)) ** 3,
  in3: (x: number) => clamp(x) ** 3,
  inOut: (x: number) => {
    x = clamp(x);
    return x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2;
  },
  expoOut: (x: number) => {
    x = clamp(x);
    return x >= 1 ? 1 : 1 - 2 ** (-10 * x);
  },
  backOut: (x: number) => {
    x = clamp(x);
    const c = 1.9;
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2;
  },
};

// closed-form damped spring, 0 -> 1 from t0 (overshoots, settles)
export const spring = (t: number, t0: number, f = 3.2, z = 0.42) => {
  if (t <= t0) return 0;
  const x = t - t0;
  const w = 2 * Math.PI * f;
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * x) * (Math.cos(wd * x) + ((z * w) / wd) * Math.sin(wd * x));
};

// impulse that decays (for shakes / squash): 0 before t0, damped sine after
export const kick = (t: number, t0: number, f = 7, decay = 6) =>
  t < t0 ? 0 : Math.exp(-(t - t0) * decay) * Math.sin((t - t0) * f * 2 * Math.PI);

export const hash = (n: number) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};
// smooth value noise in [-1, 1]
export const noise = (x: number, seed = 0) => {
  const i = Math.floor(x);
  const f = x - i;
  const u = f * f * (3 - 2 * f);
  return (hash(i + seed * 57.3) * (1 - u) + hash(i + 1 + seed * 57.3) * u) * 2 - 1;
};

// eased keyframes [[t, v], ...]
export const kf = (t: number, keys: [number, number][], e = ease.inOut) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i];
    const [t1, v1] = keys[i + 1];
    if (t <= t1) return lerp(v0, v1, e((t - t0) / (t1 - t0)));
  }
  return keys[keys.length - 1][1];
};
// log-space zoom keys (constant-rate dolly)
export const kfZoom = (t: number, keys: [number, number][], e = ease.inOut) =>
  Math.exp(kf(t, keys.map(([a, b]) => [a, Math.log(b)] as [number, number]), e));

// "boil": hand-drawn lines re-jitter every 3 frames (anidoodle look)
export const boil = (t: number, seed: number, amp = 1.4) => {
  const step = Math.floor(t * 10);
  return {
    x: (hash(step * 3.1 + seed) - 0.5) * 2 * amp,
    y: (hash(step * 7.7 + seed + 9) - 0.5) * 2 * amp,
    r: (hash(step * 1.3 + seed + 4) - 0.5) * 0.6,
  };
};

export const COL = {
  ink: '#3B2A1E',
  mustard: '#E3A72F',
  paper: '#F7F0E1',
  ice: '#BFE6F5',
  iceDeep: '#2F6F9E',
  blue: '#1F3A5F',
  red: '#D2452F',
  white: '#FFFFFF',
};

export type Fmt = '16x9' | '9x16';
export const pick = <T,>(fmt: Fmt, a: T, b: T) => (fmt === '16x9' ? a : b);
