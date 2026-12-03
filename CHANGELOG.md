# Changelog

Semua perubahan pada repo mandiri `presenter-era-history` (aturan, Lembar DNA Style Lock, pipeline cutout 2.5D, primitives, dan script QC) dicatat di sini. Perubahan pada Lembar DNA gaya wajib mendapat ACC pemilik.

## [1.0.1] - 2026-12-03

### Changed
- **Larangan Mutlak Rig Kepala-Tempel & Wajib Rig Badan Penuh (`SKILL.md`):** Melarang eksplisit metode kepala+leher cutout ditempel ke outfit tanpa kepala, badan diam tanpa artikulasi, sambungan leher-kerah tidak konek, dan prop melayang. Mewajibkan presenter satu badan penuh per era (`full_body_rig`: torso utuh, lengan pivot bahu-siku, pose tangan memegang prop, wajah anchor konsisten dari aset privat), cek zoom sambungan leher-kerah (`neck_collar_zoom_check: pass`) di semua outfit sebelum render, serta prop mendarat di tangan presenter (`prop_in_hand: true`) dan sinkron kata pemicu.
- **Syarat `Gate ACC Footage` Rig Badan Penuh (`references/footage.md`):** Menambahkan Bagian 5 berisi aturan wajib rig badan penuh per era (`full_body_rig`), cek zoom sambungan leher-kerah per outfit (`neck_collar_zoom_check: pass`), prop di tangan sinkron kata pemicu (`prop_in_hand: true`), dan tabel verifikasi contact sheet `Gate ACC Footage`.

### Added
- **Gate QC Rig Presenter Otomatis (`scripts/qc_video.py`, `scripts/test_qc_video.py`):** Menambahkan pemeriksaan `check_presenter_rig` (`presenter_rig`) yang otomatis menolak (`FAIL`) jika `rig_mode` bukan `full_body_rig` (termasuk pola kepala+leher tempel), jika ada outfit yang `neck_collar_zoom_check` bukan `pass`, atau jika beat prop tidak memiliki `prop_in_hand: true`; dilengkapi cakupan uji baru (Test 5A/5B/5C) pada `scripts/test_qc_video.py`.

## [1.0.0] - 2026-12-02

### Added
- **Pemisahan Mandiri dari `faceless-video-clone`:** Memisahkan `Presenter Era History` dari repo `0xMafrizal/faceless-video-clone` (`v1.1.0`) menjadi repo privat mandiri `0xMafrizal/presenter-era-history`.
- **Standalone Root Skill (`SKILL.md`):** Menggabungkan seluruh Lembar DNA `Presenter Era History`, pipeline cutout 2.5D 5 tahap, aturan privasi path aset wajah (`presenter-assets-private/` / `PRESENTER_ASSETS_PRIVATE_DIR`), serta seluruh aturan inti yang dibutuhkan secara mandiri (`Gate Pilihan Tema`, `Gate Tiga Lapis`, `Gate Gerak dan Suara` A-roll/B-roll/C-roll, anti-slideshow, cek sinkron adegan, subtitle verbatim tanpa pill `Montserrat ExtraBold` lowercase, aturan footage 3 jalur & sumber terkunci, `Style Lock`, dan `Gate Produksi`).
- **References Mandiri (`references/`):** Menyertakan `bank-ide-hook.md`, `pelafalan.md`, `sumber-audio.md`, `transisi.md`, `footage.md`, `registry-episode.md`, dan `tool-routing.md` yang telah disesuaikan khusus untuk `presenter-era-history`.
- **Starter Remotion & Primitives (`starter-remotion/`):** Paket Remotion 4 + GSAP 3 dengan `SubtitleEngine.tsx` terkunci pada preset `presenter-era-history` dan demo `SamplePilot.tsx` bebas aset wajah privat.
- **Automated QC & Tests (`scripts/`):** `qc_video.py` (cek proporsi 9:16 30fps, loudness `-15..-13 LUFS` & `TP <= -1.0 dBTP`, freeze frame `<= 0,7s`, double subtitle `<= 2 frame`, beat table & anti-slideshow & valid B-roll & sync & IMAGE rig motion, atribusi `SOURCES`, duplikat registry, serta `--check-presenter-privacy` & `--require-presenter-assets`), `audio_master.py`, dan `test_qc_video.py`.
- **Pilot Example (`examples/pilot/`):** Memindahkan naskah dan `motion-spec.json` pilot (tanpa aset wajah privat; status `WAITING_OWNER_ANCHOR_SHEET`).
