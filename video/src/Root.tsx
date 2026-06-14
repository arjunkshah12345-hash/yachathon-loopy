import React from 'react';
import {Composition} from 'remotion';
import {launchVideoConfig} from './LaunchVideo';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id={launchVideoConfig.id}
        component={launchVideoConfig.component}
        durationInFrames={launchVideoConfig.durationInFrames}
        fps={launchVideoConfig.fps}
        width={launchVideoConfig.width}
        height={launchVideoConfig.height}
      />
    </>
  );
};
