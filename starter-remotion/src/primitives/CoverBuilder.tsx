import React from 'react';
import { AbsoluteFill, Img } from 'remotion';
import { FONT_DISPLAY, FONT_PRIMARY } from './SubtitleEngine';

export interface CoverBuilderProps {
  /** Short punchy title inside safe zone (2-4 lines max) */
  title: string;
  /** Optional highlighted kicker tag */
  kicker?: string;
  /** Clean episode cutout image URL (NEVER a raw film screenshot) */
  heroCutoutSrc?: string;
  /** Alternative React/SVG cutout node when rendering starter demo */
  heroNode?: React.ReactNode;
  /** Background gradient or image */
  background?: string;
  /** Minimum clean vertical gap between title block and hero visual (locked >= 52px) */
  titleToVisualGapPx?: number;
}

/**
 * Locked CoverBuilder (1080x1920):
 * - Built from clean episode cutout (not a video frame grab)
 * - Hero displayed at full video scale
 * - Title inside platform safe zone with >= 52px clean gap from visual
 * - ZERO watermark (by channel rule, thumbnail/cover never contains watermark)
 */
export const CoverBuilder: React.FC<CoverBuilderProps> = ({
  title,
  kicker,
  heroCutoutSrc,
  heroNode,
  background = 'radial-gradient(circle at 50% 35%, #1E293B 0%, #09090B 78%)',
  titleToVisualGapPx = 64,
}) => {
  const safeGap = Math.max(52, titleToVisualGapPx);

  return (
    <AbsoluteFill
      style={{
        background,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'flex-start',
        paddingTop: 220,
        paddingBottom: 280,
        paddingLeft: 84,
        paddingRight: 84,
        boxSizing: 'border-box',
      }}
    >
      {/* Title Block in Safe Zone */}
      <div
        style={{
          width: '100%',
          textAlign: 'center',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 16,
          marginBottom: safeGap,
        }}
      >
        {kicker ? (
          <div
            style={{
              fontFamily: FONT_DISPLAY,
              fontSize: 44,
              letterSpacing: 5,
              color: '#09090B',
              backgroundColor: '#FFFFFF',
              padding: '8px 26px',
              borderRadius: 12,
              lineHeight: 1.05,
            }}
          >
            {kicker}
          </div>
        ) : null}
        <h1
          style={{
            margin: 0,
            fontFamily: FONT_PRIMARY,
            fontWeight: 900,
            fontSize: 78,
            lineHeight: 1.08,
            color: '#FFFFFF',
            textTransform: 'uppercase',
            textShadow: '0 8px 24px rgba(0,0,0,0.65)',
          }}
        >
          {title}
        </h1>
      </div>

      {/* Hero Cutout at Video Scale (>=52px below title, no overlap) */}
      <div
        style={{
          flex: 1,
          width: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          filter: 'drop-shadow(0 28px 42px rgba(0,0,0,0.55))',
        }}
      >
        {heroCutoutSrc ? (
          <Img
            src={heroCutoutSrc}
            style={{ maxWidth: '88%', maxHeight: '100%', objectFit: 'contain' }}
          />
        ) : (
          heroNode
        )}
      </div>
    </AbsoluteFill>
  );
};
