import React from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../../brand';
import {PUNCH, slam, slamBlur, slamScale, slamY} from '../../lib/motion';

type Props = {
  children: string;
  delay?: number;
  size?: number;
  dark?: boolean;
  accent?: boolean;
  mono?: boolean;
  align?: 'left' | 'center';
};

export const SlamText: React.FC<Props> = ({
  children,
  delay = 0,
  size = 148,
  dark = false,
  accent = false,
  mono = false,
  align = 'center',
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = slam(frame, fps, delay, PUNCH);

  return (
    <div
      style={{
        transform: `translateY(${slamY(s, 100)}px) scale(${slamScale(s, 1.7)})`,
        filter: `blur(${slamBlur(s, 32)}px)`,
        opacity: s,
        fontFamily: mono ? brand.mono : brand.serif,
        fontSize: size,
        fontWeight: 400,
        lineHeight: 0.92,
        letterSpacing: mono ? '-0.04em' : '-0.035em',
        color: accent ? brand.accent : dark ? brand.textOnDark : brand.text,
        textAlign: align,
        textWrap: 'balance',
        maxWidth: 1500,
      }}
    >
      {children}
    </div>
  );
};
