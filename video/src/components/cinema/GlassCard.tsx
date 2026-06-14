import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../../brand';
import {PUNCH} from '../../lib/motion';

type Props = {
  title: string;
  tag: string;
  delay?: number;
  accent?: string;
};

export const GlassCard: React.FC<Props> = ({
  title,
  tag,
  delay = 0,
  accent = brand.accent,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - delay, fps, config: PUNCH});

  return (
    <div
      style={{
        width: 380,
        padding: '36px 32px',
        borderRadius: 20,
        background: 'rgba(255,255,255,0.72)',
        backdropFilter: 'blur(20px)',
        border: '1px solid rgba(255,255,255,0.9)',
        boxShadow: '0 24px 60px rgba(0,0,0,0.08), inset 0 1px 0 rgba(255,255,255,1)',
        transform: `translateY(${interpolate(s, [0, 1], [60, 0])}px) scale(${interpolate(s, [0, 1], [0.85, 1])})`,
        opacity: s,
      }}
    >
      <div
        style={{
          width: 48,
          height: 6,
          borderRadius: 99,
          background: accent,
          marginBottom: 20,
        }}
      />
      <div style={{fontFamily: brand.sans, fontSize: 32, fontWeight: 700, color: brand.text}}>
        {title}
      </div>
      <div style={{marginTop: 10, fontFamily: brand.mono, fontSize: 15, color: brand.textSecondary}}>
        {tag}
      </div>
    </div>
  );
};
