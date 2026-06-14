import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {brand} from '../../brand';
import {CinemaBg} from './CinemaBg';
import {SlamText} from './SlamText';

const STEPS = [
  'Tavily',
  'Firecrawl',
  'SuperCompress',
  'Codex',
  'QA',
  'GitHub',
  'Gmail',
];

export const PipelineBlitz: React.FC = () => {
  const frame = useCurrentFrame();
  const stepLen = 12;
  const idx = Math.min(STEPS.length - 1, Math.floor(frame / stepLen));
  const local = frame % stepLen;
  const zoom = 1 + interpolate(local, [0, 3, stepLen], [0.15, 0, 0], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill>
      <CinemaBg mode={idx % 2 === 0 ? 'teal' : 'pink'} intensity={1.2} />
      <AbsoluteFill
        style={{
          justifyContent: 'center',
          alignItems: 'center',
          transform: `scale(${zoom})`,
        }}
      >
        <SlamText size={180} accent={idx % 2 === 0}>
          {STEPS[idx]}
        </SlamText>
        <div
          style={{
            position: 'absolute',
            bottom: 120,
            fontFamily: brand.mono,
            fontSize: 16,
            letterSpacing: '0.2em',
            color: brand.textSecondary,
          }}
        >
          {String(idx + 1).padStart(2, '0')} / {STEPS.length}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
