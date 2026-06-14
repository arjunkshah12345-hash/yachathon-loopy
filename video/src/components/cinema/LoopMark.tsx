import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../../brand';
import {PUNCH} from '../../lib/motion';

export const LoopMark: React.FC<{size?: number; spin?: boolean}> = ({
  size = 200,
  spin = true,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: PUNCH});
  const r1 = spin ? interpolate(frame, [0, 45], [0, 360]) : 0;
  const r2 = spin ? interpolate(frame, [0, 45], [180, 540]) : 180;
  const glow = 0.4 + Math.sin(frame / 4) * 0.2;

  return (
    <div style={{transform: `scale(${pop * 1.1})`, filter: `drop-shadow(0 0 ${40 * glow}px ${brand.accentGlow})`}}>
      <svg width={size} height={size} viewBox="0 0 200 200">
        <g transform={`rotate(${r1} 100 100)`}>
          <path
            d="M 35 100 A 65 65 0 0 1 165 100"
            fill="none"
            stroke={brand.accent}
            strokeWidth="16"
            strokeLinecap="round"
          />
        </g>
        <g transform={`rotate(${r2} 100 100)`}>
          <path
            d="M 35 100 A 65 65 0 0 1 165 100"
            fill="none"
            stroke={brand.pinkHot}
            strokeWidth="16"
            strokeLinecap="round"
          />
        </g>
      </svg>
    </div>
  );
};
