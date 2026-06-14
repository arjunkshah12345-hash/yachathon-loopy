import React from 'react';
import {AbsoluteFill} from 'remotion';
import {BrandFrame} from '../components/BrandFrame';
import {KineticText} from '../components/KineticText';
import {LoopyLottie} from '../components/LoopyLottie';
import {PipelineStrip} from '../components/PipelineStrip';
import {StatFlash} from '../components/StatFlash';

type Variant =
  | 'tavily'
  | 'firecrawl'
  | 'compress'
  | 'agents'
  | 'nebius'
  | 'ship'
  | 'local';

const COPY: Record<
  Variant,
  {eyebrow: string; title: string; subtitle: string; pipeline?: number}
> = {
  tavily: {
    eyebrow: '01 · Ideate',
    title: 'Tavily finds the idea.',
    subtitle: 'Web search + synthesis from live market signals.',
    pipeline: 0,
  },
  firecrawl: {
    eyebrow: '02 · Research',
    title: 'Firecrawl goes deep.',
    subtitle: 'Top URLs become build-ready specs and references.',
    pipeline: 1,
  },
  compress: {
    eyebrow: '03 · Compress',
    title: 'SuperCompress trims context.',
    subtitle: 'Learned KV eviction — keep long research affordable.',
    pipeline: 2,
  },
  agents: {
    eyebrow: '04 · Build',
    title: 'Your agent. Your CLI.',
    subtitle: 'Codex · Claude Code · OpenCode · Cursor Agent.',
    pipeline: 3,
  },
  nebius: {
    eyebrow: '05 · Route',
    title: 'Nebius plans each turn.',
    subtitle: 'Smart routing so every loop stays on mission.',
    pipeline: 3,
  },
  ship: {
    eyebrow: '06 · Ship',
    title: 'Composio closes the loop.',
    subtitle: 'GitHub repos · Linear tickets · Gmail summaries.',
    pipeline: 4,
  },
  local: {
    eyebrow: 'Local-first',
    title: 'Your machine. Your keys.',
    subtitle: 'No hosted sandbox. Everything in ~/.loopy/.',
  },
};

export const FeatureScene: React.FC<{variant: Variant}> = ({variant}) => {
  const copy = COPY[variant];

  return (
    <BrandFrame accent={variant === 'agents'}>
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', gap: 48}}>
        <div style={{position: 'absolute', top: 120, width: '100%', display: 'flex', justifyContent: 'center'}}>
          {copy.pipeline !== undefined && <PipelineStrip activeIndex={copy.pipeline} />}
        </div>

        <div style={{position: 'relative', height: 280, width: '100%'}}>
          {variant === 'compress' && <LoopyLottie kind="compress" width={500} height={320} />}
          {(variant === 'tavily' || variant === 'firecrawl' || variant === 'nebius') && (
            <LoopyLottie kind="pipeline" width={800} height={200} />
          )}
          {variant === 'ship' && <LoopyLottie kind="ship" width={260} height={260} />}
        </div>

        <KineticText
          eyebrow={copy.eyebrow}
          title={copy.title}
          subtitle={copy.subtitle}
        />

        {variant === 'compress' && (
          <div style={{position: 'absolute', bottom: 100}}>
            <StatFlash value="65%" label="KV saved per run" accent />
          </div>
        )}
      </AbsoluteFill>
    </BrandFrame>
  );
};
