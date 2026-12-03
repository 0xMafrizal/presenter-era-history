import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { gsapProgress } from './easing';

export type TransitionType =
  | 'whip-pan'
  | 'zoom-blur'
  | 'flash'
  | 'film-burn'
  | 'vhs-rewind';

export interface TransitionOverlayProps {
  type: TransitionType;
  /** Local frame offset when transition starts */
  startFrame?: number;
  /** Duration in frames (recommended 8-14 frames at 30fps) */
  durationInFrames?: number;
  direction?: 'left' | 'right';
  label?: string;
}

/**
 * Shared transition package powered by GSAP easing curves:
 * whip-pan, zoom-blur, flash, film-burn, and vhs-rewind.
 * Place over scene boundaries based on scene relationship rules in references/transisi.md.
 */
export const TransitionOverlay: React.FC<TransitionOverlayProps> = ({
  type,
  startFrame = 0,
  durationInFrames = 10,
  direction = 'left',
  label = 'REW <<',
}) => {
  const frame = useCurrentFrame();
  const local = frame - startFrame;

  if (local < 0 || local >= durationInFrames) {
    return null;
  }

  const p = gsapProgress(frame, startFrame, durationInFrames, 'power3.inOut');
  const peak = Math.sin(p * Math.PI);

  if (type === 'flash') {
    return (
      <AbsoluteFill
        style={{
          backgroundColor: '#FFFFFF',
          opacity: Math.pow(peak, 1.3) * 0.92,
          pointerEvents: 'none',
        }}
      />
    );
  }

  if (type === 'film-burn') {
    const glowShift = (p - 0.5) * 35;
    return (
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at ${50 + glowShift}% ${48 - glowShift * 0.4}%, rgba(255, 224, 140, ${(peak * 0.95).toFixed(3)}) 0%, rgba(255, 96, 24, ${(peak * 0.8).toFixed(3)}) 38%, rgba(120, 18, 4, ${(peak * 0.45).toFixed(3)}) 70%, rgba(0, 0, 0, 0) 100%)`,
          mixBlendMode: 'screen',
          pointerEvents: 'none',
        }}
      />
    );
  }

  if (type === 'whip-pan') {
    const sign = direction === 'left' ? -1 : 1;
    const streakX = (p - 0.5) * 1080 * sign;
    return (
      <AbsoluteFill
        style={{
          background: `linear-gradient(90deg, rgba(15,23,42,0) 0%, rgba(15,23,42,${(peak * 0.55).toFixed(3)}) 35%, rgba(255,255,255,${(peak * 0.45).toFixed(3)}) 50%, rgba(15,23,42,${(peak * 0.55).toFixed(3)}) 65%, rgba(15,23,42,0) 100%)`,
          transform: `translateX(${streakX.toFixed(1)}px) scaleX(${(1 + peak * 1.4).toFixed(2)})`,
          filter: `blur(${(peak * 18).toFixed(1)}px)`,
          pointerEvents: 'none',
        }}
      />
    );
  }

  if (type === 'zoom-blur') {
    const scale = 1 + peak * 0.45;
    return (
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 50%, rgba(255,255,255,0) 20%, rgba(15,23,42,${(peak * 0.55).toFixed(3)}) 75%, rgba(2,6,23,${(peak * 0.85).toFixed(3)}) 100%)`,
          transform: `scale(${scale.toFixed(3)})`,
          filter: `blur(${(peak * 14).toFixed(1)}px)`,
          pointerEvents: 'none',
        }}
      />
    );
  }

  // vhs-rewind
  const jitterY = Math.sin(local * 11.7) * 18;
  const bandTop = ((local * 217) % 1600) + 80;
  return (
    <AbsoluteFill
      style={{
        backgroundColor: `rgba(12, 18, 36, ${(0.28 + peak * 0.35).toFixed(3)})`,
        backgroundImage:
          'repeating-linear-gradient(0deg, rgba(255,255,255,0.12) 0px, rgba(255,255,255,0.12) 2px, transparent 2px, transparent 8px)',
        transform: `translateY(${jitterY.toFixed(1)}px)`,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: bandTop,
          height: 86,
          background:
            'linear-gradient(180deg, rgba(56,189,248,0.0), rgba(248,250,252,0.75), rgba(244,63,94,0.45), rgba(56,189,248,0.0))',
          mixBlendMode: 'screen',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: 180,
          left: 72,
          fontFamily: "'Bebas Neue', sans-serif",
          fontSize: 64,
          letterSpacing: 6,
          color: '#F8FAFC',
          textShadow: '3px 0 0 #06B6D4, -3px 0 0 #F43F5E',
        }}
      >
        {label}
      </div>
    </AbsoluteFill>
  );
};
