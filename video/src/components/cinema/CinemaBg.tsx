import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {brand} from '../../brand';

type Mode = 'light' | 'dark' | 'pink' | 'teal';

export const CinemaBg: React.FC<{mode?: Mode; intensity?: number}> = ({
  mode = 'light',
  intensity = 1,
}) => {
  const frame = useCurrentFrame();
  const rot = interpolate(frame, [0, 300], [0, 40]);
  const drift = Math.sin(frame / 18) * 24;

  const stops =
    mode === 'dark'
      ? ['#050505', '#121018', '#1a1420']
      : mode === 'pink'
        ? ['#fff5fa', '#fce8f2', '#fbfbf8']
        : mode === 'teal'
          ? ['#eef6f9', '#e8f0fa', '#fbfbf8']
          : ['#fbfbf8', '#f5f2ee', '#f9f9f7'];

  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          background: `linear-gradient(${rot}deg, ${stops[0]} 0%, ${stops[1]} 45%, ${stops[2]} 100%)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          width: 1100,
          height: 1100,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${brand.accentGlow} 0%, transparent 68%)`,
          top: -380 + drift,
          right: -280,
          opacity: 0.55 * intensity,
          filter: 'blur(40px)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          width: 900,
          height: 900,
          borderRadius: '50%',
          background: `radial-gradient(circle, rgba(240,168,200,0.55) 0%, transparent 70%)`,
          bottom: -420 - drift * 0.6,
          left: -200,
          opacity: 0.5 * intensity,
          filter: 'blur(50px)',
        }}
      />
      <AbsoluteFill
        style={{
          backgroundImage:
            'radial-gradient(rgba(0,0,0,0.07) 1px, transparent 1px)',
          backgroundSize: '28px 28px',
          opacity: mode === 'dark' ? 0.15 : 0.35,
          transform: `translateY(${drift * 0.3}px)`,
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse at center, transparent 40%, rgba(0,0,0,0.18) 100%)',
          opacity: mode === 'dark' ? 0.5 : 0.2,
        }}
      />
    </AbsoluteFill>
  );
};
