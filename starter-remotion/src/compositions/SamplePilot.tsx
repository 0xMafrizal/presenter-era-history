import React from 'react';
import { AbsoluteFill, Sequence } from 'remotion';
import {
  AudioLayer,
  BigCounter,
  CameraRig,
  CoverBuilder,
  FONT_DISPLAY,
  MagnifyingGlass,
  PoseSwapCutout,
  SlideInCutout,
  SparkleCluster,
  SubtitleChunk,
  SubtitleEngine,
  TransitionOverlay,
  TwoPartPivotRig,
  Watermark,
} from '../primitives';

export const SAMPLE_PILOT_DURATION_FRAMES = 240; // 8 seconds @ 30fps geometric placeholder demo

const SAMPLE_SUBTITLES: SubtitleChunk[] = [
  { text: 'kalau uang kertas', startFrame: 0, endFrame: 36 },
  { text: 'hilang besok kamu', startFrame: 38, endFrame: 76 },
  { text: 'ribuan tahun lalu', startFrame: 80, endFrame: 128 },
  { text: 'gaji dibayar garam', startFrame: 132, endFrame: 178 },
  { text: 'sekarang scan qr', startFrame: 182, endFrame: 238 },
];

/**
 * Geometric placeholder rig node used ONLY for starter compilation/preview.
 * Production episodes MUST bind real owner face PNG cutouts from private local path
 * `presenter-assets-private/cutouts/` + `presenter-assets-private/anchor.json`.
 */
const PresenterPlaceholderRig: React.FC<{ eraLabel: string; outfitColor: string }> = ({
  eraLabel,
  outfitColor,
}) => (
  <div
    style={{
      width: 260,
      height: 340,
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'flex-end',
      fontFamily: FONT_DISPLAY,
    }}
  >
    <div
      style={{
        width: 150,
        height: 150,
        borderRadius: '50%',
        backgroundColor: '#E5E7EB',
        border: '6px solid #111827',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: '#111827',
        fontSize: 28,
        letterSpacing: 2,
      }}
    >
      PRIVATE FACE
    </div>
    <div
      style={{
        width: 220,
        height: 170,
        marginTop: -12,
        borderRadius: '44px 44px 16px 16px',
        backgroundColor: outfitColor,
        border: '6px solid #111827',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: '#FFFFFF',
        fontSize: 34,
        letterSpacing: 2,
      }}
    >
      {eraLabel}
    </div>
  </div>
);

/**
 * Starter demonstration composition wiring Presenter Era History primitives together
 * (no private face assets stored in repo; uses geometric placeholders only).
 * Consecutive beats use distinct CameraRig modes: push -> blur-rack -> punch-in -> pov-2.5d.
 */
export const SamplePilot: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#09090B' }}>
      {/* Beat 1: Establishing background -> SlideInCutout presenter */}
      <Sequence from={0} durationInFrames={80}>
        <CameraRig mode="push" durationInFrames={80}>
          <AbsoluteFill
            style={{
              background: 'linear-gradient(180deg, #1E293B 0%, #0F172A 100%)',
            }}
          />
          <SlideInCutout from="bottom" x={540} y={1020} width={280}>
            <PresenterPlaceholderRig eraLabel="MODERN" outfitColor="#334155" />
          </SlideInCutout>
          <SparkleCluster x={540} y={640} startFrame={12} />
        </CameraRig>
      </Sequence>

      {/* Transition 1: Flash */}
      <TransitionOverlay type="flash" startFrame={74} durationInFrames={8} />

      {/* Beat 2: Blur-rack prop landing + BigCounter (neutral B&W) */}
      <Sequence from={80} durationInFrames={54}>
        <CameraRig mode="blur-rack" durationInFrames={54}>
          <AbsoluteFill
            style={{
              background: 'radial-gradient(circle at 50% 40%, #27272A 0%, #09090B 80%)',
            }}
          />
          <BigCounter from={100} to={600} label="TAHUN ERA" x={540} y={460} />
          <TwoPartPivotRig
            width={260}
            height={340}
            x={540}
            y={1040}
            baseLayer={<PresenterPlaceholderRig eraLabel="ROMAWI" outfitColor="#475569" />}
            pivotLayer={<div />}
          />
        </CameraRig>
      </Sequence>

      {/* Transition 2: Whip Pan */}
      <TransitionOverlay type="whip-pan" startFrame={128} durationInFrames={10} />

      {/* Beat 3: Fast Outfit Montage at identical composition */}
      <Sequence from={134} durationInFrames={50}>
        <CameraRig mode="punch-in" durationInFrames={50}>
          <AbsoluteFill
            style={{
              background: 'linear-gradient(160deg, #18181B 0%, #09090B 100%)',
            }}
          />
          <BigCounter from={600} to={1024} label="ERA KOIN" x={540} y={460} />
          <PoseSwapCutout
            poses={[
              <PresenterPlaceholderRig key="e1" eraLabel="LYDIA" outfitColor="#3F3F46" />,
              <PresenterPlaceholderRig key="e2" eraLabel="NUSANTARA" outfitColor="#52525B" />,
              <PresenterPlaceholderRig key="e3" eraLabel="SONG" outfitColor="#27272A" />,
            ]}
            holdFrames={14}
            x={540}
            y={1040}
          />
        </CameraRig>
      </Sequence>

      {/* Transition 3: Zoom Blur */}
      <TransitionOverlay type="zoom-blur" startFrame={178} durationInFrames={10} />

      {/* Beat 4: Payoff POV 2.5D + MagnifyingGlass */}
      <Sequence from={184} durationInFrames={56}>
        <CameraRig
          mode="pov-2.5d"
          durationInFrames={56}
          povFocusShift="back-to-front"
          backLayer={
            <AbsoluteFill
              style={{
                background: 'linear-gradient(180deg, #111827 0%, #09090B 100%)',
              }}
            />
          }
          midLayer={
            <SlideInCutout from="right" x={540} y={1040} width={280}>
              <PresenterPlaceholderRig eraLabel="QR ERA" outfitColor="#1F2937" />
            </SlideInCutout>
          }
          frontLayer={<MagnifyingGlass x={760} y={840} size={240} startFrame={8} />}
        />
      </Sequence>

      {/* Shared AudioLayer (wire voiceSrc, bgmSrc, and sfxCues per episode) */}
      <AudioLayer />

      {/* Locked Verbatim SubtitleEngine */}
      <SubtitleEngine chunks={SAMPLE_SUBTITLES} preset="presenter-era-history" />

      {/* Locked Channel Watermark */}
      <Watermark />
    </AbsoluteFill>
  );
};

export const SampleCover: React.FC = () => (
  <CoverBuilder
    kicker="PRESENTER ERA HISTORY"
    title="SEJARAH UANG DARI GARAM KE QR"
    heroNode={<PresenterPlaceholderRig eraLabel="PILOT" outfitColor="#334155" />}
  />
);
