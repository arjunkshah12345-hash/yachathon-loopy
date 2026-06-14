import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../../brand';

export const ShipCheckMotion: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 12, stiffness: 200}});
  const check = spring({frame: frame - 8, fps, config: {damping: 14, stiffness: 180}});
  const dash = interpolate(check, [0, 1], [120, 0]);

  return (
    <svg width={260} height={260} viewBox="0 0 260 260" style={{transform: `scale(${pop})`}}>
      <circle cx={130} cy={130} r={100} fill={brand.pinkSoft} />
      <path
        d="M 75 130 L 110 165 L 185 85"
        fill="none"
        stroke={brand.accent}
        strokeWidth={16}
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray={120}
        strokeDashoffset={dash}
      />
    </svg>
  );
};
