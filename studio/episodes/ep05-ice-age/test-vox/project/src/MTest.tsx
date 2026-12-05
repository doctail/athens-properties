import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Mammoth, MAMMOTH_STRIDE} from './Mammoth';
export const MTest: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#E4ECE6'}}>
      <svg width={1920} height={1080}>
        {[0, 1, 2].map((i) => (
          <g key={i} transform={`translate(${380 + i * 600} 1000) scale(0.3)`}>
            <Mammoth d={(f / 30) * 300 + (i * MAMMOTH_STRIDE) / 3} trunkRot={i === 2 ? 100 : 0} headRot={i === 2 ? 6 : 0} blink={i === 1} />
          </g>
        ))}
        <g transform="translate(960 420) scale(0.12)"><Mammoth d={f * 10} tint="#76665A" /></g>
      </svg>
    </AbsoluteFill>
  );
};
