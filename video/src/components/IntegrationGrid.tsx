import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../brand';

const ITEMS = [
  {name: 'GitHub', tag: 'repos + PRs'},
  {name: 'Linear', tag: 'tickets'},
  {name: 'Firecrawl', tag: 'deep research'},
  {name: 'Gmail', tag: 'summaries'},
];

export const IntegrationGrid: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(2, 1fr)',
        gap: 24,
        width: 900,
      }}
    >
      {ITEMS.map((item, i) => {
        const delay = i * 4;
        const pop = spring({frame: frame - delay, fps, config: {damping: 14, stiffness: 200}});
        return (
          <div
            key={item.name}
            style={{
              padding: '32px 36px',
              borderRadius: 14,
              border: `1px solid ${brand.line}`,
              background: brand.surface,
              boxShadow: '0 12px 32px rgba(0,0,0,0.06)',
              transform: `translateY(${interpolate(pop, [0, 1], [40, 0])}px) scale(${interpolate(pop, [0, 1], [0.9, 1])})`,
              opacity: pop,
            }}
          >
            <div style={{fontSize: 28, fontWeight: 600, color: brand.text}}>{item.name}</div>
            <div style={{marginTop: 8, fontSize: 16, color: brand.textSecondary}}>{item.tag}</div>
            <div
              style={{
                marginTop: 16,
                display: 'inline-block',
                fontSize: 12,
                padding: '6px 12px',
                borderRadius: 999,
                background: '#e8f0fa',
                color: brand.accentBlue,
              }}
            >
              Composio
            </div>
          </div>
        );
      })}
    </div>
  );
};
