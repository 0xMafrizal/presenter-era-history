#!/usr/bin/env python3
"""
Verification test suite for Kolom 4 mandatory QC tests:
  Test 1: Slow-camera slideshow (even with pixel motion passing freeze-detect) -> FAIL QC
  Test 2: Meaningful 2.5–4.0s synced beats (with real visual state change on trigger words,
          non-empty attached B-roll, proven IMAGE rig/layer motion, locked SOURCES attribution,
          and -14 LUFS 1080x1920 30fps video) -> PASS QC
  Test 3: Beat table has zero empty B-roll columns (valid table PASS; empty B-roll FAIL;
          B-roll filled with standalone C-roll/overlay FAIL)
  Test 4: Missing local private face assets -> BLOCKED (exit 2)
  Test 5: Presenter full-body rig gate (head-paste rig_mode FAIL; outfit neck_collar_zoom_check != pass FAIL;
          prop beat with prop_in_hand != True FAIL)
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
QC_SCRIPT = REPO_ROOT / "scripts" / "qc_video.py"


def generate_test_video(out_mp4: Path, duration_sec: float = 9.0) -> None:
    """
    Generate a 1080x1920 30fps test MP4 with smooth visual motion (so freezedetect passes)
    and -14 LUFS broadcast audio (so loudness passes) to isolate beat/slideshow QC behavior.
    """
    cmd = [
        "ffmpeg",
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-f",
        "lavfi",
        "-i",
        f"testsrc2=size=1080x1920:rate=30:duration={duration_sec}",
        "-f",
        "lavfi",
        "-i",
        f"sine=frequency=440:sample_rate=48000:duration={duration_sec}",
        "-af",
        "loudnorm=I=-14:TP=-1.0:LRA=7",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        str(out_mp4),
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg test video generation failed:\n{res.stderr}")


def run_qc(video: Path, beat_json: Path, report_json: Path, extra_args: list[str] | None = None) -> tuple[int, dict]:
    cmd = [
        sys.executable,
        str(QC_SCRIPT),
        "--video",
        str(video),
        "--beat-table",
        str(beat_json),
        "--registry",
        str(REPO_ROOT / "references" / "registry-episode.md"),
        "--check-presenter-privacy",
        "--report-json",
        str(report_json),
        *(extra_args or []),
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
    report = json.loads(report_json.read_text(encoding="utf-8"))
    return res.returncode, report


def build_valid_sources() -> list[dict]:
    return [
        {
            "id": "ft_01",
            "jenis": "footage",
            "platform": "Wikimedia Commons",
            "link": "https://commons.wikimedia.org/wiki/File:Roman_denarius_example.jpg",
            "lisensi": "Public Domain (PD-old-100)",
            "author": "Mint of Rome (c. 100 BCE)",
            "uploader": "Wikimedia user: ClassicalNumismatics",
            "kontributor_asli": "British Museum Collection",
            "tanggal_ambil": "2026-12-02",
        },
        {
            "id": "gen_01",
            "jenis": "footage",
            "generated": True,
            "label": "IMAGE",
            "provider": "Google Flash",
            "prompt": "Realistic historical 1890s wooden desk with silver coins and ledger book, natural lighting, no neon",
        },
        {
            "id": "sfx_01",
            "jenis": "sfx",
            "platform": "Openverse CC0",
            "title": "Deep Whoosh #1",
            "creator": "Kinoton",
            "license": "cc0",
            "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "foreign_landing_url": "https://freesound.org/people/Kinoton/sounds/351256",
        },
    ]


def build_valid_beats() -> dict:
    return {
        "format": {"width": 1080, "height": 1920, "fps": 30},
        "presenter_rig": {
            "rig_mode": "full_body_rig",
            "outfits": [
                {"id": "romawi_kuno", "neck_collar_zoom_check": "pass"},
                {"id": "nusantara_klasik", "neck_collar_zoom_check": "pass"},
                {"id": "modern_kafe", "neck_collar_zoom_check": "pass"},
            ],
        },
        "beat_table": [
            {
                "beat": 1,
                "start_frame": 0,
                "end_frame": 90,  # 3.0s (within 2.5-4.0s)
                "outfit": "romawi_kuno",
                "kalimat_naskah": "dulu tentara romawi pernah dibayar pakai jatah garam",
                "kata_pemicu": "garam",
                "a_roll": "Cutout presenter slide-in di pasar Romawi kuno memegang kantong garam",
                "b_roll": "Footage arsip balok garam kasar + properti garam melayang mendarat ke tangan dengan contact shadow",
                "c_roll": "Counter tahun 100 SM hitam-putih",
                "aset": "ft_01",
                "sumber": "Wikimedia Commons",
                "footage_type": "IMAGE",
                "rig_layer_motion": "slide-in torso + pivot bahu-siku + pose tangan memegang kantong garam + pose-swap ekspresi penasaran",
                "has_prop": True,
                "prop": "kantong garam",
                "prop_in_hand": True,
                "motion_source": "rig_and_layer_state_change",
                "meaningful_visual_change": True,
                "b_roll_attached_to_footage": True,
                "status_sinkron": "SYNC",
                "sync_checks": {"subjek": True, "aksi": True, "lokasi": True, "era": True},
            },
            {
                "beat": 2,
                "start_frame": 90,
                "end_frame": 180,  # 3.0s (within 2.5-4.0s)
                "outfit": "nusantara_klasik",
                "kalimat_naskah": "lalu pedagang mulai beralih ke koin perak kerajaan",
                "kata_pemicu": "koin perak",
                "a_roll": "Montage ganti outfit era Nusantara pada posisi presenter sejajar",
                "b_roll": "Klip video asli 2 detik koin perak jatuh di meja kayu yang menyatu dengan bayangan latar",
                "c_roll": "Label era 600 SM hitam-putih",
                "aset": "gen_01",
                "sumber": "generated",
                "footage_type": "IMAGE",
                "rig_layer_motion": "pose-swap outfit full-body + pivot bahu-siku + prop coin mendarat di tangan",
                "has_prop": True,
                "prop": "koin perak",
                "prop_in_hand": True,
                "motion_source": "rig_and_layer_state_change",
                "meaningful_visual_change": True,
                "b_roll_attached_to_footage": True,
                "status_sinkron": "SYNC",
                "sync_checks": {"subjek": True, "aksi": True, "lokasi": True, "era": True},
            },
            {
                "beat": 3,
                "start_frame": 180,
                "end_frame": 270,  # 3.0s (within 2.5-4.0s)
                "outfit": "modern_kafe",
                "kalimat_naskah": "sekarang kita bayar kopi cukup scan kode di layar",
                "kata_pemicu": "scan kode",
                "a_roll": "Presenter era modern melakukan gestur scan HP + ekspresi lega-puas",
                "b_roll": "Footage video asli 1,5 detik tangan memindai kode pembayaran di kafe modern",
                "c_roll": "Label HARI INI hitam-putih",
                "aset": "ft_01",
                "sumber": "Pexels",
                "footage_type": "VIDEO",
                "has_prop": True,
                "prop": "HP layar QR",
                "prop_in_hand": True,
                "motion_source": "video_action_and_rig",
                "meaningful_visual_change": True,
                "b_roll_attached_to_footage": True,
                "status_sinkron": "SYNC",
                "sync_checks": {"subjek": True, "aksi": True, "lokasi": True, "era": True},
            },
        ],
        "subtitles": [
            {"text": "dulu tentara romawi", "startFrame": 0, "endFrame": 42},
            {"text": "dibayar pakai garam", "startFrame": 45, "endFrame": 88},
            {"text": "lalu beralih ke", "startFrame": 90, "endFrame": 132},
            {"text": "koin perak kerajaan", "startFrame": 135, "endFrame": 178},
            {"text": "sekarang bayar kopi", "startFrame": 180, "endFrame": 222},
            {"text": "cukup scan layar", "startFrame": 225, "endFrame": 268},
        ],
        "sources": build_valid_sources(),
    }


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        test_mp4 = tmp_dir / "test_9s_valid_av.mp4"
        generate_test_video(test_mp4, duration_sec=9.0)

        # TEST 1: Slow-camera slideshow (passes freeze-detect, MUST FAIL QC!)
        slideshow_data = build_valid_beats()
        slideshow_data["beat_table"] = [
            {
                **slideshow_data["beat_table"][0],
                "start_frame": 0,
                "end_frame": 165,  # 5.5s slow zoom (> 4.0s!)
                "motion_source": "slow_camera",
                "meaningful_visual_change": False,
                "rig_layer_motion": "",
            },
            {
                **slideshow_data["beat_table"][1],
                "start_frame": 165,
                "end_frame": 270,
                "motion_source": "camera_only",
                "meaningful_visual_change": False,
                "rig_layer_motion": "",
            },
        ]
        f1 = tmp_dir / "test1_slideshow.json"
        r1 = tmp_dir / "report1.json"
        f1.write_text(json.dumps(slideshow_data, indent=2), encoding="utf-8")
        rc1, rep1 = run_qc(test_mp4, f1, r1)
        assert rep1["checks"]["freeze_frame"]["status"] == "PASS", "Test 1 video must pass freeze_frame to prove slideshow fails independently"
        assert rc1 == 1 and rep1["overall"] == "FAIL", f"Test 1 expected FAIL, got {rep1['overall']}"
        assert rep1["checks"]["beat_table"]["errors"]["slideshow"], "Test 1 must flag slideshow error"
        assert rep1["checks"]["beat_table"]["errors"]["state_over_4s"], "Test 1 must flag >4s visual state error"
        assert rep1["checks"]["beat_table"]["errors"]["image_rig_motion"], "Test 1 must flag missing IMAGE rig motion"
        print("[TEST 1 PASS] Slow-camera slideshow caught as FAIL even with freeze_frame=PASS.")

        # TEST 2: Meaningful 2.5-4.0s synced beats -> MUST PASS QC!
        valid_data = build_valid_beats()
        f2 = tmp_dir / "test2_valid_beats.json"
        r2 = tmp_dir / "report2.json"
        f2.write_text(json.dumps(valid_data, indent=2), encoding="utf-8")
        rc2, rep2 = run_qc(test_mp4, f2, r2)
        assert rc2 == 0 and rep2["overall"] == "PASS", f"Test 2 expected PASS, got {rep2}"
        assert rep2["checks"]["beat_table"]["max_visual_state_sec"] <= 4.0
        assert rep2["checks"]["presenter_rig"]["status"] == "PASS"
        assert rep2["checks"]["presenter_privacy"]["status"] == "PASS"
        print(
            f"[TEST 2 PASS] Meaningful 2.5–4.0s synced beats PASSED all QC gates "
            f"(max_state={rep2['checks']['beat_table']['max_visual_state_sec']}s, "
            f"loudness={rep2['checks']['loudness']['integrated_lufs']} LUFS, "
            f"synced_ratio={rep2['checks']['beat_table']['synced_ratio']})."
        )

        # TEST 3A: Empty B-roll column -> MUST FAIL QC!
        empty_broll_data = build_valid_beats()
        empty_broll_data["beat_table"][1]["b_roll"] = ""
        f3a = tmp_dir / "test3a_empty_broll.json"
        r3a = tmp_dir / "report3a.json"
        f3a.write_text(json.dumps(empty_broll_data, indent=2), encoding="utf-8")
        rc3a, rep3a = run_qc(test_mp4, f3a, r3a)
        assert rc3a == 1 and rep3a["overall"] == "FAIL", f"Test 3A expected FAIL, got {rep3a['overall']}"
        assert rep3a["checks"]["beat_table"]["errors"]["empty_b_roll"], "Test 3A must flag empty B-roll"

        # TEST 3B: B-roll filled with standalone C-roll/overlay -> MUST FAIL QC!
        croll_broll_data = build_valid_beats()
        croll_broll_data["beat_table"][1]["b_roll"] = "Counter angka 600 SM dan panah label"
        croll_broll_data["beat_table"][1]["b_roll_attached_to_footage"] = False
        f3b = tmp_dir / "test3b_croll_in_broll.json"
        r3b = tmp_dir / "report3b.json"
        f3b.write_text(json.dumps(croll_broll_data, indent=2), encoding="utf-8")
        rc3b, rep3b = run_qc(test_mp4, f3b, r3b)
        assert rc3b == 1 and rep3b["overall"] == "FAIL", f"Test 3B expected FAIL, got {rep3b['overall']}"
        assert rep3b["checks"]["beat_table"]["errors"]["c_roll_in_b_roll"], "Test 3B must flag C-roll in B-roll"

        print("[TEST 3 PASS] Valid beat table has 0 empty B-roll; empty B-roll & C-roll-in-B-roll both caught as FAIL.")

        # TEST 4: Requiring private face assets when absent locally -> MUST return BLOCKED (exit 2)
        r4 = tmp_dir / "report4.json"
        rc4, rep4 = run_qc(test_mp4, f2, r4, extra_args=["--require-presenter-assets"])
        assert rc4 == 2 and rep4["overall"] == "BLOCKED", f"Test 4 expected BLOCKED (exit 2), got rc={rc4} {rep4}"
        assert rep4["checks"]["presenter_privacy"]["status"] == "BLOCKED"
        print("[TEST 4 PASS] Missing local private face assets caught as BLOCKED (exit 2), zero face assets in repo.")

        # TEST 5A: Head-paste rig_mode (non full_body_rig) -> MUST FAIL QC!
        head_paste_data = build_valid_beats()
        head_paste_data["presenter_rig"]["rig_mode"] = "head_neck_cutout"
        f5a = tmp_dir / "test5a_head_paste.json"
        r5a = tmp_dir / "report5a.json"
        f5a.write_text(json.dumps(head_paste_data, indent=2), encoding="utf-8")
        rc5a, rep5a = run_qc(test_mp4, f5a, r5a)
        assert rc5a == 1 and rep5a["overall"] == "FAIL", f"Test 5A expected FAIL, got {rep5a['overall']}"
        assert rep5a["checks"]["presenter_rig"]["errors"]["rig_mode"], "Test 5A must flag non-full_body_rig mode"

        # TEST 5B: One outfit fails neck_collar_zoom_check -> MUST FAIL QC!
        neck_fail_data = build_valid_beats()
        neck_fail_data["presenter_rig"]["outfits"][1]["neck_collar_zoom_check"] = "fail"
        f5b = tmp_dir / "test5b_neck_zoom_fail.json"
        r5b = tmp_dir / "report5b.json"
        f5b.write_text(json.dumps(neck_fail_data, indent=2), encoding="utf-8")
        rc5b, rep5b = run_qc(test_mp4, f5b, r5b)
        assert rc5b == 1 and rep5b["overall"] == "FAIL", f"Test 5B expected FAIL, got {rep5b['overall']}"
        assert rep5b["checks"]["presenter_rig"]["errors"]["neck_collar_zoom_check"], (
            "Test 5B must flag outfit failing neck_collar_zoom_check"
        )

        # TEST 5C: Prop beat with prop_in_hand=False (floating prop) -> MUST FAIL QC!
        prop_float_data = build_valid_beats()
        prop_float_data["beat_table"][0]["prop_in_hand"] = False
        f5c = tmp_dir / "test5c_prop_floating.json"
        r5c = tmp_dir / "report5c.json"
        f5c.write_text(json.dumps(prop_float_data, indent=2), encoding="utf-8")
        rc5c, rep5c = run_qc(test_mp4, f5c, r5c)
        assert rc5c == 1 and rep5c["overall"] == "FAIL", f"Test 5C expected FAIL, got {rep5c['overall']}"
        assert rep5c["checks"]["presenter_rig"]["errors"]["prop_in_hand"], (
            "Test 5C must flag prop beat where prop_in_hand is not True"
        )

        print(
            "[TEST 5 PASS] Head-paste rig_mode, failed neck_collar_zoom_check, and floating prop "
            "(prop_in_hand=False) all caught as FAIL."
        )

    print("\nALL 5 MANDATORY PRESENTER-ERA-HISTORY QC TESTS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
