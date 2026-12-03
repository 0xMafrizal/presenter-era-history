import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { loadFont as loadMontserrat } from '@remotion/google-fonts/Montserrat';
import { loadFont as loadBebasNeue } from '@remotion/google-fonts/BebasNeue';
import { gsapProgress } from './easing';

const montserrat = loadMontserrat();
const bebasNeue = loadBebasNeue();

export const FONT_PRIMARY = montserrat.fontFamily;
export const FONT_DISPLAY = bebasNeue.fontFamily;

export type StylePreset = 'presenter-era-history';

export interface SubtitleChunk {
  /** Spoken words (2-4 words recommended). Rendered lowercase verbatim with punctuation stripped. */
  text: string;
  startFrame: number;
  endFrame: number;
  /** Optional legacy field kept for JSON compatibility; neutral B&W text rule disables colored highlights. */
  highlightWord?: string;
}

export interface SubtitleEngineProps {
  chunks: SubtitleChunk[];
  preset?: StylePreset;
  /** Safe bottom offset above platform UI (default 390px on 1080x1920) */
  bottomOffsetPx?: number;
}

function sanitizeSubtitleText(raw: string): string {
  return raw
    .replace(/[.,!?;:"'()[\]{}—–-]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase();
}

/**
 * Verbatim subtitle engine locked for presenter-era-history:
 * - No background pill and no colored highlighter/stabilo
 * - Pure white (#FFFFFF) Montserrat ExtraBold (800), all lowercase
 * - Zero punctuation, verbatim to spoken timestamp
 * - Thin dark outline/shadow only for crisp readability
 * - Max 2 lines inside platform safe zone
 * - Strict 2-frame exit buffer before cut/next chunk so two chunks never overlap
 */
export const SubtitleEngine: React.FC<SubtitleEngineProps> = ({
  chunks,
  bottomOffsetPx = 390,
}) => {
  const frame = useCurrentFrame();

  const sorted = [...chunks].sort((a, b) => a.startFrame - b.startFrame);

  // Enforce strict 2-frame clear buffer before next chunk
  const activeChunk = sorted.find((chunk, index) => {
    const next = sorted[index + 1];
    const effectiveEnd = next
      ? Math.min(chunk.endFrame, next.startFrame - 2)
      : chunk.endFrame - 2;
    return frame >= chunk.startFrame && frame < effectiveEnd;
  });

  if (!activeChunk) {
    return null;
  }

  const cleanText = sanitizeSubtitleText(activeChunk.text);
  const pop = gsapProgress(frame, activeChunk.startFrame, 5, 'back.out(1.7)');

  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-end',
        alignItems: 'center',
        paddingBottom: bottomOffsetPx,
        paddingLeft: 96,
        paddingRight: 96,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          maxWidth: 860,
          transform: `scale(${(0.92 + 0.08 * pop).toFixed(3)})`,
          opacity: pop,
          backgroundColor: 'transparent',
          padding: '4px 12px',
          textAlign: 'center',
          display: '-webkit-box',
          WebkitLineClamp: 2,
          WebkitBoxOrient: 'vertical',
          overflow: 'hidden',
        }}
      >
        <span
          style={{
            fontFamily: FONT_PRIMARY,
            fontWeight: 800,
            fontSize: 56,
            lineHeight: 1.18,
            letterSpacing: 0.2,
            textTransform: 'lowercase',
            color: '#FFFFFF',
            WebkitTextStroke: '1.8px rgba(0, 0, 0, 0.88)',
            paintOrder: 'stroke fill',
            textShadow: '0 3px 10px rgba(0, 0, 0, 0.72), 0 1px 2px rgba(0, 0, 0, 0.9)',
          }}
        >
          {cleanText}
        </span>
      </div>
    </AbsoluteFill>
  );
};
