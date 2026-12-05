import React from 'react';
import {Composition, continueRender, delayRender, staticFile} from 'remotion';
import {AliveScene} from './Scene';
import cues from './cues.json';

// load the two faces once (display + hand) before any frame is captured
const handle = delayRender('fonts', {timeoutInMilliseconds: 120000});
Promise.all(
  [
    ['Luckiest', 'fonts/LuckiestGuy-Regular.ttf'],
    ['Marker', 'fonts/PermanentMarker-Regular.ttf'],
  ].map(([name, file]) => new FontFace(name, `url(${staticFile(file)})`).load().then((f) => (document as any).fonts.add(f))),
)
  .catch((e) => console.error('font load failed', e))
  .finally(() => continueRender(handle));

const frames = Math.round(cues.duration * cues.fps);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="alive-16x9" component={AliveScene} durationInFrames={frames} fps={cues.fps} width={1920} height={1080} defaultProps={{fmt: '16x9' as const}} />
    <Composition id="alive-9x16" component={AliveScene} durationInFrames={frames} fps={cues.fps} width={1080} height={1920} defaultProps={{fmt: '9x16' as const}} />
  </>
);
