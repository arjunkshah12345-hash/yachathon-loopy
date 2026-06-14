import React from 'react';
import {AbsoluteFill} from 'remotion';
import {CompressBarsMotion} from './motion/CompressBarsMotion';
import {LoopIconMotion} from './motion/LoopIconMotion';
import {PipelinePulseMotion} from './motion/PipelinePulseMotion';
import {ShipCheckMotion} from './motion/ShipCheckMotion';

export type MotionKind = 'loop' | 'pipeline' | 'compress' | 'ship';

type Props = {
  kind: MotionKind;
  width?: number;
  height?: number;
};

/** Lottie-inspired motion graphics (Remotion-native for reliable renders). */
export const LoopyLottie: React.FC<Props> = ({kind, width = 400, height = 400}) => {
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', pointerEvents: 'none'}}>
      {kind === 'loop' && <LoopIconMotion size={width} />}
      {kind === 'pipeline' && <PipelinePulseMotion width={width} />}
      {kind === 'compress' && <CompressBarsMotion />}
      {kind === 'ship' && <ShipCheckMotion />}
    </AbsoluteFill>
  );
};
