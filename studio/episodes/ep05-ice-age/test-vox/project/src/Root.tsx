import React from 'react';
import {Composition} from 'remotion';
import {WalkTest} from './WalkTest';
import {VoxScene} from './Scene';
import {MTest} from './MTest';
import cues from './cues.json';

const frames = Math.round(cues.duration * cues.fps);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="vox-16x9" component={VoxScene} durationInFrames={frames} fps={cues.fps} width={1920} height={1080} defaultProps={{fmt: '16x9' as const}} />
    <Composition id="vox-9x16" component={VoxScene} durationInFrames={frames} fps={cues.fps} width={1080} height={1920} defaultProps={{fmt: '9x16' as const}} />
    <Composition id="mtest" component={MTest} durationInFrames={30} fps={30} width={1920} height={1080} />
    <Composition id="walkcycle" component={WalkTest} durationInFrames={94} fps={30} width={1080} height={1080} defaultProps={{t0: 2.08}} />
  </>
);
