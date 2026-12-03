#!/usr/bin/env python3
"""
Broadcast-grade audio mastering script for presenter-era-history.

Reads any mono/stereo voice track, optional royalty-free BGM (auto-ducked under voice),
and optional SFX cues, then runs two-pass ffmpeg EBU R128 loudnorm targeting:
    I = -14.0 LUFS, TP = -1.0 dBTP, LRA = 7.0 LU
at 48 kHz stereo and prints measured output loudness.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def run_ffmpeg(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )


def measure_loudnorm(input_path: Path) -> dict[str, str]:
    res = run_ffmpeg(
        [
            "-i",
            str(input_path),
            "-af",
            "loudnorm=I=-14:TP=-1.0:LRA=7:print_format=json",
            "-f",
            "null",
            "-",
        ]
    )
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, flags=re.DOTALL)
    if not matches:
        raise RuntimeError(f"Failed to measure loudness:\n{res.stderr}")
    return json.loads(matches[-1])


def master_audio(
    voice_path: Path,
    output_path: Path,
    bgm_path: Path | None = None,
    bgm_gain_db: float = -18.0,
) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as tmpdir:
        premix_wav = Path(tmpdir) / "premix_48k_stereo.wav"

        if bgm_path:
            # Voice normalized to 48kHz stereo + BGM looped and sidechain-ducked under voice
            filter_complex = (
                f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo_main][vo_sc];"
                f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={bgm_gain_db}dB[bgm_lvl];"
                f"[bgm_lvl][vo_sc]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=320[bgm_ducked];"
                f"[vo_main][bgm_ducked]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
                f"alimiter=limit=0.95[mix]"
            )
            mix_res = run_ffmpeg(
                [
                    "-i",
                    str(voice_path),
                    "-stream_loop",
                    "-1",
                    "-i",
                    str(bgm_path),
                    "-filter_complex",
                    filter_complex,
                    "-map",
                    "[mix]",
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-c:a",
                    "pcm_s16le",
                    str(premix_wav),
                ]
            )
        else:
            mix_res = run_ffmpeg(
                [
                    "-i",
                    str(voice_path),
                    "-af",
                    "aformat=sample_rates=48000:channel_layouts=stereo,alimiter=limit=0.95",
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-c:a",
                    "pcm_s16le",
                    str(premix_wav),
                ]
            )

        if mix_res.returncode != 0:
            raise RuntimeError(f"Premix failed:\n{mix_res.stderr}")

        # Pass 1: measure premix loudness
        m = measure_loudnorm(premix_wav)

        # Pass 2: linear two-pass loudnorm to exact I=-14, TP=-1.0, LRA=7
        loudnorm_pass2 = (
            f"loudnorm=I=-14:TP=-1.0:LRA=7:linear=true:"
            f"measured_I={m['input_i']}:measured_LRA={m['input_lra']}:"
            f"measured_TP={m['input_tp']}:measured_thresh={m['input_thresh']}:"
            f"offset={m['target_offset']}"
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        codec_args = (
            ["-c:a", "pcm_s16le"]
            if output_path.suffix.lower() == ".wav"
            else ["-c:a", "aac", "-b:a", "192k"]
        )

        final_res = run_ffmpeg(
            [
                "-i",
                str(premix_wav),
                "-af",
                loudnorm_pass2,
                "-ar",
                "48000",
                "-ac",
                "2",
                *codec_args,
                str(output_path),
            ]
        )
        if final_res.returncode != 0:
            raise RuntimeError(f"Pass-2 loudnorm failed:\n{final_res.stderr}")

        return measure_loudnorm(output_path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Two-pass EBU R128 (-14 LUFS / -1.0 dBTP) audio master script."
    )
    parser.add_argument("--voice", type=Path, required=True, help="Input voiceover audio")
    parser.add_argument("--bgm", type=Path, default=None, help="Optional royalty-free BGM track")
    parser.add_argument(
        "--bgm-gain-db",
        type=float,
        default=-18.0,
        help="Base BGM gain in dB before sidechain ducking (default -18.0)",
    )
    parser.add_argument("--out", type=Path, required=True, help="Output mastered WAV/M4A path")
    args = parser.parse_args()

    if not args.voice.exists():
        print(f"[ERROR] Voice file not found: {args.voice}", file=sys.stderr)
        return 1

    measured = master_audio(
        voice_path=args.voice,
        output_path=args.out,
        bgm_path=args.bgm,
        bgm_gain_db=args.bgm_gain_db,
    )
    print(f"Mastered audio written to: {args.out}")
    print(
        f"Measured: I={measured['input_i']} LUFS | TP={measured['input_tp']} dBTP | LRA={measured['input_lra']} LU"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
