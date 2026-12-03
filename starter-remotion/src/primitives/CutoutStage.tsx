import React from 'react';
import { Img, useCurrentFrame, useVideoConfig } from 'remotion';
import { gsapProgress, gsapStagger } from './easing';

export interface SlideInCutoutProps {
  src?: string;
  children?: React.ReactNode;
  from?: 'left' | 'right' | 'bottom' | 'top';
  startFrame?: number;
  durationInFrames?: number;
  width?: number;
  height?: number;
  x?: number;
  y?: number;
  idleSway?: boolean;
  style?: React.CSSProperties;
}

/**
 * Cutout slide-in with GSAP overshoot easing and subtle idle breathing motion.
 */
export const SlideInCutout: React.FC<SlideInCutoutProps> = ({
  src,
  children,
  from = 'bottom',
  startFrame = 0,
  durationInFrames = 14,
  width = 520,
  height,
  x = 540,
  y = 1120,
  idleSway = true,
  style,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = gsapProgress(frame, startFrame, durationInFrames, 'back.out(1.5)');

  const offsetMap = {
    left: { dx: -760 * (1 - p), dy: 0 },
    right: { dx: 760 * (1 - p), dy: 0 },
    bottom: { dx: 0, dy: 680 * (1 - p) },
    top: { dx: 0, dy: -680 * (1 - p) },
  }[from];

  const swayY = idleSway ? Math.sin((frame / fps) * 2.4) * 6 : 0;
  const swayRot = idleSway ? Math.sin((frame / fps) * 1.6) * 1.1 : 0;

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width,
        height,
        transform: `translate(-50%, -50%) translate3d(${offsetMap.dx.toFixed(1)}px, ${(offsetMap.dy + swayY).toFixed(1)}px, 0) rotate(${swayRot.toFixed(2)}deg)`,
        opacity: Math.min(1, p * 1.4),
        filter: 'drop-shadow(0 18px 28px rgba(0,0,0,0.35))',
        ...style,
      }}
    >
      {src ? (
        <Img src={src} style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
      ) : (
        children
      )}
    </div>
  );
};

export interface PoseSwapCutoutProps {
  /** Array of 2-3 pose image URLs or custom SVG/React nodes */
  poses: Array<string | React.ReactNode>;
  /** Number of frames each pose stays on screen (e.g. 6-10 frames for lively 2-3 pose swap) */
  holdFrames?: number;
  width?: number;
  x?: number;
  y?: number;
}

/**
 * 2-to-3 pose swap rig for expressive cutout animation without warping character identity.
 */
export const PoseSwapCutout: React.FC<PoseSwapCutoutProps> = ({
  poses,
  holdFrames = 8,
  width = 480,
  x = 540,
  y = 1040,
}) => {
  const frame = useCurrentFrame();
  if (poses.length === 0) return null;

  const index = Math.floor(frame / Math.max(1, holdFrames)) % poses.length;
  const localFrame = frame % Math.max(1, holdFrames);
  const pop = gsapProgress(localFrame, 0, Math.min(4, holdFrames), 'back.out(1.7)');
  const current = poses[index];

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width,
        transform: `translate(-50%, -50%) scale(${(0.95 + 0.05 * pop).toFixed(3)})`,
        filter: 'drop-shadow(0 14px 24px rgba(0,0,0,0.32))',
      }}
    >
      {typeof current === 'string' ? (
        <Img src={current} style={{ width: '100%', height: 'auto', objectFit: 'contain' }} />
      ) : (
        current
      )}
    </div>
  );
};

export interface CharacterDuplicatorProps {
  renderCharacter: (index: number) => React.ReactNode;
  count: number;
  startFrame?: number;
  staggerFrames?: number;
  centerX?: number;
  centerY?: number;
  spreadX?: number;
  scaleDecay?: number;
}

/**
 * Staggered character duplication (clones popping out behind/beside the hero).
 */
