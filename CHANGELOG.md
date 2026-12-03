# Changelog

Semua perubahan pada repo mandiri `presenter-era-history` (aturan, Lembar DNA Style Lock, pipeline cutout 2.5D, primitives, dan script QC) dicatat di sini. Perubahan pada Lembar DNA gaya wajib mendapat ACC pemilik.

## [1.0.0] - 2026-12-02

### Added
- **Pemisahan Mandiri dari `faceless-video-clone`:** Memisahkan `Presenter Era History` dari repo `0xMafrizal/faceless-video-clone` (`v1.1.0`) menjadi repo privat mandiri `0xMafrizal/presenter-era-history`.
- **Standalone Root Skill (`SKILL.md`):** Menggabungkan seluruh Lembar DNA `Presenter Era History`, pipeline cutout 2.5D 5 tahap, aturan privasi path aset wajah (`presenter-assets-private/` / `PRESENTER_ASSETS_PRIVATE_DIR`), serta seluruh aturan inti yang dibutuhkan secara mandiri (`Gate Pilihan Tema`, `Gate Tiga Lapis`, `Gate Gerak dan Suara` A-roll/B-roll/C-roll, anti-slideshow, cek sinkron adegan, subtitle verbatim tanpa pill `Montserrat ExtraBold` lowercase, aturan footage 3 jalur & sumber terkunci, `Style Lock`, dan `Gate Produksi`).
- **References Mandiri (`references/`):** Menyertakan `bank-ide-hook.md`, `pelafalan.md`, `sumber-audio.md`, `transisi.md`, `footage.md`, `registry-episode.md`, dan `tool-routing.md` yang telah disesuaikan khusus untuk `presenter-era-history`.
- **Starter Remotion & Primitives (`starter-remotion/`):** Paket Remotion 4 + GSAP 3 dengan `SubtitleEngine.tsx` terkunci pada preset `presenter-era-history` dan demo `SamplePilot.tsx` bebas aset wajah privat.
- **Automated QC & Tests (`scripts/`):** `qc_video.py` (cek proporsi 9:16 30fps, loudness `-15..-13 LUFS` & `TP <= -1.0 dBTP`, freeze frame `<= 0,7s`, double subtitle `<= 2 frame`, beat table & anti-slideshow & valid B-roll & sync & IMAGE rig motion, atribusi `SOURCES`, duplikat registry, serta `--check-presenter-privacy` & `--require-presenter-assets`), `audio_master.py`, dan `test_qc_video.py`.
- **Pilot Example (`examples/pilot/`):** Memindahkan naskah dan `motion-spec.json` pilot (tanpa aset wajah privat; status `WAITING_OWNER_ANCHOR_SHEET`).
