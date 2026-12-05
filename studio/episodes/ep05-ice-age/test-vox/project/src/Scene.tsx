import {useAssets} from './assets';
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import cues from './cues.json';
import {clamp, ease, hash, prog, Fmt} from './lib';
import {MapShot} from './MapShot';
import {SteppeShot} from './SteppeShot';
import {Grain} from './Ui';

const EV = cues.ev as Record<string, number>;
const WIPE = 0.38;

// torn paper edge sweeping right -> left: the steppe page is revealed under the map page
const tornWipe = (p: number, W: number, H: number) => {
  const x = W * (1.08 - 1.25 * p);
  const pts: string[] = [`${W + 50},-50`];
  for (let i = 0; i <= 40; i++) {
    const y = -50 + ((H + 100) * i) / 40;
    const j = (hash(i * 3.7) - 0.5) * 70 + Math.sin(i * 0.9) * 25;
    pts.push(`${(x + j + (y / H) * 90).toFixed(1)},${y.toFixed(1)}`);
  }
  pts.push(`${W + 50},${H + 50}`);
  return pts.join(' ');
};

export const VoxScene: React.FC<{fmt: Fmt}> = ({fmt}) => {
  useAssets();
  const f = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const t = f / fps;
  const p = clamp((t - EV.cut) / WIPE);
  const showMap = t < EV.cut + WIPE;
  const showSteppe = t >= EV.cut;
  const poly = tornWipe(ease.inOut(p), W, H);
  return (
    <AbsoluteFill style={{background: '#EFE6D3', overflow: 'hidden'}}>
      {showMap && <MapShot t={t} fmt={fmt} W={W} H={H} />}
      {showSteppe && (
        <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, clipPath: p < 1 ? `polygon(${poly.split(' ').map((q) => q.split(',').map((v) => v + 'px').join(' ')).join(',')})` : undefined}}>
          <SteppeShot t={t} fmt={fmt} W={W} H={H} />
        </div>
      )}
      {showSteppe && p < 1 && (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
          <polyline points={poly.split(' ').slice(1, -1).join(' ')} fill="none" stroke="#FFFDF6" strokeWidth={14} strokeLinejoin="round" />
          <polyline points={poly.split(' ').slice(1, -1).join(' ')} fill="none" stroke="rgba(60,40,20,0.25)" strokeWidth={4} transform="translate(-8 0)" />
        </svg>
      )}
      <Grain t={t} W={W} H={H} Img={Img} src={(k: number) => staticFile(`tex/grain${k}.png`)} />
      {/* soft vignette like a page under a lamp */}
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(60,40,20,0.22) 100%)'}} />
    </AbsoluteFill>
  );
};
