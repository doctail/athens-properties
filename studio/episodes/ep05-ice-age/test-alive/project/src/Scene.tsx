import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import cues from './cues.json';
import {Fmt, pick, kf, kfZoom, spring, kick, prog, ease, clamp, noise} from './lib';
import {Plane, KitImg, Puppet, Overlay, blinkIdx, alivePose, Cam, Pose} from './stage';
import {Snow, Wind, Puff, wind} from './fx';
import {IceCard, NoteStamp, Warmth, CottonLabel, YearsAgo, Question, Title} from './hud';

const EV = cues.ev as Record<string, number>;
const CUT = cues.cuts;
const BLINKS = cues.blinks;
const CHAT = cues.chatter as [number, number][];

// ---------------------------------------------------------------- camera per shot & format
type CamKeys = {cx: [number, number][]; cy: [number, number][]; z: [number, number][]};
const CAMS: Record<string, Record<Fmt, CamKeys>> = {
  s002: {
    '16x9': {cx: [[0, 1382], [4.9, 1400]], cy: [[0, 1450], [3.45, 1360], [4.9, 1345]], z: [[0, 0.78], [3.45, 0.9], [4.9, 0.94]]},
    '9x16': {cx: [[0, 1382], [4.9, 1390]], cy: [[0, 1180], [3.45, 1230], [4.9, 1240]], z: [[0, 1.0], [3.45, 1.07], [4.9, 1.1]]},
  },
  s001: {
    '16x9': {cx: [[4.6, 1160], [9.94, 1010]], cy: [[4.6, 1420], [9.94, 1395]], z: [[4.6, 0.85], [9.94, 0.98]]},
    '9x16': {cx: [[4.6, 790], [9.94, 760]], cy: [[4.6, 1200], [9.94, 1260]], z: [[4.6, 1.05], [9.94, 1.16]]},
  },
  s003: {
    '16x9': {cx: [[9.94, 1380], [12.15, 1520]], cy: [[9.94, 1400], [12.15, 1380]], z: [[9.94, 0.8], [12.15, 0.84]]},
    '9x16': {cx: [[9.94, 1300], [10.3, 1330], [12.15, 1420]], cy: [[9.94, 1190], [12.15, 1180]], z: [[9.94, 0.96], [12.15, 1.0]]},
  },
  s004: {
    '16x9': {cx: [[12.15, 1380], [16.8, 1380]], cy: [[12.15, 1330], [12.45, 1320], [16.8, 1300]], z: [[12.15, 0.98], [12.45, 0.78], [16.8, 0.83]]},
    '9x16': {cx: [[12.15, 1380], [16.8, 1380]], cy: [[12.15, 1250], [12.45, 1120], [16.8, 1170]], z: [[12.15, 1.25], [12.45, 1.03], [16.8, 1.1]]},
  },
  s005: {
    '16x9': {cx: [[16.5, 1376], [20.63, 1480], [23.4, 1500]], cy: [[16.5, 1300], [23.4, 1330]], z: [[16.5, 0.72], [20.63, 0.8], [23.4, 0.84]]},
    '9x16': {cx: [[16.5, 1000], [17.4, 1060], [19.3, 1880], [23.4, 1960]], cy: [[16.5, 1190], [23.4, 1200]], z: [[16.5, 1.0], [23.4, 1.06]]},
  },
};

const camAt = (shot: string, fmt: Fmt, t: number): Cam => {
  const k = CAMS[shot][fmt];
  // handheld drift: a few px of slow noise so nothing is ever perfectly still
  const hx = noise(t * 0.7, 11) * 10;
  const hy = noise(t * 0.6, 23) * 7;
  return {cx: kf(t, k.cx) + hx, cy: kf(t, k.cy) + hy, z: kfZoom(t, k.z)};
};
const cam0Of = (shot: string, fmt: Fmt): Cam => {
  const k = CAMS[shot][fmt];
  return {cx: k.cx[0][1], cy: k.cy[0][1], z: k.z[0][1]};
};

// global shake (screen px) on the big hits
const shakeAt = (t: number) => {
  const s = kick(t, EV.slam, 13, 9) * 16 + kick(t, EV.stamp + 0.1, 15, 11) * 10 + kick(t, EV.years1, 13, 10) * 7 + kick(t, EV.title, 12, 8) * 14;
  return {x: s, y: s * 0.6};
};

const chatterIdx = (t: number) => {
  for (const [a, b] of CHAT) {
    if (t >= a && t < b) {
      const ph = (t - a) / 0.125;
      const open = ph % 1 < 0.5;
      return open ? (Math.floor(ph) % 3 === 1 ? 2 : 3) : 0;
    }
  }
  return -1;
};

