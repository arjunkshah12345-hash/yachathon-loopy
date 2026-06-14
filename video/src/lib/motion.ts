import {Easing, interpolate, spring, SpringConfig} from 'remotion';

export const SNAP: SpringConfig = {damping: 14, stiffness: 420, mass: 0.35};
export const PUNCH: SpringConfig = {damping: 9, stiffness: 520, mass: 0.28};
export const SOFT: SpringConfig = {damping: 22, stiffness: 180, mass: 0.6};

export const slam = (
  frame: number,
  fps: number,
  delay = 0,
  config: SpringConfig = PUNCH,
) => spring({frame: frame - delay, fps, config});

export const slamY = (s: number, dist = 80) => interpolate(s, [0, 1], [dist, 0]);

export const slamScale = (s: number, from = 1.55) => interpolate(s, [0, 1], [from, 1]);

export const slamBlur = (s: number, px = 28) => interpolate(s, [0, 1], [px, 0]);

export const flashOpacity = (frame: number, at: number, width = 6) =>
  interpolate(frame, [at, at + width / 2, at + width], [0, 0.95, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

export const beatZoom = (frame: number, every = 15) => {
  const p = frame % every;
  return 1 + interpolate(p, [0, 4, every], [0.06, 0, 0], {extrapolateRight: 'clamp'});
};

export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
