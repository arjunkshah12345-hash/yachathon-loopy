import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../brand';

const TIMELINE = [
  'Tavily ideation',
  'Firecrawl scrape',
  'Plan + brand',
  'Composio bootstrap',
  'Nebius route',
  'Codex build',
  'QA suite',
  'GitHub PR',
];

type Props = {
  progress?: number;
  showLoopPress?: boolean;
};

export const DashboardMock: React.FC<Props> = ({progress = 0.5, showLoopPress = false}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame, fps, config: {damping: 18, stiffness: 140}});
  const scale = interpolate(enter, [0, 1], [0.92, 1]);
  const activeStep = Math.min(TIMELINE.length - 1, Math.floor(progress * TIMELINE.length));
  const loopPulse = showLoopPress ? 1 + Math.sin(frame / 4) * 0.04 : 1;

  return (
    <div
      style={{
        width: 1280,
        height: 720,
        borderRadius: 16,
        border: `1px solid ${brand.line}`,
        background: brand.surface,
        boxShadow: '0 32px 80px rgba(0,0,0,0.12)',
        overflow: 'hidden',
        transform: `scale(${scale})`,
        display: 'flex',
        flexDirection: 'column',
      }}
    >
      <div
        style={{
          height: 52,
          borderBottom: `1px solid ${brand.line}`,
          display: 'flex',
          alignItems: 'center',
          padding: '0 20px',
          gap: 12,
          background: brand.bgSoft,
        }}
      >
        <div style={{display: 'flex', gap: 6}}>
          {['#f0a8c8', '#e8e8e8', '#e8e8e8'].map((c) => (
            <span key={c} style={{width: 10, height: 10, borderRadius: '50%', background: c}} />
          ))}
        </div>
        <span style={{fontFamily: brand.sans, fontSize: 14, color: brand.textSecondary}}>
          Loopy · localhost:8787
        </span>
        <span
          style={{
            marginLeft: 'auto',
            fontSize: 12,
            padding: '4px 10px',
            borderRadius: 999,
            background: brand.pinkSoft,
            color: brand.pinkDark,
          }}
        >
          local · your keys
        </span>
      </div>
      <div style={{display: 'flex', flex: 1}}>
        <aside
          style={{
            width: 220,
            borderRight: `1px solid ${brand.line}`,
            padding: 20,
            background: brand.bgSoft,
          }}
        >
          <p style={{fontSize: 11, color: brand.textMuted, margin: '0 0 12px', letterSpacing: '0.08em'}}>
            HISTORY
          </p>
          {['todo-cli', 'api-sync', 'loop-7f2a'].map((p, i) => (
            <div
              key={p}
              style={{
                padding: '10px 12px',
                borderRadius: 8,
                marginBottom: 8,
                background: i === 2 ? brand.pinkSoft : 'transparent',
                fontSize: 13,
                color: brand.text,
              }}
            >
              {p}
            </div>
          ))}
        </aside>
        <main style={{flex: 1, padding: 28, display: 'flex', flexDirection: 'column', gap: 20}}>
          <div>
            <label style={{fontSize: 12, color: brand.textMuted}}>Prompt</label>
            <div
              style={{
                marginTop: 8,
                padding: 16,
                borderRadius: 8,
                border: `1px solid ${brand.line}`,
                fontSize: 15,
                color: brand.text,
                minHeight: 56,
              }}
            >
              Build a CLI todo app with sync and offline mode
            </div>
          </div>
          <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
            <span style={{fontSize: 13, color: brand.textSecondary}}>Agent: Codex</span>
            <button
              style={{
                padding: '14px 36px',
                borderRadius: 999,
                border: 'none',
                background: brand.pink,
                color: brand.text,
                fontFamily: brand.sans,
                fontSize: 16,
                fontWeight: 600,
                transform: `scale(${loopPulse})`,
                boxShadow: '0 8px 24px rgba(240,168,200,0.45)',
              }}
            >
              Loop
            </button>
          </div>
          <div style={{display: 'grid', gridTemplateColumns: '1fr 280px', gap: 20, flex: 1}}>
            <div
              style={{
                borderRadius: 10,
                border: `1px solid ${brand.line}`,
                background: '#1a1a1a',
                padding: 16,
                fontFamily: brand.mono,
                fontSize: 12,
                color: '#98c379',
                lineHeight: 1.6,
              }}
            >
              <div style={{color: '#6a737d'}}># agent stream</div>
              <div>→ scaffolding src/todo.py</div>
              <div>→ running tests pytest -q</div>
              <div style={{color: brand.accent}}>✓ 12 passed</div>
            </div>
            <div>
              <p style={{fontSize: 11, color: brand.textMuted, margin: '0 0 10px'}}>TIMELINE</p>
              {TIMELINE.map((step, i) => (
                <div
                  key={step}
                  style={{
                    display: 'flex',
                    gap: 10,
                    alignItems: 'center',
                    marginBottom: 10,
                    opacity: i <= activeStep ? 1 : 0.35,
                  }}
                >
                  <span
                    style={{
                      width: 8,
                      height: 8,
                      borderRadius: '50%',
                      background: i < activeStep ? brand.accent : i === activeStep ? brand.pink : brand.bgMuted,
                    }}
                  />
                  <span style={{fontSize: 12, color: brand.text}}>{step}</span>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
};
