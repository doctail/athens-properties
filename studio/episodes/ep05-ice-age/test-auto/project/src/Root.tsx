import React from 'react';
import {Composition} from 'remotion';
import {AutoScene} from './Scene';
import {WalkLoop} from './WalkLoop';
import cues from './cues.json';

const frames = Math.round(cues.duration * cues.fps);
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="auto-16x9" component={AutoScene} durationInFrames={frames} fps={cues.fps} width={1920} height={1080} defaultProps={{fmt: '16x9' as const}} />
    <Composition id="auto-9x16" component={AutoScene} durationInFrames={frames} fps={cues.fps} width={1080} height={1920} defaultProps={{fmt: '9x16' as const}} />
    <Composition id="walkloop" component={WalkLoop} durationInFrames={70} fps={30} width={1080} height={1080} />
  </>
);
