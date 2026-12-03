import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { gsapProgress, gsapStagger } from './easing';

export const BanCircle: React.FC<{
  x?: number;
  y?: number;
  size?: number;
  startFrame?: number;
}> = ({ x = 540, y = 920, size = 420, startFrame = 0 }) => {
  const frame = useCurrentFrame();
  const p = gsapProgress(frame, startFrame, 12, 'back.out(1.7)');
  const dash = 1000 * (1 - p);

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 240 240"
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `translate(-50%, -50%) scale(${(0.75 + 0.25 * p).toFixed(3)})`,
        opacity: p,
        filter: 'drop-shadow(0 12px 24px rgba(220,38,38,0.45))',
      }}
    >
      <circle
        cx="120"
        cy="120"
        r="96"
        fill="none"
        stroke="#EF4444"
        strokeWidth="22"
        strokeDasharray="1000"
        strokeDashoffset={dash}
      />
      <line
        x1="52"
        y1="52"
        x2="188"
        y2="188"
        stroke="#EF4444"
        strokeWidth="22"
        strokeLinecap="round"
        strokeDasharray="240"
        strokeDashoffset={240 * (1 - p)}
      />
    </svg>
  );
};

export const RedStampX: React.FC<{
  x?: number;
  y?: number;
  size?: number;
  label?: string;
  startFrame?: number;
}> = ({ x = 540, y = 920, size = 380, label = 'MITOS', startFrame = 0 }) => {
  const frame = useCurrentFrame();
  const p = gsapProgress(frame, startFrame, 8, 'expo.out');
  const scale = 2.1 - 1.1 * p;

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `translate(-50%, -50%) rotate(-12deg) scale(${scale.toFixed(3)})`,
        opacity: Math.min(1, p * 1.6),
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        border: '14px solid #DC2626',
        borderRadius: 20,
        padding: '18px 34px',
        backgroundColor: 'rgba(220, 38, 38, 0.14)',
        boxShadow: '0 14px 32px rgba(220, 38, 38, 0.35)',
      }}
    >
      <svg width={size * 0.42} height={size * 0.42} viewBox="0 0 120 120">
        <line x1="18" y1="18" x2="102" y2="102" stroke="#DC2626" strokeWidth="18" strokeLinecap="round" />
        <line x1="102" y1="18" x2="18" y2="102" stroke="#DC2626" strokeWidth="18" strokeLinecap="round" />
      </svg>
      <span
        style={{
          fontFamily: "'Bebas Neue', sans-serif",
          fontSize: 64,
          letterSpacing: 6,
          color: '#DC2626',
          lineHeight: 1,
          marginTop: 4,
        }}
      >
        {label}
      </span>
    </div>
  );
};

