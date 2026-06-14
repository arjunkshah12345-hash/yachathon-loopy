import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../brand';

const STEPS = ['Tavily', 'Firecrawl', 'SuperCompress', 'Agent', 'Composio'];

type Props = {
  activeIndex?: number;
  highlight?: string;
};

export const PipelineStrip: React.FC<Props> = ({activeIndex = -1, highlight}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const slide = spring({frame, fps, config: {damping: 20, stiffness: 160}});

  return (
    <div
      style={{
        display: 'flex',
        gap: 16,
        alignItems: 'center',
        transform: `translateY(${interpolate(slide, [0, 1], [30, 0])}px)`,
        opacity: slide,
      }}
    >
      {STEPS.map((step, i) => {
        const on = i === activeIndex || step === highlight;
        return (
          <React.Fragment key={step}>
            <span
              style={{
                fontFamily: brand.mono,
                fontSize: 22,
                fontWeight: 500,
                padding: '14px 28px',
                borderRadius: 999,
                border: `1px solid ${on ? brand.accent : brand.line}`,
                background: on ? '#e8f0fa' : brand.surface,
                color: on ? brand.accentBlue : brand.textSecondary,
                boxShadow: on ? '0 8px 24px rgba(74,144,164,0.18)' : 'none',
                transform: on ? 'scale(1.06)' : 'scale(1)',
              }}
            >
              {step}
            </span>
            {i < STEPS.length - 1 && (
              <span style={{color: brand.textMuted, fontSize: 24}}>→</span>
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
};
