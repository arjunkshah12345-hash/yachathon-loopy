import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../../brand';

export const LoopIconMotion: React.FC<{size?: number}> = ({size = 360}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 14, stiffness: 180}});
  const rot1 = interpolate(frame, [0, 90], [0, 360]);
  const rot2 = interpolate(frame, [0, 90], [180, 540]);

  return (
    <svg width={size} height={size} viewBox="0 0 200 200" style={{transform: `scale(${pop})`}}>
      <g transform={`rotate(${rot1} 100 100)`}>
        <path
          d="M 40 100 A 60 60 0 0 1 160 100"
          fill="none"
          stroke={brand.accent}
          strokeWidth="14"
          strokeLinecap="round"
        />
      </g>
      <g transform={`rotate(${rot2} 100 100)`}>
        <path
          d="M 40 100 A 60 60 0 0 1 160 100"
          fill="none"
          stroke={brand.pink}
          strokeWidth="14"
          strokeLinecap="round"
        />
      </g>
    </svg>
  );
};
