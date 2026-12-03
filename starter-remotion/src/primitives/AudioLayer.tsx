import React from 'react';
import { Audio, Sequence, useCurrentFrame } from 'remotion';

export interface VoiceWindow {
  startFrame: number;
  endFrame: number;
}

export interface SfxCue {
  id: string;
  src: string;
  frame: number;
  volume?: number;
  durationInFrames?: number;
}

export interface AudioLayerProps {
  /** Path or staticFile() URL to mastered voiceover track */
  voiceSrc?: string;
  /** Path or staticFile() URL to royalty-free BGM (from references/sumber-audio.md) */
  bgmSrc?: string;
  /** Normal BGM volume when voice is silent (0-1) */
  bgmIdleVolume?: number;
  /** Ducked BGM volume when voice is speaking (0-1) */
  bgmDuckedVolume?: number;
  /** Voice active windows used for smooth auto-ducking */
  voiceWindows?: VoiceWindow[];
  /** Frame-accurate SFX triggers aligned to motion and trigger words */
  sfxCues?: SfxCue[];
}

/**
 * Shared AudioLayer with voice-aware BGM auto-ducking and frame-accurate SFX cues.
 * Final master MP4 must still pass ffmpeg loudnorm I=-14, TP=-1.0, LRA=7 via scripts/audio_master.py.
 */
export const AudioLayer: React.FC<AudioLayerProps> = ({
  voiceSrc,
  bgmSrc,
  bgmIdleVolume = 0.24,
  bgmDuckedVolume = 0.09,
  voiceWindows = [],
  sfxCues = [],
}) => {
  const frame = useCurrentFrame();

  const isSpeaking =
    voiceWindows.length === 0
      ? Boolean(voiceSrc)
      : voiceWindows.some((w) => frame >= w.startFrame - 3 && frame <= w.endFrame + 4);

  const bgmVolume = isSpeaking ? bgmDuckedVolume : bgmIdleVolume;

  return (
    <>
      {voiceSrc ? <Audio src={voiceSrc} volume={1.0} /> : null}
      {bgmSrc ? <Audio src={bgmSrc} volume={bgmVolume} loop /> : null}
      {sfxCues.map((cue) => (
        <Sequence
          key={`${cue.id}-${cue.frame}`}
          from={cue.frame}
          durationInFrames={cue.durationInFrames ?? 60}
        >
          <Audio src={cue.src} volume={cue.volume ?? 0.65} />
        </Sequence>
      ))}
    </>
  );
};
