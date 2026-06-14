import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {brand} from '../../brand';
import {PUNCH, SNAP} from '../../lib/motion';

const STEPS = [
  'Tavily',
  'Firecrawl',
  'Compress',
  'Codex',
  'QA',
  'PR',
  'Gmail',
];

export const MacWindow: React.FC<{progress?: number}> = ({progress = 0}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const enter = spring({frame, fps, config: SNAP});
  const tilt = interpolate(enter, [0, 1], [12, 0]);
  const scale = interpolate(enter, [0, 1], [0.82, 1]);
  const active = Math.min(STEPS.length - 1, Math.floor(progress * STEPS.length));
  const loopPulse = 1 + Math.sin(frame / 3) * 0.08;
  const typed = 'Build a sync-ready CLI todo in Python'.slice(
    0,
    Math.min(38, Math.floor(frame / 2)),
  );

  return (
    <div
      style={{
        width: 1180,
        perspective: 1400,
        transform: `scale(${scale})`,
      }}
    >
      <div
        style={{
          transform: `rotateX(${tilt}deg) rotateY(${-tilt * 0.4}deg)`,
          borderRadius: 20,
          border: '1px solid rgba(255,255,255,0.65)',
          boxShadow:
            '0 50px 120px rgba(74,144,164,0.22), 0 20px 60px rgba(0,0,0,0.12), inset 0 1px 0 rgba(255,255,255,0.8)',
          overflow: 'hidden',
          background: brand.surface,
        }}
      >
        <div
          style={{
            height: 48,
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            padding: '0 18px',
            background: 'linear-gradient(180deg, #fafafa, #f0f0ee)',
            borderBottom: '1px solid rgba(0,0,0,0.06)',
          }}
        >
          {['#ff5f57', '#febc2e', '#28c840'].map((c) => (
            <span key={c} style={{width: 12, height: 12, borderRadius: '50%', background: c}} />
          ))}
          <span style={{marginLeft: 12, fontSize: 13, color: brand.textSecondary, fontFamily: brand.sans}}>
            Loopy — localhost:8787
          </span>
        </div>
        <div style={{display: 'flex', minHeight: 520}}>
          <aside style={{width: 200, padding: 20, background: brand.bgSoft, borderRight: '1px solid rgba(0,0,0,0.06)'}}>
            {['todo-cli', 'api-sync', 'loop-7f2a'].map((p, i) => (
              <div
                key={p}
                style={{
                  padding: '10px 12px',
                  borderRadius: 10,
                  marginBottom: 8,
                  fontSize: 13,
                  fontFamily: brand.sans,
                  background: i === 2 ? brand.pinkSoft : 'transparent',
                  fontWeight: i === 2 ? 600 : 400,
                }}
              >
                {p}
              </div>
            ))}
          </aside>
          <main style={{flex: 1, padding: 28, display: 'flex', flexDirection: 'column', gap: 18}}>
            <div
              style={{
                padding: '16px 18px',
                borderRadius: 12,
                border: '1px solid rgba(0,0,0,0.08)',
                fontFamily: brand.sans,
                fontSize: 17,
                minHeight: 52,
                background: '#fff',
              }}
            >
              {typed}
              <span style={{opacity: frame % 20 < 10 ? 1 : 0}}>|</span>
            </div>
            <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
              <span style={{fontSize: 14, color: brand.textSecondary, fontFamily: brand.mono}}>agent · codex</span>
              <button
                style={{
                  padding: '14px 40px',
                  borderRadius: 999,
                  border: 'none',
                  background: `linear-gradient(135deg, ${brand.pinkHot}, ${brand.pink})`,
                  color: '#fff',
                  fontWeight: 700,
                  fontSize: 17,
                  fontFamily: brand.sans,
                  transform: `scale(${loopPulse})`,
                  boxShadow: `0 12px 40px rgba(255,110,176,0.45)`,
                }}
              >
                Loop
              </button>
            </div>
            <div style={{display: 'grid', gridTemplateColumns: '1fr 240px', gap: 16, flex: 1}}>
              <pre
                style={{
                  margin: 0,
                  padding: 18,
                  borderRadius: 14,
                  background: '#0d0d0d',
                  color: '#98c379',
                  fontFamily: brand.mono,
                  fontSize: 13,
                  lineHeight: 1.65,
                  boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.06)',
                }}
              >
                {`→ scaffold src/todo.py\n→ pytest -q  ✓ 12 passed\n→ git push origin feat/loop\n→ PR #42 opened`}
              </pre>
              <div>
                {STEPS.map((s, i) => {
                  const on = i <= active;
                  const sPop = spring({frame: frame - i * 3, fps, config: PUNCH});
                  return (
                    <div
                      key={s}
                      style={{
                        display: 'flex',
                        gap: 10,
                        alignItems: 'center',
                        marginBottom: 10,
                        opacity: on ? 1 : 0.25,
                        transform: `translateX(${interpolate(sPop, [0, 1], [20, 0])}px)`,
                      }}
                    >
                      <span
                        style={{
                          width: 10,
                          height: 10,
                          borderRadius: '50%',
                          background: on ? brand.accent : brand.bgMuted,
                          boxShadow: i === active ? `0 0 12px ${brand.accentGlow}` : 'none',
                        }}
                      />
                      <span style={{fontSize: 13, fontFamily: brand.sans}}>{s}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          </main>
        </div>
      </div>
    </div>
  );
};
