import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../brand';

type Props = {
  value: string;
  label: string;
  accent?: boolean;
};

export const StatFlash: React.FC<Props> = ({value, label, accent = false}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 12, stiffness: 220}});

  return (
    <div
      style={{
        textAlign: 'center',
        transform: `scale(${pop})`,
        opacity: pop,
      }}
    >
      <div
        style={{
          fontFamily: brand.serif,
          fontSize: 140,
          lineHeight: 1,
          color: accent ? brand.accent : brand.text,
          letterSpacing: '-0.04em',
        }}
      >
        {value}
      </div>
      <div
        style={{
          marginTop: 16,
          fontFamily: brand.mono,
          fontSize: 20,
          letterSpacing: '0.12em',
          textTransform: 'uppercase',
          color: brand.textSecondary,
        }}
      >
        {label}
      </div>
    </div>
  );
};
