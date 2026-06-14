import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {brand} from '../brand';

type Props = {
  children: React.ReactNode;
  dark?: boolean;
  accent?: boolean;
};

export const BrandFrame: React.FC<Props> = ({children, dark = false, accent = false}) => {
  const frame = useCurrentFrame();
  const drift = interpolate(frame % 120, [0, 60, 120], [0, 1, 0]);

  const bg = dark ? brand.bgDark : accent ? brand.pinkSoft : brand.bg;

  return (
    <AbsoluteFill
      style={{
        background: bg,
        fontFamily: brand.sans,
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          position: 'absolute',
          width: 900,
          height: 900,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${brand.accent}22 0%, transparent 70%)`,
          top: -200 + drift * 40,
          right: -180,
          pointerEvents: 'none',
        }}
      />
      <div
        style={{
          position: 'absolute',
          width: 700,
          height: 700,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${brand.pink}33 0%, transparent 70%)`,
          bottom: -240,
          left: -120 - drift * 30,
          pointerEvents: 'none',
        }}
      />
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
