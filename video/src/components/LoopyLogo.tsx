import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../brand';

type Props = {
  size?: number;
  showWordmark?: boolean;
  dark?: boolean;
};

export const LoopyLogo: React.FC<Props> = ({
  size = 120,
  showWordmark = true,
  dark = false,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame, fps, config: {damping: 14, stiffness: 180}});
  const spin = interpolate(frame, [0, 30], [0, 1], {extrapolateRight: 'clamp'});
  const color = dark ? '#fbfbf8' : brand.accent;
  const pink = dark ? brand.pink : brand.pink;

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 24,
        transform: `scale(${pop})`,
      }}
    >
      <svg
        width={size}
        height={size}
        viewBox="0 0 24 24"
        fill="none"
        style={{
          transform: `rotate(${spin * 180}deg)`,
        }}
      >
        <path
          d="M6 12a6 6 0 0 1 12 0"
          stroke={color}
          strokeWidth="2"
          strokeLinecap="round"
        />
        <path
          d="M18 12a6 6 0 0 1-12 0"
          stroke={pink}
          strokeWidth="2"
          strokeLinecap="round"
        />
      </svg>
      {showWordmark && (
        <span
          style={{
            fontFamily: brand.sans,
            fontSize: size * 0.42,
            fontWeight: 600,
            letterSpacing: '-0.03em',
            color: dark ? brand.bg : brand.text,
          }}
        >
          loopy
        </span>
      )}
    </div>
  );
};