export const CharacterDuplicator: React.FC<CharacterDuplicatorProps> = ({
  renderCharacter,
  count,
  startFrame = 0,
  staggerFrames = 4,
  centerX = 540,
  centerY = 1060,
  spreadX = 165,
  scaleDecay = 0.08,
}) => {
  const frame = useCurrentFrame();
  const half = (count - 1) / 2;

  return (
    <>
      {Array.from({ length: count }).map((_, i) => {
        const offsetIndex = i - half;
        const p = gsapStagger(frame, i, startFrame, 12, staggerFrames, 'back.out(1.7)');
        const targetX = centerX + offsetIndex * spreadX;
        const depthScale = Math.max(0.65, 1 - Math.abs(offsetIndex) * scaleDecay);
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: centerX + (targetX - centerX) * p,
              top: centerY + Math.abs(offsetIndex) * 26,
              transform: `translate(-50%, -50%) scale(${(depthScale * (0.4 + 0.6 * p)).toFixed(3)})`,
              opacity: p,
              zIndex: 20 - Math.round(Math.abs(offsetIndex) * 5),
            }}
          >
            {renderCharacter(i)}
          </div>
        );
      })}
    </>
  );
};

export interface TwoPartPivotRigProps {
  baseLayer: React.ReactNode;
  pivotLayer: React.ReactNode;
  /** Pivot anchor relative to container */
  pivotOrigin?: string;
  swingDegrees?: number;
  swingHz?: number;
  x?: number;
  y?: number;
  width?: number;
  height?: number;
}

/**
 * Two-part cutout rig (e.g., static realistic body + hinged cartoon head or waving arm).
 * Locks head-to-shoulder ratio while animating rotation cleanly around a fixed pivot.
 */
export const TwoPartPivotRig: React.FC<TwoPartPivotRigProps> = ({
  baseLayer,
  pivotLayer,
  pivotOrigin = '50% 85%',
  swingDegrees = 7,
  swingHz = 1.6,
  x = 540,
  y = 1080,
  width = 520,
  height = 680,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const angle = Math.sin((frame / fps) * Math.PI * 2 * swingHz) * swingDegrees;

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width,
        height,
        transform: 'translate(-50%, -50%)',
      }}
    >
      <div style={{ position: 'absolute', inset: 0 }}>{baseLayer}</div>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transformOrigin: pivotOrigin,
          transform: `rotate(${angle.toFixed(2)}deg)`,
        }}
      >
        {pivotLayer}
      </div>
    </div>
  );
};

export interface AlphaMaskRevealProps {
  children: React.ReactNode;
  startFrame?: number;
  durationInFrames?: number;
  direction?: 'left-to-right' | 'right-to-left' | 'bottom-to-top';
  featherPx?: number;
}

/**
 * Brush-wipe / alpha-mask reveal driven by GSAP power3.inOut easing.
 */
export const AlphaMaskReveal: React.FC<AlphaMaskRevealProps> = ({
  children,
  startFrame = 0,
  durationInFrames = 18,
  direction = 'left-to-right',
  featherPx = 40,
}) => {
  const frame = useCurrentFrame();
  const p = gsapProgress(frame, startFrame, durationInFrames, 'power3.inOut');
  const pct = p * 120;

  let maskImage = `linear-gradient(90deg, #000 ${Math.max(0, pct - 15)}%, transparent ${pct}%)`;
  if (direction === 'right-to-left') {
    maskImage = `linear-gradient(270deg, #000 ${Math.max(0, pct - 15)}%, transparent ${pct}%)`;
  } else if (direction === 'bottom-to-top') {
    maskImage = `linear-gradient(0deg, #000 ${Math.max(0, pct - 15)}%, transparent ${pct}%)`;
  }

  return (
    <div
      style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        WebkitMaskImage: maskImage,
        maskImage,
        filter: featherPx > 0 ? undefined : undefined,
      }}
    >
      {children}
    </div>
  );
};