export const MagnifyingGlass: React.FC<{
  x?: number;
  y?: number;
  size?: number;
  startFrame?: number;
  children?: React.ReactNode;
}> = ({ x = 540, y = 860, size = 340, startFrame = 0, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = gsapProgress(frame, startFrame, 14, 'back.out(1.5)');
  const scanX = Math.sin((frame / fps) * 2.2) * 18;
  const scanY = Math.cos((frame / fps) * 1.7) * 10;

  return (
    <div
      style={{
        position: 'absolute',
        left: x + scanX,
        top: y + scanY,
        width: size,
        height: size,
        transform: `translate(-50%, -50%) scale(${(0.5 + 0.5 * p).toFixed(3)})`,
        opacity: p,
      }}
    >
      <div
        style={{
          width: size * 0.78,
          height: size * 0.78,
          borderRadius: '50%',
          border: '14px solid #1E293B',
          boxShadow: 'inset 0 0 28px rgba(56,189,248,0.35), 0 16px 32px rgba(0,0,0,0.4)',
          backgroundColor: 'rgba(255,255,255,0.12)',
          overflow: 'hidden',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {children}
      </div>
      <div
        style={{
          position: 'absolute',
          right: size * 0.04,
          bottom: size * 0.04,
          width: size * 0.36,
          height: 28,
          borderRadius: 14,
          backgroundColor: '#334155',
          transform: 'rotate(45deg)',
          boxShadow: '0 8px 16px rgba(0,0,0,0.35)',
        }}
      />
    </div>
  );
};

export const CartoonSmokePoof: React.FC<{
  x?: number;
  y?: number;
  startFrame?: number;
  durationInFrames?: number;
  scale?: number;
}> = ({ x = 540, y = 960, startFrame = 0, durationInFrames = 14, scale = 1 }) => {
  const frame = useCurrentFrame();
  const local = frame - startFrame;
  if (local < 0 || local >= durationInFrames) return null;

  const p = gsapProgress(frame, startFrame, durationInFrames, 'power3.out');
  const fade = 1 - gsapProgress(frame, startFrame + durationInFrames * 0.45, durationInFrames * 0.55, 'power2.out');

  const puffs = [
    { dx: -95, dy: -55, r: 74 },
    { dx: 85, dy: -65, r: 80 },
    { dx: -75, dy: 65, r: 68 },
    { dx: 90, dy: 55, r: 72 },
    { dx: 0, dy: 0, r: 96 },
  ];

  return (
    <svg
      width={440 * scale}
      height={440 * scale}
      viewBox="-220 -220 440 440"
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: 'translate(-50%, -50%)',
        opacity: fade,
        pointerEvents: 'none',
      }}
    >
      {puffs.map((puff, i) => (
        <circle
          key={i}
          cx={puff.dx * (0.4 + p * 1.15)}
          cy={puff.dy * (0.4 + p * 1.15)}
          r={puff.r * (0.5 + p * 0.65)}
          fill="#F8FAFC"
          stroke="#CBD5E1"
          strokeWidth="6"
        />
      ))}
    </svg>
  );
};

export const SparkleCluster: React.FC<{
  x?: number;
  y?: number;
  startFrame?: number;
  color?: string;
}> = ({ x = 540, y = 760, startFrame = 0, color = '#FACC15' }) => {
  const frame = useCurrentFrame();
  const stars = [
    { dx: -110, dy: -45, size: 58 },
    { dx: 105, dy: -70, size: 46 },
    { dx: 75, dy: 60, size: 38 },
  ];

  return (
    <>
      {stars.map((s, i) => {
        const p = gsapStagger(frame, i, startFrame, 10, 3, 'back.out(1.7)');
        const pulse = 0.9 + 0.14 * Math.sin((frame + i * 7) * 0.3);
        return (
          <svg
            key={i}
            width={s.size}
            height={s.size}
            viewBox="0 0 64 64"
            style={{
              position: 'absolute',
              left: x + s.dx,
              top: y + s.dy,
              transform: `translate(-50%, -50%) scale(${(p * pulse).toFixed(3)}) rotate(${(frame * 2 + i * 30) % 360}deg)`,
              opacity: p,
              pointerEvents: 'none',
            }}
          >
            <path
              d="M32 2 L39 25 L62 32 L39 39 L32 62 L25 39 L2 32 L25 25 Z"
              fill={color}
            />
          </svg>
        );
      })}
    </>
  );
};

export const SpeechBubble: React.FC<{
  text: string;
  x?: number;
  y?: number;
  startFrame?: number;
  tailSide?: 'left' | 'right';
}> = ({ text, x = 540, y = 620, startFrame = 0, tailSide = 'left' }) => {
  const frame = useCurrentFrame();
  const p = gsapProgress(frame, startFrame, 10, 'back.out(1.7)');

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: `translate(-50%, -50%) scale(${(0.6 + 0.4 * p).toFixed(3)})`,
        opacity: p,
        maxWidth: 520,
        backgroundColor: '#FFFFFF',
        color: '#0F172A',
        border: '6px solid #0F172A',
        borderRadius: 34,
        padding: '20px 30px',
        fontFamily: "'Montserrat', sans-serif",
        fontWeight: 800,
        fontSize: 34,
        lineHeight: 1.2,
        textAlign: 'center',
        boxShadow: '0 12px 0 rgba(15,23,42,0.2)',
      }}
    >
      {text}
      <div
        style={{
          position: 'absolute',
          bottom: -24,
          left: tailSide === 'left' ? 54 : undefined,
          right: tailSide === 'right' ? 54 : undefined,
          width: 0,
          height: 0,
          borderLeft: '16px solid transparent',
          borderRight: '16px solid transparent',
          borderTop: '24px solid #0F172A',
        }}
      />
    </div>
  );
};

export const GooglyEyes: React.FC<{
  x?: number;
  y?: number;
  spacing?: number;
  eyeSize?: number;
}> = ({ x = 540, y = 840, spacing = 74, eyeSize = 68 }) => {
  const frame = useCurrentFrame();
  const pupilX = Math.sin(frame * 0.25) * (eyeSize * 0.16);
  const pupilY = Math.cos(frame * 0.31) * (eyeSize * 0.16);

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: 'translate(-50%, -50%)',
        display: 'flex',
        gap: spacing - eyeSize,
      }}
    >
      {[0, 1].map((eye) => (
        <div
          key={eye}
          style={{
            width: eyeSize,
            height: eyeSize,
            borderRadius: '50%',
            backgroundColor: '#FFFFFF',
            border: '5px solid #0F172A',
            position: 'relative',
            boxShadow: '0 6px 12px rgba(0,0,0,0.25)',
          }}
        >
          <div
            style={{
              width: eyeSize * 0.44,
              height: eyeSize * 0.44,
              borderRadius: '50%',
              backgroundColor: '#0F172A',
              position: 'absolute',
              left: '50%',
              top: '50%',
              transform: `translate(-50%, -50%) translate(${(pupilX * (eye === 0 ? 1 : 0.85)).toFixed(1)}px, ${pupilY.toFixed(1)}px)`,
            }}
          />
        </div>
      ))}
    </div>
  );
};

