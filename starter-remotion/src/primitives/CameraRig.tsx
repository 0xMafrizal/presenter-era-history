import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { gsapProgress } from './easing';

export type CameraMode =
  | 'push'
  | 'pull'
  | 'pan'
  | 'punch-in'
  | 'micro-shake'
  | 'blur-rack'
  | 'pov-2.5d';

export interface CameraRigProps {
  mode: CameraMode;
  durationInFrames?: number;
  intensity?: number;
  panDirection?: 'left' | 'right' | 'up' | 'down';
  /** Focal point offset percentage (0-100) */
  focalX?: number;
  focalY?: number;
  /** Optional 3-layer parallax slots for `pov-2.5d` mode */
  backLayer?: React.ReactNode;
  midLayer?: React.ReactNode;
  frontLayer?: React.ReactNode;
  /** Active focus plane in `pov-2.5d`: shifts blur subtly across depth */
  povFocusShift?: 'back-to-front' | 'front-to-back' | 'mid-lock';
  children?: React.ReactNode;
}

/**
 * Shared CameraRig supporting all 7 locked camera modes:
 * push, pull, pan, punch-in, micro-shake, blur-rack, and pov-2.5d (3-layer depth parallax + breath sway + focus shift).
 * Remember: never reuse the exact same camera mode on two consecutive beats.
 */
export const CameraRig: React.FC<CameraRigProps> = ({
  mode,
  durationInFrames,
  intensity = 1,
  panDirection = 'right',
  focalX = 50,
  focalY = 50,
  backLayer,
  midLayer,
  frontLayer,
  povFocusShift = 'back-to-front',
  children,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames: seqDuration, fps } = useVideoConfig();
  const total = durationInFrames ?? seqDuration;

  const breathX = Math.sin((frame / fps) * 1.4) * 3.5 * intensity;
  const breathY = Math.cos((frame / fps) * 1.1) * 4.0 * intensity;
  const breathRot = Math.sin((frame / fps) * 0.9) * 0.25 * intensity;

  if (mode === 'pov-2.5d') {
    const sweep = gsapProgress(frame, 0, total, 'sine.inOut');
    const shiftX = (sweep - 0.5) * 64 * intensity;
    const shiftY = Math.sin(sweep * Math.PI) * 14 * intensity;

    const backBlur =
      povFocusShift === 'back-to-front'
        ? sweep * 4.5
        : povFocusShift === 'front-to-back'
          ? (1 - sweep) * 4.5
          : 2.5;
    const frontBlur =
      povFocusShift === 'back-to-front'
        ? (1 - sweep) * 3.5
        : povFocusShift === 'front-to-back'
          ? sweep * 3.5
          : 0;

    return (
      <AbsoluteFill style={{ overflow: 'hidden' }}>
        <AbsoluteFill
          style={{
            transform: `scale(${1.08 + sweep * 0.03 * intensity}) translate3d(${(-shiftX * 0.35 + breathX * 0.4).toFixed(2)}px, ${(-shiftY * 0.35 + breathY * 0.4).toFixed(2)}px, 0) rotate(${(breathRot * 0.5).toFixed(3)}deg)`,
            filter: backBlur > 0.1 ? `blur(${backBlur.toFixed(2)}px)` : undefined,
          }}
        >
          {backLayer}
        </AbsoluteFill>

        <AbsoluteFill
          style={{
            transform: `scale(${1.04 + sweep * 0.05 * intensity}) translate3d(${(-shiftX * 0.85 + breathX).toFixed(2)}px, ${(-shiftY * 0.8 + breathY).toFixed(2)}px, 0) rotate(${breathRot.toFixed(3)}deg)`,
          }}
        >
          {midLayer ?? children}
        </AbsoluteFill>

        {frontLayer ? (
          <AbsoluteFill
            style={{
              transform: `scale(${1.02 + sweep * 0.08 * intensity}) translate3d(${(-shiftX * 1.55 + breathX * 1.6).toFixed(2)}px, ${(-shiftY * 1.4 + breathY * 1.5).toFixed(2)}px, 0) rotate(${(breathRot * 1.2).toFixed(3)}deg)`,
              filter: frontBlur > 0.1 ? `blur(${frontBlur.toFixed(2)}px)` : undefined,
              pointerEvents: 'none',
            }}
          >
            {frontLayer}
          </AbsoluteFill>
        ) : null}
      </AbsoluteFill>
    );
  }

  let scale = 1;
  let tx = breathX;
  let ty = breathY;
  let rotate = breathRot;
  let blurPx = 0;

  switch (mode) {
    case 'push': {
      const p = gsapProgress(frame, 0, total, 'power2.out');
      scale = 1 + 0.12 * intensity * p;
      break;
    }
    case 'pull': {
      const p = gsapProgress(frame, 0, total, 'power2.out');
      scale = 1 + 0.14 * intensity * (1 - p);
      break;
    }
    case 'pan': {
      const p = gsapProgress(frame, 0, total, 'power2.inOut');
      const travel = 90 * intensity;
      scale = 1.12;
      if (panDirection === 'right') tx += (p - 0.5) * -travel;
      if (panDirection === 'left') tx += (p - 0.5) * travel;
      if (panDirection === 'down') ty += (p - 0.5) * -travel;
      if (panDirection === 'up') ty += (p - 0.5) * travel;
      break;
    }
    case 'punch-in': {
      const snap = gsapProgress(frame, 0, Math.min(9, total), 'back.out(1.5)');
      const settle = gsapProgress(frame, 9, Math.max(1, total - 9), 'power1.out');
      scale = 1 + 0.18 * intensity * snap + 0.03 * intensity * settle;
      break;
    }
    case 'micro-shake': {
      const decay = 1 - gsapProgress(frame, 0, Math.min(18, total), 'power3.out');
      const amp = 14 * intensity * decay;
      tx += Math.sin(frame * 2.9) * amp;
      ty += Math.cos(frame * 3.7) * amp;
      rotate += Math.sin(frame * 2.1) * 1.4 * intensity * decay;
      scale = 1.06;
      break;
    }
    case 'blur-rack': {
      const rack = gsapProgress(frame, 0, Math.min(16, total), 'power3.out');
      blurPx = (1 - rack) * 16 * intensity;
      scale = 1.08 - 0.05 * rack;
      break;
    }
  }

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <AbsoluteFill
        style={{
          transformOrigin: `${focalX}% ${focalY}%`,
          transform: `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${scale.toFixed(4)}) rotate(${rotate.toFixed(3)}deg)`,
          filter: blurPx > 0.1 ? `blur(${blurPx.toFixed(2)}px)` : undefined,
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
