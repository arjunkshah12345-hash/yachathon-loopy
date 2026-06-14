import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../../brand';

const BARS = [
  {x: 100, color: brand.accent, delay: 0},
  {x: 250, color: brand.pink, delay: 5},
  {x: 400, color: brand.accentBlue, delay: 10},
];

export const CompressBarsMotion: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  return (
    <svg width={500} height={320} viewBox="0 0 500 320">
      {BARS.map((bar) => {
        const shrink = spring({
          frame: frame - bar.delay,
          fps,
          config: {damping: 16, stiffness: 120},
        });
        const w = interpolate(shrink, [0, 1], [80, 30]);
        return (
          <rect
            key={bar.x}
            x={bar.x - w / 2}
            y={40}
            width={w}
            height={240}
            rx={8}
            fill={bar.color}
          />
        );
      })}
    </svg>
  );
};
