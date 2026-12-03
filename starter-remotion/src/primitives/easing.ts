import gsap from 'gsap';

export type GsapEaseName =
  | 'power1.out'
  | 'power2.out'
  | 'power2.inOut'
  | 'power3.out'
  | 'power3.inOut'
  | 'power4.out'
  | 'back.out(1.5)'
  | 'back.out(1.7)'
  | 'expo.out'
  | 'expo.inOut'
  | 'elastic.out(1, 0.5)'
  | 'sine.inOut';

const easeCache = new Map<string, (progress: number) => number>();

/**
 * Deterministic frame-accurate easing powered by GSAP parseEase.
 * Safe for headless frame-by-frame Remotion rendering.
 */
export function evaluateGsapEase(
  progress: number,
  easeName: GsapEaseName | string = 'power3.out'
): number {
  const clamped = Math.max(0, Math.min(1, progress));
  let fn = easeCache.get(easeName);
  if (!fn) {
    fn = gsap.parseEase(easeName);
    easeCache.set(easeName, fn);
  }
  return fn(clamped);
}

/**
 * Computes eased progress between startFrame and startFrame + durationFrames.
 */
export function gsapProgress(
  frame: number,
  startFrame: number,
  durationFrames: number,
  easeName: GsapEaseName | string = 'power3.out'
): number {
  if (durationFrames <= 0) {
    return frame >= startFrame ? 1 : 0;
  }
  const raw = (frame - startFrame) / durationFrames;
  return evaluateGsapEase(raw, easeName);
}

/**
 * Computes staggered progress for item at `index` with `staggerFrames` offset.
 */
export function gsapStagger(
  frame: number,
  index: number,
  startFrame: number,
  durationFrames: number,
  staggerFrames: number,
  easeName: GsapEaseName | string = 'back.out(1.5)'
): number {
  return gsapProgress(
    frame,
    startFrame + index * staggerFrames,
    durationFrames,
    easeName
  );
}
