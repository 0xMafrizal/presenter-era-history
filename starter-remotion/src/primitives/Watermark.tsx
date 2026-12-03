import React from 'react';
import { AbsoluteFill } from 'remotion';
import { FONT_DISPLAY } from './SubtitleEngine';

export interface WatermarkProps {
  /** Top offset inside top safe zone (default 108px on 1080x1920) */
  topOffsetPx?: number;
  /** Adaptive contrast mode matching light or dark top background */
  tone?: 'on-dark' | 'on-light' | 'auto';
}

/**
 * Locked channel watermark spec:
 * - Text: "GERONIMOLOGI"
 * - Font: Bebas Neue letterspaced
 * - Size: ~30px on 1080x1920
 * - Adaptive contrast in top-center safe zone (NEVER placed on cover/thumbnail).
 */
export const Watermark: React.FC<WatermarkProps> = ({
  topOffsetPx = 108,
  tone = 'auto',
}) => {
  const color = tone === 'on-light' ? '#18181B' : '#FFFFFF';
  const opacity = tone === 'auto' ? 0.3 : 0.24;
  const textShadow =
    tone === 'on-light'
      ? '0 1px 4px rgba(255, 255, 255, 0.45)'
      : '0 1px 6px rgba(0, 0, 0, 0.55)';

  return (
    <AbsoluteFill
      style={{
        alignItems: 'center',
        justifyContent: 'flex-start',
        paddingTop: topOffsetPx,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          fontFamily: FONT_DISPLAY,
          fontSize: 30,
          letterSpacing: 7,
          color,
          opacity,
          textShadow,
          mixBlendMode: tone === 'auto' ? 'difference' : 'normal',
          userSelect: 'none',
          lineHeight: 1,
        }}
      >
        GERONIMOLOGI
      </div>
    </AbsoluteFill>
  );
};
