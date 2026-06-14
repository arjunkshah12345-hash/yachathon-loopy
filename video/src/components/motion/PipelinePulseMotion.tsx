import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {brand} from '../../brand';

export const PipelinePulseMotion: React.FC<{width?: number}> = ({width = 800}) => {
  const frame = useCurrentFrame();
  const x = interpolate(frame % 60, [0, 60], [80, width - 80]);
  const scale = 1 + Math.sin(frame / 5) * 0.15;

  return (
    <svg width={width} height={120} viewBox={`0 0 ${width} 120`}>
      <line x1="60" y1="60" x2={width - 60} y2="60" stroke="rgba(0,0,0,0.12)" strokeWidth="6" strokeLinecap="round" />
      <circle cx={x} cy={60} r={18 * scale} fill={brand.accent} />
      <circle cx={x} cy={60} r={32 * scale} fill={`${brand.accent}33`} />
    </svg>
  );
};
