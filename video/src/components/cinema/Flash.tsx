import React from 'react';
import {AbsoluteFill} from 'remotion';
import {flashOpacity} from '../../lib/motion';
import {useCurrentFrame} from 'remotion';

export const Flash: React.FC<{at?: number}> = ({at = 0}) => {
  const frame = useCurrentFrame();
  const o = flashOpacity(frame, at, 8);
  if (o <= 0) return null;
  return (
    <AbsoluteFill
      style={{
        background: '#fff',
        opacity: o,
        mixBlendMode: 'overlay',
        pointerEvents: 'none',
      }}
    />
  );
};