// ---------------------------------------------------------------- shots
type ShotProps = {t: number; fmt: Fmt; W: number; H: number};

const Layers: React.FC<ShotProps & {shot: string; near?: boolean; children?: React.ReactNode; front?: React.ReactNode}> = ({
  t, fmt, W, H, shot, near = true, children, front,
}) => {
  const cam = camAt(shot, fmt, t);
  const cam0 = cam0Of(shot, fmt);
  return (
    <AbsoluteFill>
      <Plane cam={cam} cam0={cam0} f={0.55} W={W} H={H}>
        <KitImg shot={shot} k="far" />
      </Plane>
      <Plane cam={cam} cam0={cam0} f={1} W={W} H={H}>
        <KitImg shot={shot} k="mid" />
        {children}
      </Plane>
      {near ? (
        <Plane cam={cam} cam0={cam0} f={1.45} W={W} H={H}>
          <KitImg shot={shot} k="near" />
        </Plane>
      ) : null}
      {front ? (
        <Plane cam={cam} cam0={cam0} f={1.12} W={W} H={H}>
          {front}
        </Plane>
      ) : null}
      <Snow t={t} W={W} H={H} camX={cam.cx * cam.z} />
    </AbsoluteFill>
  );
};

const Shot1: React.FC<ShotProps> = (p) => {
  const {t} = p;
  const pose = alivePose(t, 1, 0.8);
  return (
    <Layers {...p} shot="s002">
      <Puppet shot="s002" k="dave" pose={{...pose, dy: (pose.dy ?? 0) - 18 * Math.max(0, kick(t, EV.slam, 4, 7))}} />
    </Layers>
  );
};

const Shot2: React.FC<ShotProps> = (p) => {
  const {t} = p;
  const shiver = 0.15 + 0.85 * ease.out3(prog(t, EV.shiverOn, EV.shiverOn + 0.5));
  const base = alivePose(t, 2, shiver);
  const gust = ease.inOut(prog(t, EV.gust, EV.gust + 0.9));
  const hop = spring(t, EV.hop, 3, 0.35) - spring(t, EV.hop + 0.18, 3, 0.35);
  const stampFlinch = Math.max(0, kick(t, EV.stamp + 0.1, 5, 8));
  const pose: Pose = {
    ...base,
    skew: -gust * (2 + 1.2 * Math.sin(t * 11)),
    rot: (base.rot ?? 0) + gust * 1.2,
    dy: (base.dy ?? 0) - hop * 34 - stampFlinch * 14,
    sy: (base.sy ?? 1) * (1 - stampFlinch * 0.04),
  };
  return (
    <Layers {...p} shot="s001">
      <Puppet shot="s001" k="dave" pose={pose}>
        <Overlay shot="s001" parent="dave" k="face_blink" idx={blinkIdx(t, BLINKS)} />
      </Puppet>
      <Puff t={t} t0={6.0} x={800} y={1095} dir={1} scale={0.6} />
      <Puff t={t} t0={8.1} x={800} y={1095} dir={1} scale={0.6} />
    </Layers>
  );
};

const Shot3: React.FC<ShotProps> = (p) => {
  const {t} = p;
  const run = Math.abs(Math.sin((t - EV.coatFly) * Math.PI * 2.4));
  const pose: Pose = {...alivePose(t, 3, 0.4), dy: -run * 22, rot: Math.sin((t - EV.coatFly) * Math.PI * 2.4) * 1.6};
  const fp = prog(t, EV.coatFly, EV.coatFly + 1.45);
  const e = ease.in3(fp) * 0.75 + fp * 0.25;
  const coat: Pose = {dx: -240 + e * 1700, dy: 60 - e * 760 + Math.sin(fp * 9) * 30, rot: e * 280, sx: 1 + e * 0.35, sy: 1 + e * 0.35 + Math.sin(t * 22) * 0.04, px: 0.5, py: 0.5};
  return (
    <Layers {...p} shot="s003">
      <Puppet shot="s003" k="dave" pose={pose} />
      <Puppet shot="s003" k="coat" pose={coat} />
    </Layers>
  );
};

const Shot4: React.FC<ShotProps> = (p) => {
  const {t} = p;
  const pose = alivePose(t, 4, 0.55, 0.6);
  const ci = chatterIdx(t);
  const shake = ci >= 0 ? noise(t * 40, 9) * 3 : 0;
  return (
    <Layers {...p} shot="s004" near={false}>
      <Puppet shot="s004" k="dave" pose={{...pose, dx: (pose.dx ?? 0) + shake}}>
        <Overlay shot="s004" parent="dave" k="mouth_chatter" idx={ci > 0 ? ci : -1} />
        <Overlay shot="s004" parent="dave" k="face_blink" idx={blinkIdx(t, BLINKS)} />
      </Puppet>
      <Puff t={t} t0={EV.puff1} x={1300} y={1530} dir={-1} scale={1.3} />
      <Puff t={t} t0={EV.puff2} x={1470} y={1530} dir={1} scale={1.3} />
      <Puff t={t} t0={EV.puff3} x={1300} y={1530} dir={-1} scale={1.3} />
    </Layers>
  );
};

