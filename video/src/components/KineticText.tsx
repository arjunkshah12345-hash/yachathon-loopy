import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../brand';

type Props = {
  eyebrow?: string;
  title: string;
  subtitle?: string;
  align?: 'left' | 'center';
  dark?: boolean;
  serif?: boolean;
};

export const KineticText: React.FC<Props> = ({
  eyebrow,
  title,
  subtitle,
  align = 'center',
  dark = false,
  serif = true,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame, fps, config: {damping: 18, stiffness: 200}});
  const y = interpolate(enter, [0, 1], [48, 0]);
  const opacity = interpolate(enter, [0, 1], [0, 1]);

  const textColor = dark ? brand.bg : brand.text;
  const subColor = dark ? 'rgba(251,251,248,0.72)' : brand.textSecondary;

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: align === 'center' ? 'center' : 'flex-start',
        textAlign: align,
        gap: 20,
        padding: '0 120px',
        transform: `translateY(${y}px)`,
        opacity,
        maxWidth: 1400,
      }}
    >
      {eyebrow && (
        <span
          style={{
            fontFamily: brand.mono,
            fontSize: 18,
            letterSpacing: '0.14em',
            textTransform: 'uppercase',
            color: brand.accent,
          }}
        >
          {eyebrow}
        </span>
      )}
      <h1
        style={{
          margin: 0,
          fontFamily: serif ? brand.serif : brand.sans,
          fontSize: serif ? 92 : 72,
          fontWeight: 400,
          lineHeight: 1.02,
          letterSpacing: '-0.03em',
          color: textColor,
          textWrap: 'balance',
        }}
      >
        {title}
      </h1>
      {subtitle && (
        <p
          style={{
            margin: 0,
            fontFamily: brand.sans,
            fontSize: 32,
            lineHeight: 1.45,
            color: subColor,
            maxWidth: 900,
          }}
        >
          {subtitle}
        </p>
      )}
    </div>
  );
};
