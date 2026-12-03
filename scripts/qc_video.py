#!/usr/bin/env python3
"""
Automated QC script for presenter-era-history.

Verdicts:
  - PASS    : all executed checks pass locked thresholds
  - FAIL    : one or more quality/rule gates failed (never downgraded to PASS)
  - BLOCKED : required input, external resource, private face asset, or tool is missing/inaccessible

Checks:
1. Video proportion & format: 1080x1920 (9:16 vertical), 30fps
2. Loudness: PASS iff -15.0 <= integrated_lufs <= -13.0 AND true_peak <= -1.0 dBTP
3. Freeze frame: FAIL iff any total static freeze > 0.7 seconds
4. Double subtitle: FAIL iff two subtitle chunks overlap by > 2 frames
5. Duplicate registry: FAIL iff episode combination matches an existing row in references/registry-episode.md
6. Beat table, visual density, & anti-slideshow:
   - Required beat fields present (start/end frame, kalimat_naskah, kata_pemicu, a_roll, b_roll, c_roll, aset, sumber, status_sinkron)
   - Meaningful visual state duration <= 4.0s (slow camera & subtitle swaps do not reset visual state)
   - Slideshow / camera-only / subtitle-only motion -> FAIL (even if freeze-detect passes)
   - IMAGE assets must prove rig/layer motion (not camera zoom only)
   - B-roll column non-empty and must not be filled with standalone C-roll/overlay
   - Scene sync (subjek, aksi, lokasi, era, named person visible, status_sinkron == SYNC)
7. Sources & attribution completeness:
   - Locked footage sources (Wikimedia Commons, Pexels, Pixabay, Unsplash, Coverr, Mixkit)
   - Explicit author, uploader, and kontributor_asli distinction + link, lisensi, tanggal_ambil
   - Generated assets logged as generated with prompt & single IMAGE/VIDEO label
   - Audio Openverse CC0 fields (title, creator, license=cc0, license_url, foreign_landing_url)
   - Computes actual synced real vs generated ratio (failed-sync assets excluded from real count)
8. Presenter Era private asset hygiene:
   - Verifies presenter-assets-private/ is git-ignored and zero owner face PNG/ZIP/anchor.json files are tracked in Git.
   - Supports PRESENTER_ASSETS_PRIVATE_DIR env var (default: presenter-assets-private/).
9. Presenter full-body rig, neck-collar zoom check, & prop-in-hand:
   - rig_mode must be full_body_rig (rejects head+neck cutout pasted onto headless outfit)
   - neck_collar_zoom_check must be pass for all outfits
   - prop_in_hand must be true for all prop beats (prop lands in presenter's hand & synced to kata_pemicu)

Exit codes: 0 = PASS, 1 = FAIL, 2 = BLOCKED.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


LOUDNESS_MIN_LUFS = -15.0
LOUDNESS_MAX_LUFS = -13.0
TRUE_PEAK_MAX_DBTP = -1.0
FREEZE_MAX_SECONDS = 0.7
SUBTITLE_MAX_OVERLAP_FRAMES = 2
MAX_VISUAL_STATE_SECONDS = 4.0
TARGET_ASPECT_RATIO = 1080 / 1920  # 0.5625

LOCKED_FOOTAGE_SOURCES = {
    "wikimedia commons",
    "pexels",
    "pixabay",
    "unsplash",
    "coverr",
    "mixkit",
}

ALLOWED_AUDIO_SOURCES = {
    "openverse",
    "openverse cc0",
    "real sfx",
    "real-sfx",
    "earshot",
    "mixkit",
    "freesound cc0",
    "freesound",
    "pixabay",
    "sonniss gdc",
    "99sounds",
    "zapsplat",
}

REQUIRED_BEAT_FIELDS = [
    "start_frame",
    "end_frame",
    "kalimat_naskah",
    "kata_pemicu",
    "a_roll",
    "b_roll",
    "c_roll",
    "aset",
    "sumber",
    "status_sinkron",
]

C_ROLL_ONLY_KEYWORDS = (
    "label",
    "counter",
    "panah",
    "arrow",
    "diagram",
    "badge",
    "penanda informasi",
    "teks layar",
    "c-roll",
    "overlay informasi",
)

CAMERA_ONLY_MOTION_MODES = {
    "camera_only",
    "slow_camera",
    "subtitle_only",
    "camera_and_subtitle_only",
    "static",
    "none",
    "zoom_only",
    "pan_only",
}

REQUIRED_RIG_MODE = "full_body_rig"

FORBIDDEN_HEAD_PASTE_PATTERNS = (
    "outfit tanpa kepala",
    "headless outfit",
    "headless_outfit",
    "kepala tempel",
    "kepala-tempel",
    "kepala+leher ditempel",
    "kepala_tempel",
    "head_paste",
    "head-paste",
    "pasted_head",
    "head_neck_cutout",
    "floating_head",
)

PROP_TEXT_REGEX = re.compile(r"\b(prop|properti)\b", flags=re.IGNORECASE)


def run_cmd(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )


def probe_video_stream(video_path: Path) -> dict[str, Any]:
    if not shutil.which("ffprobe"):
        return {"blocked": True, "error": "ffprobe not found on PATH"}
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,r_frame_rate,duration",
        "-of",
        "json",
        str(video_path),
    ]
    res = run_cmd(cmd)
    if res.returncode != 0:
        return {"error": res.stderr.strip()}
    data = json.loads(res.stdout or "{}")
    streams = data.get("streams", [])
    if not streams:
        return {"error": "No video stream found"}
    st = streams[0]
    fps_raw = st.get("r_frame_rate", "0/1")
    num, den = (fps_raw.split("/") + ["1"])[:2]
    fps = round(float(num) / max(1.0, float(den)), 2)
    return {
        "width": int(st.get("width", 0)),
        "height": int(st.get("height", 0)),
        "fps": fps,
        "duration_sec": round(float(st.get("duration", 0.0)), 2)
        if st.get("duration")
        else None,
    }


def check_video_proportion(stream_info: dict[str, Any]) -> dict[str, Any]:
    if stream_info.get("blocked"):
        return {"status": "BLOCKED", "reason": stream_info.get("error", "ffprobe unavailable")}
    w = int(stream_info.get("width") or 0)
    h = int(stream_info.get("height") or 0)
    fps = float(stream_info.get("fps") or 0.0)
    if w <= 0 or h <= 0:
        return {"status": "FAIL", "reason": "Missing or invalid video dimensions"}
    ratio = w / h
    ratio_ok = abs(ratio - TARGET_ASPECT_RATIO) <= 0.01 and w == 1080 and h == 1920
    fps_ok = abs(fps - 30.0) <= 0.5
    passed = ratio_ok and fps_ok
    reasons = []
    if not ratio_ok:
        reasons.append(f"dimensions={w}x{h} (expected 1080x1920 / 9:16)")
    if not fps_ok:
        reasons.append(f"fps={fps} (expected 30fps)")
    return {
        "status": "PASS" if passed else "FAIL",
        "width": w,
        "height": h,
        "fps": fps,
        "aspect_ratio": round(ratio, 4),
        "reason": "OK (1080x1920 9:16 @ 30fps)" if passed else "; ".join(reasons),
    }


def check_loudness(video_path: Path) -> dict[str, Any]:
    if not shutil.which("ffmpeg"):
        return {"status": "BLOCKED", "reason": "ffmpeg not found on PATH"}
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video_path),
        "-af",
        "loudnorm=I=-14:TP=-1.0:LRA=7:print_format=json",
        "-f",
        "null",
        "-",
    ]
    res = run_cmd(cmd)
    stderr = res.stderr
    json_match = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, flags=re.DOTALL)
    if not json_match:
        return {
            "status": "FAIL",
            "reason": "Unable to parse ffmpeg loudnorm JSON (missing audio track or ffmpeg error).",
            "integrated_lufs": None,
            "true_peak_dbtp": None,
            "lra_lu": None,
        }

    stats = json.loads(json_match[-1])
    try:
        integrated_lufs = float(stats["input_i"])
        true_peak_dbtp = float(stats["input_tp"])
        lra_lu = float(stats.get("input_lra", 0.0))
    except (KeyError, ValueError):
        return {
            "status": "FAIL",
            "reason": f"Non-numeric loudness stats returned: {stats}",
            "integrated_lufs": None,
            "true_peak_dbtp": None,
            "lra_lu": None,
        }

    lufs_ok = LOUDNESS_MIN_LUFS <= integrated_lufs <= LOUDNESS_MAX_LUFS
    tp_ok = true_peak_dbtp <= TRUE_PEAK_MAX_DBTP
    passed = lufs_ok and tp_ok

    reasons = []
    if not lufs_ok:
        reasons.append(
            f"integrated_lufs={integrated_lufs:.2f} outside [{LOUDNESS_MIN_LUFS}, {LOUDNESS_MAX_LUFS}] LUFS"
        )
    if not tp_ok:
        reasons.append(
            f"true_peak={true_peak_dbtp:.2f} exceeds {TRUE_PEAK_MAX_DBTP:.1f} dBTP"
        )

    return {
        "status": "PASS" if passed else "FAIL",
        "integrated_lufs": round(integrated_lufs, 2),
        "true_peak_dbtp": round(true_peak_dbtp, 2),
        "lra_lu": round(lra_lu, 2),
        "threshold": f"{LOUDNESS_MIN_LUFS} to {LOUDNESS_MAX_LUFS} LUFS, TP <= {TRUE_PEAK_MAX_DBTP} dBTP",
        "reason": "OK" if passed else "; ".join(reasons),
    }


def check_freeze_frames(video_path: Path, noise_tolerance: float = 0.002) -> dict[str, Any]:
    if not shutil.which("ffmpeg"):
        return {"status": "BLOCKED", "reason": "ffmpeg not found on PATH"}
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video_path),
        "-vf",
        f"freezedetect=n={noise_tolerance}:d={FREEZE_MAX_SECONDS + 0.01:.2f}",
        "-f",
        "null",
        "-",
    ]
    res = run_cmd(cmd)
    stderr = res.stderr

    starts = [float(m) for m in re.findall(r"freeze_start:\s*([0-9.]+)", stderr)]
    ends = [float(m) for m in re.findall(r"freeze_end:\s*([0-9.]+)", stderr)]
    durations = [float(m) for m in re.findall(r"freeze_duration:\s*([0-9.]+)", stderr)]

    segments = []
    for idx, dur in enumerate(durations):
        seg_start = starts[idx] if idx < len(starts) else None
        seg_end = ends[idx] if idx < len(ends) else None
        if dur > FREEZE_MAX_SECONDS:
            segments.append(
                {
                    "start_sec": round(seg_start, 3) if seg_start is not None else None,
                    "end_sec": round(seg_end, 3) if seg_end is not None else None,
                    "duration_sec": round(dur, 3),
                }
            )

    if len(starts) > len(durations):
        probe = probe_video_stream(video_path)
        total_dur = probe.get("duration_sec")
        if total_dur is not None:
            tail_dur = total_dur - starts[-1]
            if tail_dur > FREEZE_MAX_SECONDS:
                segments.append(
                    {
                        "start_sec": round(starts[-1], 3),
                        "end_sec": round(total_dur, 3),
                        "duration_sec": round(tail_dur, 3),
                    }
                )

    max_freeze = max((s["duration_sec"] for s in segments), default=0.0)
    passed = len(segments) == 0

    return {
        "status": "PASS" if passed else "FAIL",
        "freeze_count": len(segments),
        "max_freeze_sec": round(max_freeze, 3),
        "threshold": f"<= {FREEZE_MAX_SECONDS}s static freeze",
        "segments": segments,
        "reason": "OK (no static freeze > 0.7s)"
        if passed
        else f"Found {len(segments)} static freeze segment(s) > {FREEZE_MAX_SECONDS}s (max {max_freeze:.2f}s)",
    }


def _extract_subtitle_chunks(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("subtitles", "subtitle_chunks", "chunks"):
            if isinstance(data.get(key), list):
                return data[key]
    return []


def check_double_subtitles(subtitles_path: Path, fps: float = 30.0) -> dict[str, Any]:
    raw = json.loads(subtitles_path.read_text(encoding="utf-8"))
    chunks = _extract_subtitle_chunks(raw)
    if not chunks:
        return {
            "status": "SKIP",
            "checked_chunks": 0,
            "max_overlap_frames": 0,
            "overlaps": [],
            "reason": "No subtitle chunks array found in JSON.",
        }

    normalized = []
    for i, c in enumerate(chunks):
        if "startFrame" in c and "endFrame" in c:
            s_frame = int(c["startFrame"])
            e_frame = int(c["endFrame"])
        elif "start_frame" in c and "end_frame" in c:
            s_frame = int(c["start_frame"])
            e_frame = int(c["end_frame"])
        elif "start_sec" in c and "end_sec" in c:
            s_frame = round(float(c["start_sec"]) * fps)
            e_frame = round(float(c["end_sec"]) * fps)
        else:
            continue
        normalized.append(
            {
                "index": i,
                "text": str(c.get("text", "")).strip(),
                "start_frame": s_frame,
                "end_frame": e_frame,
            }
        )

    normalized.sort(key=lambda item: (item["start_frame"], item["end_frame"]))

    overlaps = []
    max_overlap = 0
    for i in range(len(normalized)):
        a = normalized[i]
        for j in range(i + 1, len(normalized)):
            b = normalized[j]
            if b["start_frame"] >= a["end_frame"]:
                break
            overlap_frames = min(a["end_frame"], b["end_frame"]) - b["start_frame"]
            if overlap_frames > max_overlap:
                max_overlap = overlap_frames
            if overlap_frames > SUBTITLE_MAX_OVERLAP_FRAMES:
                overlaps.append(
                    {
                        "chunk_a": a["text"],
                        "chunk_b": b["text"],
                        "overlap_frames": overlap_frames,
                        "range": [b["start_frame"], min(a["end_frame"], b["end_frame"])],
                    }
                )

    passed = len(overlaps) == 0
    return {
        "status": "PASS" if passed else "FAIL",
        "checked_chunks": len(normalized),
        "max_overlap_frames": max_overlap,
        "threshold": f"<= {SUBTITLE_MAX_OVERLAP_FRAMES} frames overlap",
        "overlaps": overlaps,
        "reason": "OK (no double subtitle > 2 frames)"
        if passed
        else f"Found {len(overlaps)} double-subtitle overlap(s) > {SUBTITLE_MAX_OVERLAP_FRAMES} frames",
    }


def _norm(val: Any) -> str:
    return re.sub(r"\s+", " ", str(val or "").strip().lower())


def _looks_like_c_roll_only(b_roll_val: Any, beat: dict[str, Any]) -> bool:
    if beat.get("b_roll_is_c_roll") is True:
        return True
    if beat.get("b_roll_attached_to_footage") is False:
        return True
    b_type = _norm(beat.get("b_roll_type"))
    if b_type in {"c-roll", "c_roll", "overlay", "standalone_overlay", "info_overlay"}:
        return True
    txt = _norm(b_roll_val)
    if not txt or txt in {"-", "—", "none", "kosong", "n/a"}:
        return False  # empty is caught separately
    # If text explicitly mentions C-roll-only artifacts without footage/animation attachment keywords
    has_c_roll_kw = any(kw in txt for kw in C_ROLL_ONLY_KEYWORDS)
    has_footage_attach_kw = any(
        kw in txt
        for kw in (
            "footage",
            "klip",
            "video",
            "menempel",
            "melekat",
            "paralaks",
            "parallax",
            "rig",
            "properti",
            "arsip",
            "cutout",
            "kolase",
        )
    )
    return has_c_roll_kw and not has_footage_attach_kw


def check_beat_table(beat_data: dict[str, Any], fps: float = 30.0) -> dict[str, Any]:
    beats = beat_data.get("beat_table") or beat_data.get("beats") or []
    if not isinstance(beats, list) or len(beats) == 0:
        return {
            "status": "FAIL",
            "beat_count": 0,
            "reason": "Beat table is missing or empty.",
        }

    missing_fields_errors: list[str] = []
    empty_b_roll_errors: list[str] = []
    c_roll_in_b_roll_errors: list[str] = []
    state_over_4s_errors: list[str] = []
    slideshow_errors: list[str] = []
    image_motion_errors: list[str] = []
    sync_errors: list[str] = []

    max_state_sec = 0.0
    accumulated_state_sec = 0.0
    total_duration_sec = 0.0
    synced_real_count = 0
    synced_gen_count = 0
    unsynced_count = 0

    for idx, beat in enumerate(beats):
        bid = beat.get("beat", idx + 1)
        # 1. Required fields check
        missing = [f for f in REQUIRED_BEAT_FIELDS if f not in beat]
        if missing:
            missing_fields_errors.append(f"beat {bid}: missing fields {missing}")

        sf = int(beat.get("start_frame", 0))
        ef = int(beat.get("end_frame", sf))
        dur_sec = max(0.0, (ef - sf) / max(1.0, fps))
        total_duration_sec += dur_sec

        # 2. Meaningful visual change & slideshow / camera-only detection
        motion_src = _norm(beat.get("motion_source", ""))
        meaningful_change = beat.get("meaningful_visual_change", True)
        is_camera_or_sub_only = motion_src in CAMERA_ONLY_MOTION_MODES or meaningful_change is False
        if is_camera_or_sub_only:
            slideshow_errors.append(
                f"beat {bid}: motion comes only from slow camera/subtitle (motion_source='{motion_src}', meaningful_visual_change={meaningful_change})"
            )
            accumulated_state_sec += dur_sec
        else:
            accumulated_state_sec = dur_sec

        if accumulated_state_sec > max_state_sec:
            max_state_sec = accumulated_state_sec
        if accumulated_state_sec > MAX_VISUAL_STATE_SECONDS:
            state_over_4s_errors.append(
                f"beat {bid}: meaningful visual state lasts {accumulated_state_sec:.2f}s (> {MAX_VISUAL_STATE_SECONDS:.1f}s)"
            )

        # 3. B-roll non-empty and not C-roll/overlay
        b_roll_val = str(beat.get("b_roll", "") or "").strip()
        if not b_roll_val or _norm(b_roll_val) in {"-", "—", "none", "kosong", "n/a"}:
            empty_b_roll_errors.append(f"beat {bid}: B-roll column is empty")
        elif _looks_like_c_roll_only(b_roll_val, beat):
            c_roll_in_b_roll_errors.append(
                f"beat {bid}: B-roll filled with standalone C-roll/overlay ('{b_roll_val}')"
            )

        # 4. IMAGE asset must have proven rig/layer motion (not camera zoom only)
        asset_label = str(beat.get("footage_type") or beat.get("asset_label") or "").strip().upper()
        if asset_label == "IMAGE":
            rig_motion = beat.get("rig_layer_motion")
            has_rig_motion = False
            if isinstance(rig_motion, bool):
                has_rig_motion = rig_motion
            elif isinstance(rig_motion, str):
                rm = _norm(rig_motion)
                has_rig_motion = bool(rm) and rm not in {
                    "none",
                    "tidak ada",
                    "camera_only",
                    "zoom_only",
                    "pan_only",
                    "static",
                    "-",
                }
            elif isinstance(rig_motion, list):
                has_rig_motion = len(rig_motion) > 0
            if not has_rig_motion:
                image_motion_errors.append(
                    f"beat {bid}: IMAGE asset lacks proven rig/layer motion (camera zoom alone is invalid)"
                )

        # 5. Scene synchronization check (subjek, aksi, lokasi, era, named person)
        sync_status = str(beat.get("status_sinkron", "")).strip().upper()
        sync_ok = sync_status in {"SYNC", "SINKRON"}
        if not sync_ok:
            sync_errors.append(f"beat {bid}: status_sinkron='{sync_status}' (must be SYNC)")

        sync_dims = beat.get("sync_checks")
        if isinstance(sync_dims, dict):
            failed_dims = [k for k in ("subjek", "aksi", "lokasi", "era") if sync_dims.get(k) is False]
            if failed_dims:
                sync_ok = False
                sync_errors.append(f"beat {bid}: failed sync dimensions {failed_dims}")
            if sync_dims.get("named_person") and sync_dims.get("named_person_visible") is False:
                sync_ok = False
                sync_errors.append(
                    f"beat {bid}: named person '{sync_dims.get('named_person')}' not visibly shown"
                )

        if not str(beat.get("kata_pemicu", "")).strip():
            sync_ok = False
            sync_errors.append(f"beat {bid}: missing kata_pemicu")

        # Count synced real vs generated ratio (failed-sync assets NEVER count as valid real assets)
        src_kind = _norm(beat.get("sumber_jenis") or beat.get("sumber"))
        if not sync_ok:
            unsynced_count += 1
        elif "generated" in src_kind or "ai" in src_kind:
            synced_gen_count += 1
        else:
            synced_real_count += 1

    all_errors = (
        missing_fields_errors
        + empty_b_roll_errors
        + c_roll_in_b_roll_errors
        + state_over_4s_errors
        + slideshow_errors
        + image_motion_errors
        + sync_errors
    )
    total_synced = synced_real_count + synced_gen_count
    real_ratio_pct = round((synced_real_count / total_synced) * 100, 1) if total_synced else 0.0
    gen_ratio_pct = round((synced_gen_count / total_synced) * 100, 1) if total_synced else 0.0
    beats_per_10s = round((len(beats) / max(0.1, total_duration_sec)) * 10, 2)

    passed = len(all_errors) == 0
    return {
        "status": "PASS" if passed else "FAIL",
        "beat_count": len(beats),
        "total_duration_sec": round(total_duration_sec, 2),
        "beats_per_10s": beats_per_10s,
        "max_visual_state_sec": round(max_state_sec, 2),
        "synced_ratio": {
            "real_count": synced_real_count,
            "generated_count": synced_gen_count,
            "excluded_unsynced_count": unsynced_count,
            "real_pct": real_ratio_pct,
            "generated_pct": gen_ratio_pct,
        },
        "errors": {
            "missing_fields": missing_fields_errors,
            "empty_b_roll": empty_b_roll_errors,
            "c_roll_in_b_roll": c_roll_in_b_roll_errors,
            "state_over_4s": state_over_4s_errors,
            "slideshow": slideshow_errors,
            "image_rig_motion": image_motion_errors,
            "scene_sync": sync_errors,
        },
        "reason": "OK (all beats complete, <=4s meaningful state, non-empty valid B-roll, synced, rig motion verified)"
        if passed
        else f"Failed {len(all_errors)} beat-table QC rule(s): " + "; ".join(all_errors[:4]),
    }


def _is_non_empty_prop_val(val: Any) -> bool:
    if isinstance(val, list):
        return any(_is_non_empty_prop_val(v) for v in val)
    txt = _norm(val)
    return bool(txt) and txt not in {"-", "—", "none", "tidak ada", "kosong", "n/a", "false"}


def _is_prop_beat(beat: dict[str, Any]) -> bool:
    if beat.get("has_prop") is True:
        return True
    for key in ("prop", "prop_name", "properti"):
        if _is_non_empty_prop_val(beat.get(key)):
            return True
    if "prop_in_hand" in beat and beat.get("prop_in_hand") is not None:
        return True
    if beat.get("has_prop") is False:
        return False
    combined = " ".join(
        str(beat.get(k, "") or "") for k in ("a_roll", "b_roll", "rig_layer_motion")
    )
    return bool(PROP_TEXT_REGEX.search(combined))


def check_presenter_rig(beat_data: dict[str, Any]) -> dict[str, Any]:
    rig_cfg = (
        beat_data.get("presenter_rig")
        if isinstance(beat_data.get("presenter_rig"), dict)
        else {}
    )
    beats = beat_data.get("beat_table") or beat_data.get("beats") or []
    if not isinstance(beats, list):
        beats = []

    rig_mode_errors: list[str] = []
    neck_collar_errors: list[str] = []
    prop_in_hand_errors: list[str] = []

    # 1. rig_mode must be full_body_rig (reject pasted head+neck cutout onto headless outfit)
    top_rig_mode = _norm(rig_cfg.get("rig_mode") or beat_data.get("rig_mode"))
    if top_rig_mode and top_rig_mode != REQUIRED_RIG_MODE:
        rig_mode_errors.append(
            f"episode rig_mode='{top_rig_mode}' rejected (must be '{REQUIRED_RIG_MODE}'; "
            "pasted head-neck cutout onto headless outfit is forbidden)"
        )

    has_outfits_key = "outfits" in rig_cfg or "outfits" in beat_data
    outfits = rig_cfg.get("outfits") if "outfits" in rig_cfg else beat_data.get("outfits")

    checked_outfits = 0
    known_outfit_ids: set[str] = set()

    if has_outfits_key:
        if not isinstance(outfits, list) or len(outfits) == 0:
            neck_collar_errors.append(
                "outfits list is missing or empty (neck_collar_zoom_check must be 'pass' for all outfits)"
            )
        else:
            for i, outfit in enumerate(outfits):
                if not isinstance(outfit, dict):
                    neck_collar_errors.append(
                        f"outfit #{i + 1}: invalid entry (expected object with neck_collar_zoom_check='pass')"
                    )
                    continue
                oid = str(
                    outfit.get("id")
                    or outfit.get("outfit")
                    or outfit.get("era")
                    or f"outfit_{i + 1}"
                ).strip()
                oid_norm = _norm(oid)
                known_outfit_ids.add(oid_norm)
                checked_outfits += 1

                if "rig_mode" in outfit:
                    o_mode = _norm(outfit.get("rig_mode"))
                    if o_mode != REQUIRED_RIG_MODE:
                        rig_mode_errors.append(
                            f"outfit '{oid}': rig_mode='{o_mode}' rejected (must be '{REQUIRED_RIG_MODE}')"
                        )

                zoom_status = _norm(outfit.get("neck_collar_zoom_check"))
                if zoom_status != "pass":
                    neck_collar_errors.append(
                        f"outfit '{oid}': neck_collar_zoom_check='{zoom_status or 'missing'}' (must be 'pass')"
                    )

    # 2. Optional top-level neck_collar_zoom_check (dict per outfit or single status)
    has_top_zoom = (
        "neck_collar_zoom_check" in rig_cfg or "neck_collar_zoom_check" in beat_data
    )
    top_zoom = (
        rig_cfg.get("neck_collar_zoom_check")
        if "neck_collar_zoom_check" in rig_cfg
        else beat_data.get("neck_collar_zoom_check")
    )
    if has_top_zoom:
        if isinstance(top_zoom, dict):
            if len(top_zoom) == 0:
                neck_collar_errors.append(
                    "neck_collar_zoom_check mapping is empty (must be 'pass' for all outfits)"
                )
            else:
                for oid, zval in top_zoom.items():
                    oid_norm = _norm(oid)
                    known_outfit_ids.add(oid_norm)
                    checked_outfits += 1
                    z_norm = _norm(zval)
                    if z_norm != "pass":
                        neck_collar_errors.append(
                            f"outfit '{oid}': neck_collar_zoom_check='{z_norm or 'missing'}' (must be 'pass')"
                        )
        else:
            z_norm = _norm(top_zoom)
            if z_norm != "pass":
                neck_collar_errors.append(
                    f"episode neck_collar_zoom_check='{z_norm or 'missing'}' (must be 'pass' for all outfits)"
                )
            elif checked_outfits == 0:
                checked_outfits = 1

    # 3. Per-beat rig_mode, outfit zoom coverage, and prop_in_hand checks
    checked_prop_beats = 0
    for idx, beat in enumerate(beats):
        if not isinstance(beat, dict):
            continue
        bid = beat.get("beat", idx + 1)

        beat_rig_mode = _norm(beat.get("rig_mode")) if "rig_mode" in beat else top_rig_mode
        if not beat_rig_mode:
            rig_mode_errors.append(
                f"beat {bid}: missing rig_mode (must be '{REQUIRED_RIG_MODE}')"
            )
        elif beat_rig_mode != REQUIRED_RIG_MODE:
            rig_mode_errors.append(
                f"beat {bid}: rig_mode='{beat_rig_mode}' rejected (must be '{REQUIRED_RIG_MODE}'; "
                "head-neck cutout pasted onto headless outfit is forbidden)"
            )

        rig_text = _norm(
            " ".join(str(beat.get(k, "") or "") for k in ("a_roll", "rig_layer_motion"))
        )
        for pat in FORBIDDEN_HEAD_PASTE_PATTERNS:
            if pat in rig_text:
                rig_mode_errors.append(
                    f"beat {bid}: forbidden head-paste rig pattern detected ('{pat}')"
                )
                break

        beat_outfit = str(beat.get("outfit") or beat.get("outfit_id") or "").strip()
        beat_outfit_norm = _norm(beat_outfit)
        if "neck_collar_zoom_check" in beat:
            bz = _norm(beat.get("neck_collar_zoom_check"))
            if bz != "pass":
                neck_collar_errors.append(
                    f"beat {bid}: neck_collar_zoom_check='{bz or 'missing'}' (must be 'pass')"
                )
            else:
                if beat_outfit_norm and beat_outfit_norm not in known_outfit_ids:
                    known_outfit_ids.add(beat_outfit_norm)
                    checked_outfits += 1
                elif not beat_outfit_norm and checked_outfits == 0:
                    checked_outfits += 1
        elif beat_outfit_norm and known_outfit_ids and beat_outfit_norm not in known_outfit_ids:
            neck_collar_errors.append(
                f"beat {bid}: outfit '{beat_outfit}' is missing from neck_collar_zoom_check list"
            )

        if _is_prop_beat(beat):
            checked_prop_beats += 1
            if beat.get("prop_in_hand") is not True:
                prop_in_hand_errors.append(
                    f"beat {bid}: prop beat requires prop_in_hand=true "
                    f"(got {beat.get('prop_in_hand')!r}; prop must land in presenter's hand, not float)"
                )
            if beat.get("prop_sync_trigger") is False:
                prop_in_hand_errors.append(
                    f"beat {bid}: prop_sync_trigger=false (prop must be synced to kata_pemicu)"
                )

    if not beats and not top_rig_mode:
        rig_mode_errors.append(f"missing rig_mode (must be '{REQUIRED_RIG_MODE}')")

    if checked_outfits == 0 and not neck_collar_errors:
        neck_collar_errors.append(
            "missing neck_collar_zoom_check (must be 'pass' for all outfits)"
        )

    all_errors = rig_mode_errors + neck_collar_errors + prop_in_hand_errors
    passed = len(all_errors) == 0
    return {
        "status": "PASS" if passed else "FAIL",
        "rig_mode": top_rig_mode or None,
        "checked_outfits": checked_outfits,
        "checked_prop_beats": checked_prop_beats,
        "errors": {
            "rig_mode": rig_mode_errors,
            "neck_collar_zoom_check": neck_collar_errors,
            "prop_in_hand": prop_in_hand_errors,
        },
        "reason": (
            f"OK (rig_mode='{REQUIRED_RIG_MODE}', {checked_outfits} outfit(s) passed "
            f"neck_collar_zoom_check, {checked_prop_beats} prop beat(s) verified prop_in_hand=true)"
            if passed
            else f"Failed {len(all_errors)} presenter-rig QC rule(s): " + "; ".join(all_errors[:4])
        ),
    }


def check_sources_attribution(sources_list: list[dict[str, Any]]) -> dict[str, Any]:
    if not sources_list:
        return {
            "status": "SKIP",
            "checked_assets": 0,
            "reason": "No sources attribution array provided.",
        }

    errors: list[str] = []
    for idx, item in enumerate(sources_list):
        aid = item.get("id", f"asset_{idx+1}")
        kind = _norm(item.get("jenis") or item.get("kind") or "footage")
        is_gen = bool(item.get("generated")) or _norm(item.get("sumber_status")) == "generated"

        if is_gen:
            if not str(item.get("prompt", "")).strip():
                errors.append(f"{aid}: generated asset missing prompt")
            lbl = str(item.get("label", "")).strip().upper()
            if lbl not in {"IMAGE", "VIDEO"}:
                errors.append(f"{aid}: generated asset must have single label IMAGE or VIDEO")
            continue

        platform = _norm(item.get("platform") or item.get("sumber"))
        if kind in {"sfx", "bgm", "audio"}:
            if platform not in ALLOWED_AUDIO_SOURCES:
                errors.append(f"{aid}: audio source '{platform}' not in allowed audio sources")
            lic = _norm(item.get("license") or item.get("lisensi"))
            if not lic:
                errors.append(f"{aid}: missing audio license")
            if "openverse" in platform:
                if lic != "cc0":
                    errors.append(f"{aid}: Openverse audio for monetization must be CC0 (got '{lic}')")
                for req in ("title", "creator", "license_url", "foreign_landing_url"):
                    if not str(item.get(req, "")).strip():
                        errors.append(f"{aid}: Openverse audio missing required field '{req}'")
        else:
            if platform not in LOCKED_FOOTAGE_SOURCES:
                errors.append(f"{aid}: footage source '{platform}' not in locked footage sources")
            for req in ("link", "lisensi", "author", "uploader", "kontributor_asli", "tanggal_ambil"):
                if not str(item.get(req, "")).strip():
                    errors.append(f"{aid}: real footage missing required attribution field '{req}'")

    passed = len(errors) == 0
    return {
        "status": "PASS" if passed else "FAIL",
        "checked_assets": len(sources_list),
        "errors": errors,
        "reason": "OK (all sources locked & full author/uploader/contributor attribution present)"
        if passed
        else "; ".join(errors[:5]),
    }


def check_presenter_privacy(repo_root: Path, require_private_assets: bool = False) -> dict[str, Any]:
    tracked = run_cmd(["git", "ls-files", "presenter-assets-private"], cwd=repo_root)
    tracked_files = [ln for ln in tracked.stdout.splitlines() if ln.strip()]
    if tracked_files:
        return {
            "status": "FAIL",
            "reason": f"Private Presenter Era assets are tracked in Git: {tracked_files}",
        }

    # Also scan repo for any accidental presenter face zip/png/anchor.json tracked
    tracked_all = run_cmd(["git", "ls-files"], cwd=repo_root).stdout.splitlines()
    leaked = [
        f
        for f in tracked_all
        if "presenter-ekspresi-cutouts" in f.lower()
        or "presenter-assets-private" in f.lower()
        or f.lower().endswith(".zip")
        or Path(f).name.lower() == "anchor.json"
    ]
    if leaked:
        return {
            "status": "FAIL",
            "reason": f"Leaked Presenter Era face assets in Git tracking: {leaked}",
        }

    ign = run_cmd(["git", "check-ignore", "-q", "presenter-assets-private/"], cwd=repo_root)
    if ign.returncode != 0:
        return {
            "status": "FAIL",
            "reason": "presenter-assets-private/ is NOT ignored by .gitignore",
        }

    env_dir = os.environ.get("PRESENTER_ASSETS_PRIVATE_DIR", "").strip()
    private_dir = Path(env_dir) if env_dir else (repo_root / "presenter-assets-private")
    if require_private_assets:
        anchor = private_dir / "anchor.json"
        if not anchor.exists():
            return {
                "status": "BLOCKED",
                "private_assets_path": str(private_dir),
                "reason": f"{anchor} not found locally (private face assets unavailable).",
            }

    return {
        "status": "PASS",
        "private_assets_path": str(private_dir),
        "private_dir_present_locally": private_dir.exists(),
        "reason": "OK (presenter-assets-private/ git-ignored, zero face PNG/ZIP/anchor.json tracked in Git)",
    }


def parse_registry_markdown(registry_path: Path) -> list[dict[str, str]]:
    lines = registry_path.read_text(encoding="utf-8").splitlines()
    table_lines = [ln.strip() for ln in lines if ln.strip().startswith("|")]
    if len(table_lines) < 3:
        return []

    headers = [h.strip().lower() for h in table_lines[0].strip("|").split("|")]
    rows: list[dict[str, str]] = []
    for row_line in table_lines[2:]:
        cells = [c.strip() for c in row_line.strip("|").split("|")]
        if len(cells) != len(headers):
            continue
        if all(set(c) <= {"-", ":", " "} for c in cells):
            continue
        row_dict = dict(zip(headers, cells))
        if all(
            not v or v in {"-", "—"} or v.lower().startswith("(belum ada")
            for v in row_dict.values()
        ):
            continue
        rows.append(row_dict)
    return rows


def check_registry_duplicate(
    registry_path: Path, episode_meta: dict[str, Any]
) -> dict[str, Any]:
    rows = parse_registry_markdown(registry_path)

    compare_keys = [
        ("gaya", ["gaya", "style"]),
        ("topik", ["topik", "topic"]),
        ("hook yang dipakai", ["hook yang dipakai", "hook"]),
        ("urutan shot", ["urutan shot", "shot_order"]),
        ("gerakan kamera", ["gerakan kamera", "camera_sequence"]),
        ("efek visual", ["efek visual", "vfx_sequence"]),
        ("kombinasi transisi", ["kombinasi transisi", "transition_combo"]),
        ("identitas aset footage", ["identitas aset footage", "footage_asset_ids"]),
        ("footage utama", ["footage utama", "main_footage"]),
        ("backsound", ["backsound", "bgm"]),
    ]

    def get_candidate(key_tuple: tuple[str, list[str]]) -> str:
        for alias in key_tuple[1]:
            if alias in episode_meta:
                val = episode_meta[alias]
                if isinstance(val, list):
                    return _norm(" -> ".join(str(x) for x in val))
                return _norm(val)
        return ""

    candidate_signature = {k[0]: get_candidate(k) for k in compare_keys}
    if not any(candidate_signature.values()):
        return {
            "status": "SKIP",
            "existing_rows": len(rows),
            "reason": "No episode metadata provided for duplicate registry comparison.",
        }

    exact_matches = []
    core_combo_matches = []
    core_keys = ["topik", "hook yang dipakai", "footage utama", "backsound"]

    for idx, row in enumerate(rows, start=1):
        row_sig = {k[0]: _norm(row.get(k[0], "")) for k in compare_keys}
        if all(
            candidate_signature[k] == row_sig[k]
            for k in candidate_signature
            if candidate_signature[k]
        ):
            exact_matches.append({"row_number": idx, "row": row})
        elif all(
            candidate_signature[k] and candidate_signature[k] == row_sig[k]
            for k in core_keys
        ):
            core_combo_matches.append({"row_number": idx, "row": row})

    passed = len(exact_matches) == 0 and len(core_combo_matches) == 0
    return {
        "status": "PASS" if passed else "FAIL",
        "existing_rows": len(rows),
        "exact_matches": len(exact_matches),
        "core_combo_matches": len(core_combo_matches),
        "reason": "OK (unique combination in registry)"
        if passed
        else "Duplicate episode combination detected in references/registry-episode.md",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Automated QC checker for presenter-era-history episodes (PASS / FAIL / BLOCKED)."
    )
    parser.add_argument("--video", type=Path, default=None, help="Path to rendered MP4 video")
    parser.add_argument(
        "--subtitles",
        type=Path,
        default=None,
        help="Path to motion-spec.json or subtitle chunks JSON",
    )
    parser.add_argument(
        "--beat-table",
        type=Path,
        default=None,
        help="Path to beat-table JSON containing beats, optional format, and optional sources",
    )
    parser.add_argument(
        "--sources",
        type=Path,
        default=None,
        help="Path to sources attribution JSON list/object",
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=Path("references/registry-episode.md"),
        help="Path to references/registry-episode.md",
    )
    parser.add_argument(
        "--episode-meta",
        type=Path,
        default=None,
        help="Path to JSON file containing episode metadata (or motion-spec.json with episode_meta)",
    )
    parser.add_argument(
        "--check-presenter-privacy",
        action="store_true",
        help="Verify presenter-assets-private/ is git-ignored and zero owner face assets are tracked",
    )
    parser.add_argument(
        "--require-presenter-assets",
        action="store_true",
        help="Return BLOCKED if local presenter-assets-private/anchor.json is missing",
    )
    parser.add_argument(
        "--report-json",
        type=Path,
        default=None,
        help="Optional output path to save full JSON QC report",
    )
    args = parser.parse_args()

    if not args.video and not args.beat_table:
        print("[BLOCKED] Provide at least --video or --beat-table.", file=sys.stderr)
        return 2

    results: dict[str, Any] = {
        "video": str(args.video) if args.video else None,
        "beat_table": str(args.beat_table) if args.beat_table else None,
        "stream": {},
        "checks": {},
    }

    fps = 30.0

    # Video checks (if --video provided)
    if args.video:
        if not args.video.exists():
            results["checks"]["video_file"] = {
                "status": "BLOCKED",
                "reason": f"Video file not found: {args.video}",
            }
        else:
            stream_info = probe_video_stream(args.video)
            results["stream"] = stream_info
            fps = float(stream_info.get("fps") or 30.0)
            results["checks"]["video_proportion"] = check_video_proportion(stream_info)
            results["checks"]["loudness"] = check_loudness(args.video)
            results["checks"]["freeze_frame"] = check_freeze_frames(args.video)

    # Beat table & sources checks
    beat_payload: dict[str, Any] = {}
    if args.beat_table:
        if not args.beat_table.exists():
            results["checks"]["beat_table"] = {
                "status": "BLOCKED",
                "reason": f"Beat table file not found: {args.beat_table}",
            }
        else:
            beat_payload = json.loads(args.beat_table.read_text(encoding="utf-8"))
            if not args.video and isinstance(beat_payload.get("format"), dict):
                fmt = beat_payload["format"]
                fps = float(fmt.get("fps") or 30.0)
                results["stream"] = fmt
                results["checks"]["video_proportion"] = check_video_proportion(fmt)
            results["checks"]["beat_table"] = check_beat_table(beat_payload, fps=fps)
            results["checks"]["presenter_rig"] = check_presenter_rig(beat_payload)

    # Subtitle double-overlap check
    sub_path = args.subtitles or (args.beat_table if args.beat_table and args.beat_table.exists() else None)
    if sub_path and sub_path.exists():
        results["checks"]["double_subtitle"] = check_double_subtitles(sub_path, fps=fps)
    else:
        results["checks"]["double_subtitle"] = {
            "status": "SKIP",
            "reason": "No --subtitles JSON provided.",
        }

    # Sources & attribution check
    sources_list: list[dict[str, Any]] = []
    if args.sources:
        if not args.sources.exists():
            results["checks"]["sources_attribution"] = {
                "status": "BLOCKED",
                "reason": f"Sources file not found: {args.sources}",
            }
        else:
            sraw = json.loads(args.sources.read_text(encoding="utf-8"))
            sources_list = sraw if isinstance(sraw, list) else sraw.get("sources", [])
            results["checks"]["sources_attribution"] = check_sources_attribution(sources_list)
    elif isinstance(beat_payload.get("sources"), list):
        results["checks"]["sources_attribution"] = check_sources_attribution(beat_payload["sources"])

    # Duplicate registry check
    meta_obj: dict[str, Any] = {}
    meta_source = args.episode_meta or args.subtitles or args.beat_table
    if meta_source and meta_source.exists():
        loaded = json.loads(meta_source.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            meta_obj = loaded.get("episode_meta", loaded)

    if args.registry and args.registry.exists():
        results["checks"]["registry_duplicate"] = check_registry_duplicate(args.registry, meta_obj)
    else:
        results["checks"]["registry_duplicate"] = {
            "status": "SKIP",
            "reason": f"Registry file not found at {args.registry}",
        }

    # Presenter rig check fallback when --episode-meta is provided without --beat-table
    if "presenter_rig" not in results["checks"] and any(
        k in meta_obj for k in ("presenter_rig", "rig_mode", "outfits", "neck_collar_zoom_check")
    ):
        results["checks"]["presenter_rig"] = check_presenter_rig(meta_obj)

    # Presenter privacy check
    if args.check_presenter_privacy or args.require_presenter_assets:
        repo_root = Path(__file__).resolve().parent.parent
        results["checks"]["presenter_privacy"] = check_presenter_privacy(
            repo_root, require_private_assets=args.require_presenter_assets
        )

    # Determine overall verdict: FAIL > BLOCKED > PASS
    statuses = [c["status"] for c in results["checks"].values()]
    if "FAIL" in statuses:
        overall = "FAIL"
        exit_code = 1
    elif "BLOCKED" in statuses:
        overall = "BLOCKED"
        exit_code = 2
    else:
        overall = "PASS"
        exit_code = 0
    results["overall"] = overall

    print("=" * 72)
    print("PRESENTER-ERA-HISTORY AUTOMATED QC REPORT")
    print("=" * 72)
    if args.video:
        print(f"Video      : {args.video}")
    if args.beat_table:
        print(f"Beat Table : {args.beat_table}")
    if results["stream"]:
        st = results["stream"]
        print(
            f"Format     : {st.get('width')}x{st.get('height')} @ {st.get('fps')}fps "
            f"(duration: {st.get('duration_sec')}s)"
        )
    print("-" * 72)
    for name, check in results["checks"].items():
        print(f"- {name:<22}: [{check['status']}] {check.get('reason', '')}")
    print("-" * 72)
    print(f"OVERALL VERDICT         : {overall}")
    print("=" * 72)

    if args.report_json:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(json.dumps(results, indent=2), encoding="utf-8")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
