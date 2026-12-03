import React from 'react';
import { Composition, Still } from 'remotion';
import { SamplePilot, SAMPLE_PILOT_DURATION_FRAMES } from './compositions/SamplePilot';
import { SampleCover } from './compositions/SamplePilot';

export const VIDEO_WIDTH = 1080;
export const VIDEO_HEIGHT = 1920;
export const VIDEO_FPS = 30;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="SamplePilot"
        component={SamplePilot}
        durationInFrames={SAMPLE_PILOT_DURATION_FRAMES}
        fps={VIDEO_FPS}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
      />
      <Still
        id="SampleCover"
        component={SampleCover}
        width={VIDEO_WIDTH}
        height={VIDEO_HEIGHT}
      />
    </>
  );
};
