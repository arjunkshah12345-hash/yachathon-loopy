import {loadFont} from '@remotion/google-fonts/EBGaramond';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';
import React from 'react';
import {
  AbsoluteFill,
  Audio,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {TransitionSeries, linearTiming} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {brand, FPS, TOTAL_FRAMES} from './brand';
import {CinemaBg} from './components/cinema/CinemaBg';
import {Flash} from './components/cinema/Flash';
import {GlassCard} from './components/cinema/GlassCard';
import {LoopMark} from './components/cinema/LoopMark';
import {MacWindow} from './components/cinema/MacWindow';
import {PipelineBlitz} from './components/cinema/PipelineBlitz';
import {SlamText} from './components/cinema/SlamText';
import {StatSlam} from './components/cinema/StatSlam';
import {PUNCH, beatZoom, slam, slamScale} from './lib/motion';

const {fontFamily: serifFont} = loadFont('normal', {
  weights: ['400', '500'],
  subsets: ['latin'],
});
loadInter('normal', {weights: ['500', '600', '700'], subsets: ['latin']});

const SNAP = linearTiming({durationInFrames: 5});
const FAST = linearTiming({durationInFrames: 7});

const SceneShell: React.FC<{
  children: React.ReactNode;
  mode?: 'light' | 'dark' | 'pink' | 'teal';
  flash?: boolean;
}> = ({children, mode = 'light', flash = true}) => (
  <AbsoluteFill>
    <CinemaBg mode={mode} intensity={1.15} />
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>{children}</AbsoluteFill>
    {flash && <Flash at={0} />}
  </AbsoluteFill>
);

const IntroSting: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = slam(frame, fps, 3, PUNCH);

  return (
    <SceneShell mode="dark">
      <div style={{transform: `scale(${beatZoom(frame, 10)})`}}>
        <div style={{transform: `scale(${slamScale(s, 2.2)})`, opacity: s}}>
          <LoopMark size={300} />
        </div>
        <div
          style={{
            marginTop: 40,
            textAlign: 'center',
            fontFamily: brand.sans,
            fontSize: 96,
            fontWeight: 700,
            letterSpacing: '-0.05em',
            color: brand.textOnDark,
            opacity: spring({frame: frame - 8, fps, config: PUNCH}),
          }}
        >
          loopy
        </div>
      </div>
    </SceneShell>
  );
};

const WordHit: React.FC<{word: string; accent?: boolean; dark?: boolean}> = ({
  word,
  accent,
  dark,
}) => (
  <SceneShell mode={dark ? 'dark' : accent ? 'teal' : 'pink'}>
    <SlamText size={210} accent={accent} dark={dark}>
      {word}
    </SlamText>
  </SceneShell>
);

const HookLine: React.FC = () => (
  <SceneShell mode="light">
    <SlamText size={118}>Idea to shipped code.</SlamText>
  </SceneShell>
);

const FeatureBeat: React.FC<{
  eyebrow: string;
  title: string;
  stat?: string;
  mode?: 'light' | 'pink' | 'teal';
}> = ({eyebrow, title, stat, mode = 'teal'}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  return (
    <SceneShell mode={mode}>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 24}}>
        <span
          style={{
            fontFamily: brand.mono,
            fontSize: 20,
            letterSpacing: '0.2em',
            color: brand.accent,
            opacity: spring({frame, fps, config: PUNCH}),
          }}
        >
          {eyebrow}
        </span>
        <SlamText size={164}>{title}</SlamText>
        {stat && <StatSlam value={stat} label="kv saved" delay={4} />}
      </div>
    </SceneShell>
  );
};

const AgentFlash: React.FC = () => {
  const frame = useCurrentFrame();
  const agents = ['Codex', 'Claude', 'OpenCode', 'Cursor'];
  const idx = Math.min(agents.length - 1, Math.floor(frame / 28));

  return (
    <SceneShell mode={idx % 2 === 0 ? 'pink' : 'teal'}>
      <SlamText size={180} mono>
        {agents[idx]}
      </SlamText>
    </SceneShell>
  );
};

const DashboardHero: React.FC<{start?: number}> = ({start = 0}) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [start, start + 280], [0.05, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <SceneShell mode="light" flash={false}>
      <MacWindow progress={progress} />
    </SceneShell>
  );
};

const TerminalPunch: React.FC = () => {
  const frame = useCurrentFrame();
  const lines = ['$ loopy serve', '→ localhost:8787', '$ loopy run', '✓ PR #42 ready'];
  const n = Math.min(lines.length, 1 + Math.floor(frame / 12));

  return (
    <SceneShell mode="dark">
      <div
        style={{
          width: 940,
          padding: '44px 52px',
          borderRadius: 20,
          background: 'rgba(12,12,12,0.85)',
          border: '1px solid rgba(255,255,255,0.12)',
          fontFamily: brand.mono,
          fontSize: 36,
          lineHeight: 1.65,
          boxShadow: '0 50px 120px rgba(0,0,0,0.55)',
        }}
      >
        {lines.slice(0, n).map((line) => (
          <div
            key={line}
            style={{
              color: line.startsWith('✓')
                ? brand.pinkHot
                : line.startsWith('→')
                  ? '#98c379'
                  : '#c9a0dc',
            }}
          >
            {line}
          </div>
        ))}
      </div>
    </SceneShell>
  );
};