const Shot5: React.FC<ShotProps> = (p) => {
  const {t} = p;
  const lt = t - EV.whip;
  const run = Math.abs(Math.sin(lt * Math.PI * 2.8));
  const dave: Pose = {...alivePose(t, 5, 0.3), dx: -ease.inOut(prog(t, EV.whip, 23.4)) * 380, dy: -run * 26, rot: Math.sin(lt * Math.PI * 2.8) * 3};
  const fp = prog(t, EV.coatToCam, EV.coatToCam + 2.3);
  const e = ease.in3(fp);
  const coat: Pose = {dx: -e * 1150 + Math.sin(lt * 3) * 25, dy: -e * 650 + Math.sin(lt * 4.1) * 20, rot: -e * 75 + Math.sin(lt * 2.2) * 6, sx: 1 + e * 1.8, sy: 1 + e * 1.8 + Math.sin(t * 19) * 0.03, px: 0.5, py: 0.5};
  return (
    <Layers {...p} shot="s005" front={<Puppet shot="s005" k="coat" pose={coat} />}>
      <Puppet shot="s005" k="dave" pose={dave} />
    </Layers>
  );
};

// ---------------------------------------------------------------- transitions (whip pans: both shots on screen)
const Whip: React.FC<{t: number; tc: number; W: number; A: React.ReactNode; B: React.ReactNode}> = ({t, tc, W, A, B}) => {
  const p = prog(t, tc - 0.14, tc + 0.12);
  const x = ease.inOut(p);
  const blur = Math.sin(Math.PI * p) * 26;
  return (
    <AbsoluteFill style={{filter: blur > 0.5 ? `url(#hblur)` : undefined}}>
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <filter id="hblur">
          <feGaussianBlur stdDeviation={`${blur} 0`} />
        </filter>
      </svg>
      <AbsoluteFill style={{transform: `translateX(${-x * W}px)`}}>{A}</AbsoluteFill>
      <AbsoluteFill style={{transform: `translateX(${(1 - x) * W}px)`}}>{B}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const AliveScene: React.FC<{fmt: Fmt}> = ({fmt}) => {
  const frame = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const t = frame / fps;
  const sp = {t, fmt, W, H};
  const sh = shakeAt(t);

  let world: React.ReactNode;
  if (t < CUT[1] - 0.14) world = <Shot1 {...sp} />;
  else if (t < CUT[1] + 0.12) world = <Whip t={t} tc={CUT[1]} W={W} A={<Shot1 {...sp} />} B={<Shot2 {...sp} />} />;
  else if (t < CUT[2]) world = <Shot2 {...sp} />;
  else if (t < CUT[3]) world = <Shot3 {...sp} />;
  else if (t < CUT[4] - 0.14) world = <Shot4 {...sp} />;
  else if (t < CUT[4] + 0.12) world = <Whip t={t} tc={CUT[4]} W={W} A={<Shot4 {...sp} />} B={<Shot5 {...sp} />} />;
  else world = <Shot5 {...sp} />;

  return (
    <AbsoluteFill style={{background: '#cfe6f2', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translate(${sh.x}px, ${sh.y}px) scale(${1 + Math.abs(sh.x) * 0.0015})`}}>
        {world}
        <Wind t={t} W={W} H={H} yMin={pick(fmt, 0.1, 0.25)} yMax={pick(fmt, 0.8, 0.75)} />
      </AbsoluteFill>
      {/* HUD layer (screen space) */}
      <AbsoluteFill style={{transform: `translate(${sh.x * 0.5}px, ${sh.y * 0.5}px)`}}>
        {t < CUT[1] + 0.1 ? <IceCard t={t} fmt={fmt} ev={EV} /> : null}
        {t >= CUT[1] - 0.2 && t < CUT[2] + 0.1 ? <NoteStamp t={t} fmt={fmt} ev={EV} /> : null}
        <Warmth t={t} fmt={fmt} ev={EV} />
        {t >= CUT[3] ? <CottonLabel t={t} fmt={fmt} ev={EV} /> : null}
        {t >= CUT[3] ? <YearsAgo t={t} fmt={fmt} ev={EV} /> : null}
        {t >= CUT[4] ? <Question t={t} fmt={fmt} ev={EV} /> : null}
        <Title t={t} fmt={fmt} ev={EV} W={W} H={H} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
