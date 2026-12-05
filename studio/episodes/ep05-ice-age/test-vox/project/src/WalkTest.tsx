import {useAssets} from './assets';
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {DaveSide} from './Dave';
import {SEG, walkPose} from './rig';

// Isolated walk cycle on a neutral ground: camera locked on the hip, ground ticks scroll with the track.
// 3 cycles of the steady walk (period 2 x 0.52 s) -> seamless loop.
export const WalkTest: React.FC<{t0?: number}> = ({t0 = 2.08}) => {
  useAssets();
  const f = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const t = t0 + f / fps;
  const s = SEG.w1;
  const pose = walkPose(s, t);
  const sc = 0.78;
  const gx = W * 0.5;
  const gy = H * 0.86;
  const ticks = [];
  const sp = 98.8;
  const off = ((pose.u % sp) + sp) % sp;
  for (let k = -12; k <= 12; k++) {
    const x = gx + (k * sp - off) * sc;
    ticks.push(<line key={k} x1={x} y1={gy} x2={x - 18} y2={gy + 26} stroke="#B9A98F" strokeWidth={4} />);
  }
  return (
    <AbsoluteFill style={{background: '#EFE6D3'}}>
      <svg width={W} height={H} style={{position: 'absolute'}}>
        <rect x={0} y={gy} width={W} height={H - gy} fill="#E2D5BB" />
        <line x1={0} y1={gy} x2={W} y2={gy} stroke="#8A7A62" strokeWidth={3} />
        {ticks}
      </svg>
      <DaveSide pose={pose} x={gx} y={gy} s={sc} />
    </AbsoluteFill>
  );
};
