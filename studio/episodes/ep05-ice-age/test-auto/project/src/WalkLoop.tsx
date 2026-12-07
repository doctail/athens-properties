// isolated walk cycle on a neutral ground: 2 steady cycles of w1 (2 x 1.16 s), camera locked on the hip
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {useAssets} from './assets';
import {DaveRig} from './Dave';
import {walkPose} from './rig';
import {SEG} from './rig';

export const WalkLoop: React.FC = () => {
  useAssets();
  const f = useCurrentFrame();
  const t = 3.0 + f / 30;
  const u = walkPose(SEG.w1, t).hip[0];
  const S = 0.42;
  const ticks = [];
  for (let k = -10; k < 30; k++) {
    const x = 540 + (k * 300 - u) * S;
    if (x > -50 && x < 1130) ticks.push(<div key={k} style={{position: 'absolute', left: x, top: 905, width: 4, height: 26, background: '#9A8A70'}} />);
  }
  return (
    <AbsoluteFill style={{background: '#F2ECDF'}}>
      <div style={{position: 'absolute', left: 0, top: 900, width: 1080, height: 4, background: '#9A8A70'}} />
      {ticks}
      <div style={{position: 'absolute', left: 0, top: 0, transformOrigin: '0 0', transform: `translate(540px, 900px) scale(${S})`}}>
        <DaveRig seg="w1" t={t} face="calm" lift={0} squash={0} look={0} shiver={0} />
      </div>
    </AbsoluteFill>
  );
};
