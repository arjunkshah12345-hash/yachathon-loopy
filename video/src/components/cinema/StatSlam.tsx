import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../../brand';
import {PUNCH} from '../../lib/motion';

type Props = {value: string; label: string; delay?: number};

export const StatSlam: React.FC<Props> = ({value, label, delay = 0}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - delay, fps, config: PUNCH});

  return (
    <div style={{textAlign: 'center', transform: `scale(${interpolate(s, [0, 1], [1.8, 1])})`, opacity: s}}>
      <div
        style={{
          fontFamily: brand.serif,
          fontSize: 120,
          lineHeight: 1,
          letterSpacing: '-0.04em',
          background: `linear-gradient(135deg, ${brand.accent}, ${brand.pinkHot})`,
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
        }}
      >
        {value}
      </div>
      <div
        style={{
          marginTop: 12,
          fontFamily: brand.mono,
          fontSize: 16,
          letterSpacing: '0.14em',
          textTransform: 'uppercase',
          color: brand.textSecondary,
        }}
      >
        {label}
      </div>
    </div>
  );
};