const IntegrationsWall: React.FC = () => (
  <SceneShell mode="light" flash={false}>
    <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32}}>
      <GlassCard title="GitHub" tag="repos + PRs" delay={0} />
      <GlassCard title="Linear" tag="tickets" delay={3} accent={brand.pinkHot} />
      <GlassCard title="Firecrawl" tag="deep research" delay={6} />
      <GlassCard title="Gmail" tag="summaries" delay={9} accent={brand.pink} />
    </div>
  </SceneShell>
);

const StatsRow: React.FC = () => (
  <SceneShell mode="pink">
    <div style={{display: 'flex', gap: 110}}>
      <StatSlam value="1" label="button" delay={0} />
      <StatSlam value="65%" label="compressed" delay={4} />
      <StatSlam value="0" label="hosted keys" delay={8} />
    </div>
  </SceneShell>
);

const TokenSlam: React.FC = () => (
  <SceneShell mode="teal">
    <StatSlam value="4,415→1,545" label="tokens after compress" delay={0} />
  </SceneShell>
);

const LocalSlam: React.FC = () => (
  <SceneShell mode="dark">
    <SlamText size={140} dark>
      Your machine. Your keys.
    </SlamText>
  </SceneShell>
);

const Finale: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = slam(frame, fps, 0, PUNCH);

  return (
    <SceneShell mode="dark" flash={frame < 6}>
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 40,
          transform: `scale(${beatZoom(frame, 8)})`,
        }}
      >
        <LoopMark size={180} spin={false} />
        <h1
          style={{
            margin: 0,
            fontFamily: serifFont,
            fontSize: 104,
            fontWeight: 400,
            color: brand.textOnDark,
            letterSpacing: '-0.03em',
            opacity: s,
            transform: `scale(${slamScale(s, 1.35)})`,
          }}
        >
          Open Loopy. Hit Loop.
        </h1>
        <span
          style={{
            padding: '20px 48px',
            borderRadius: 999,
            background: `linear-gradient(135deg, ${brand.pinkHot}, ${brand.pink})`,
            color: '#fff',
            fontWeight: 700,
            fontSize: 28,
            fontFamily: brand.sans,
            opacity: spring({frame: frame - 8, fps, config: PUNCH}),
            boxShadow: '0 20px 60px rgba(255,110,176,0.55)',
          }}
        >
          tryloopy.vercel.app
        </span>
      </div>
    </SceneShell>
  );
};

/** ~75s — fast cuts, overlaps subtracted by transitions */
export const LaunchVideo: React.FC = () => (
  <AbsoluteFill style={{background: brand.bgDark}}>
    <Audio src={staticFile('launch-music.wav')} volume={1} />

    <TransitionSeries>
      <TransitionSeries.Sequence durationInFrames={68}><IntroSting /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={wipe({direction: 'from-left'})} timing={SNAP} />

      <TransitionSeries.Sequence durationInFrames={26}><WordHit word="idea" /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-bottom'})} timing={SNAP} />
      <TransitionSeries.Sequence durationInFrames={26}><WordHit word="research" accent /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-right'})} timing={SNAP} />
      <TransitionSeries.Sequence durationInFrames={26}><WordHit word="build" /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={wipe({direction: 'from-top'})} timing={SNAP} />
      <TransitionSeries.Sequence durationInFrames={28}><WordHit word="ship" dark /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={FAST} />

      <TransitionSeries.Sequence durationInFrames={72}><HookLine /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-left'})} timing={SNAP} />

      <TransitionSeries.Sequence durationInFrames={70}><FeatureBeat eyebrow="01 · IDEATE" title="Tavily finds it." /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={wipe({direction: 'from-right'})} timing={SNAP} />
      <TransitionSeries.Sequence durationInFrames={70}><FeatureBeat eyebrow="02 · RESEARCH" title="Firecrawl goes deep." mode="pink" /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-left'})} timing={SNAP} />
      <TransitionSeries.Sequence durationInFrames={76}><FeatureBeat eyebrow="03 · COMPRESS" title="Context stays small." stat="65%" /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={FAST} />

      <TransitionSeries.Sequence durationInFrames={124}><AgentFlash /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={wipe({direction: 'from-bottom'})} timing={SNAP} />

      <TransitionSeries.Sequence durationInFrames={300}><DashboardHero /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-bottom'})} timing={FAST} />

      <TransitionSeries.Sequence durationInFrames={88}><TerminalPunch /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={wipe({direction: 'from-right'})} timing={SNAP} />

      <TransitionSeries.Sequence durationInFrames={140}><IntegrationsWall /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={FAST} />

      <TransitionSeries.Sequence durationInFrames={88}><StatsRow /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-left'})} timing={SNAP} />

      <TransitionSeries.Sequence durationInFrames={72}><TokenSlam /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={wipe({direction: 'from-top'})} timing={SNAP} />

      <TransitionSeries.Sequence durationInFrames={68}><LocalSlam /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={FAST} />

      <TransitionSeries.Sequence durationInFrames={196}><PipelineBlitz /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={slide({direction: 'from-right'})} timing={SNAP} />

      <TransitionSeries.Sequence durationInFrames={140}><DashboardHero start={120} /></TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={wipe({direction: 'from-left'})} timing={SNAP} />

      <TransitionSeries.Sequence durationInFrames={380}><Finale /></TransitionSeries.Sequence>
    </TransitionSeries>
  </AbsoluteFill>
);

export const launchVideoConfig = {
  id: 'LaunchVideo',
  component: LaunchVideo,
  durationInFrames: TOTAL_FRAMES,
  fps: FPS,
  width: 1920,
  height: 1080,
};