export const BalanceScaleRig: React.FC<{
  leftLabel: string;
  rightLabel: string;
  /** Positive tilts right side down, negative tilts left side down */
  targetTiltDeg?: number;
  startFrame?: number;
  x?: number;
  y?: number;
}> = ({
  leftLabel,
  rightLabel,
  targetTiltDeg = 14,
  startFrame = 0,
  x = 540,
  y = 980,
}) => {
  const frame = useCurrentFrame();
  const p = gsapProgress(frame, startFrame, 20, 'elastic.out(1, 0.5)');
  const deg = targetTiltDeg * p;

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        width: 680,
        height: 420,
        transform: 'translate(-50%, -50%)',
      }}
    >
      {/* Pillar */}
      <div
        style={{
          position: 'absolute',
          left: '50%',
          bottom: 20,
          width: 24,
          height: 290,
          transform: 'translateX(-50%)',
          backgroundColor: '#334155',
          borderRadius: 12,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: '50%',
          bottom: 0,
          width: 220,
          height: 26,
          transform: 'translateX(-50%)',
          backgroundColor: '#1E293B',
          borderRadius: 12,
        }}
      />
      {/* Beam */}
      <div
        style={{
          position: 'absolute',
          left: 60,
          right: 60,
          top: 100,
          height: 18,
          backgroundColor: '#E5E7EB',
          borderRadius: 9,
          transformOrigin: '50% 50%',
          transform: `rotate(${deg.toFixed(2)}deg)`,
        }}
      >
        <div
          style={{
            position: 'absolute',
            left: -20,
            top: 24,
            width: 190,
            padding: '12px 16px',
            borderRadius: 18,
            backgroundColor: '#09090B',
            color: '#FFFFFF',
            border: '3px solid #FFFFFF',
            fontFamily: "'Montserrat', sans-serif",
            fontWeight: 800,
            fontSize: 24,
            textAlign: 'center',
            transform: `rotate(${(-deg).toFixed(2)}deg)`,
          }}
        >
          {leftLabel}
        </div>
        <div
          style={{
            position: 'absolute',
            right: -20,
            top: 24,
            width: 190,
            padding: '12px 16px',
            borderRadius: 18,
            backgroundColor: '#FFFFFF',
            color: '#09090B',
            border: '3px solid #09090B',
            fontFamily: "'Montserrat', sans-serif",
            fontWeight: 800,
            fontSize: 24,
            textAlign: 'center',
            transform: `rotate(${(-deg).toFixed(2)}deg)`,
          }}
        >
          {rightLabel}
        </div>
      </div>
    </div>
  );
};

export const BigCounter: React.FC<{
  from: number;
  to: number;
  suffix?: string;
  label?: string;
  startFrame?: number;
  durationInFrames?: number;
  x?: number;
  y?: number;
}> = ({
  from,
  to,
  suffix = '',
  label,
  startFrame = 0,
  durationInFrames = 24,
  x = 540,
  y = 480,
}) => {
  const frame = useCurrentFrame();
  const p = gsapProgress(frame, startFrame, durationInFrames, 'power3.out');
  const value = Math.round(from + (to - from) * p);

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        transform: 'translate(-50%, -50%)',
        textAlign: 'center',
      }}
    >
      <div
        style={{
          fontFamily: "'Bebas Neue', sans-serif",
          fontSize: 156,
          lineHeight: 0.92,
          letterSpacing: 4,
          color: '#FFFFFF',
          WebkitTextStroke: '3px rgba(0, 0, 0, 0.85)',
          paintOrder: 'stroke fill',
          textShadow: '0 8px 24px rgba(0,0,0,0.65)',
        }}
      >
        {value.toLocaleString('id-ID')}
        {suffix}
      </div>
      {label ? (
        <div
          style={{
            fontFamily: "'Montserrat', sans-serif",
            fontWeight: 800,
            fontSize: 30,
            color: '#FFFFFF',
            textTransform: 'uppercase',
            letterSpacing: 2,
            marginTop: 8,
            textShadow: '0 3px 10px rgba(0,0,0,0.75)',
          }}
        >
          {label}
        </div>
      ) : null}
    </div>
  );
};
