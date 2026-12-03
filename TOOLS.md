# TOOLS.md — Daftar Tools & Supporting Skills (`presenter-era-history v1.0.0`)

File ini hanya mencantumkan skill pendukung dan alat eksekusi yang lolos **tiga syarat wajib**:
1. Benar-benar dipakai di primitives, pipeline cutout 2.5D, atau gate repo ini.
2. Lisensinya jelas.
3. Bisa berjalan tanpa akun berbayar wajib.

> **Aturan keras:** Semua tools wajib di bawah **harus benar-benar dipakai** dalam produksi (alat yang hanya terinstal tanpa dipakai = **GAGAL QC**). **API key dan aset wajah privat (`presenter-assets-private/`) tidak pernah disimpan di repo**; pasang konfigurasi lewat *environment variable* atau folder lokal ter-ignore di luar pelacakan Git.

---

## Bagian 1 — Supporting Skills & Routing Otomatis (`references/tool-routing.md`)

`SKILL.md` di root repo ini adalah **skill utama** untuk gaya **Presenter Era History**. Skill pendukung di bawah (beserta ekosistem 59 skill video yang terpasang di agen) hanya membantu riset, footage/B-roll, gerak, cutting, subtitle, render, dan cutout — tidak boleh melanggar `Style Lock` Presenter Era History.

> **Tabel routing lengkap:** Lihat [`references/tool-routing.md`](references/tool-routing.md) untuk daftar lengkap kondisi pemicu, output yang diharapkan, fallback bila skill tidak tersedia, aturan skill niche kondisional, dan format wajib log laporan episode.

### Ringkasan Routing Minimum Otomatis
- **Subtitle sinkron voice:** `captions-overlay` atau `remotion-captions` *(output wajib patuh aturan teks netral: tanpa stabilo/background pill, `Montserrat ExtraBold` huruf kecil semua, tanpa tanda baca, verbatim, outline/shadow tipis)*.
- **Footage / B-roll:** `media-use` (sumber terkunci `references/footage.md`).
- **Gerak / easing / transisi:** `motion-doctrine`, `cut-the-curve`, `seam-craft`, `disney-animation-rule-skill`.
- **Cutting / pipeline:** `seecut` dan `video-production`.
- **Cutout & layer rigging 2.5D:** `rembg` + `starter-remotion/src/primitives/CutoutStage.tsx` + `presenter-assets-private/anchor.json`.
- **Render:** `remotion-render` atau `hyperframes` sesuai mesin episode.
- **Skill niche:** Hanya dipakai bila adegan memang membutuhkan efeknya — **jangan dipaksakan** dan dilarang melanggar `Style Lock`.
- **Laporan episode wajib:** Mencatat setiap skill/tool yang benar-benar dipakai beserta alasan pemicunya (atau fallback bila skill tidak tersedia).

### Supporting Skills Dasar yang Teruji di Repo Ini

| Supporting Skill | Fungsi (1 Baris) | Sumber | Lisensi | Dependensi | Adaptasi ke Repo Ini |
|---|---|---|---|---|---|
| **rea-video** | Membedah video referensi per shot (durasi cut, ritme, audio, packaging) untuk menyusun lembar DNA gaya. | `https://github.com/JuneYaooo/rea-video` | MIT | Python 3.10+, `ffmpeg`, `ffprobe` | Dipakai pada mode riset/audit gaya tanpa stem neural berbayar; hasil bedah dipakai untuk mengkalibrasi `Style Lock` dan `references/transisi.md`. |
| **reanimate** | Mengukur timing, easing, dan stagger gerakan serta membandingkan frame episode baru melawan episode pilot. | `https://github.com/reanimate/reanimate` *(atau skrip perbandingan frame/easing setara)* | Public Domain / BSD-3-Clause | `ffmpeg`, Python / Node.js | Diadaptasi sebagai acuan pengukuran kurva easing GSAP di `starter-remotion/src/primitives/` dan perbandingan frame pada pemeriksaan ketiga `Style Lock`. |
| **rembg** | Menghapus latar belakang gambar secara otomatis untuk menghasilkan cutout PNG transparan yang presisi. | `https://github.com/danielgatis/rembg` | MIT | Python 3.10+, `onnxruntime`, `Pillow` | Dipakai pada Tahap 2 pipeline cutout 2.5D untuk memotong outfit/torso/lengan/properti era mengelilingi layer wajah murni dari `presenter-assets-private/`. |

---

## Bagian 2 — Execution Tools

### A. Tools Wajib (Harus Terpasang & Terpakai di Produksi)

| Tool | Fungsi (1 Baris) | Versi Target | Lisensi | Perintah Install | Perintah Verifikasi |
|---|---|---|---|---|---|
| **Node.js & npm** | Menjalankan proyek render Remotion dan mengelola paket JavaScript. | Node.js LTS (`>= 20.x`) & npm (`>= 10.x`) | MIT / Artistic-2.0 | `https://nodejs.org` atau `nvm install --lts` | `node -v && npm -v` |
| **Remotion** | Merender komposisi video vertikal `1080x1920 30fps` langsung dari kode React/TypeScript. | `4.x` (`remotion`, `@remotion/cli`, `@remotion/renderer`) | Remotion License (gratis untuk individu & tim kecil ≤3 orang; lihat lisensi resmi) | `cd starter-remotion && npm install` | `cd starter-remotion && npx remotion --version` |
| **GSAP** | Mengatur kurva *easing*, *stagger*, transisi, dan gerakan cutout 2.5D secara halus dan terukur. | `3.x` (`gsap`) | Standard GSAP License (gratis termasuk komersial standar) | Terpasang otomatis lewat `cd starter-remotion && npm install` | `cd starter-remotion && node -e "console.log(require('gsap/package.json').version)"` |
| **ffmpeg & ffprobe** | Mengolah master audio (`loudnorm -14 LUFS`), compositing contact shadow, serta menjalankan QC otomatis loudness & frame beku. | `>= 6.0` | LGPL / GPL | Ubuntu/Debian: `sudo apt-get install -y ffmpeg` · macOS: `brew install ffmpeg` · Windows: `winget install Gyan.FFmpeg` | `ffmpeg -version && ffprobe -version` |
| **Git** | Mengunduh repo, melacak perubahan versi, dan memverifikasi kebersihan privasi aset wajah (`git ls-files`, `git check-ignore`). | `>= 2.30` | GPL-2.0 | Ubuntu/Debian: `sudo apt-get install -y git` · macOS: `brew install git` · Windows: `winget install Git.Git` | `git --version` |
| **Python 3** | Menjalankan script QC otomatis (`scripts/qc_video.py`), mixer audio (`scripts/audio_master.py`), dan alat cutout `rembg`. | `>= 3.10` | PSF License | Ubuntu/Debian: `sudo apt-get install -y python3 python3-pip` · macOS: `brew install python` | `python3 --version` |

### B. Tools Opsional (Mengikuti Jalur Pilihan Pengguna)

- **Three.js** *(opsional, tidak wajib)* — tidak dipakai secara default karena Presenter Era History berjalan di jalur cutout 2.5D.
- **Provider TTS (Voice):** Pembuatan voice Speechma / ElevenLabs merupakan urusan pemilik dan Muse, bukan tugas agen repo ini.
  - **Speechma** *(jalur hemat clone suara pemilik, `speed 1x`)*
  - **Google AI Studio TTS** *(stock Bahasa Indonesia)* — memakai `GOOGLE_AI_API_KEY`.
  - **Kokoro** *(lokal gratis, Bahasa Inggris, Apache-2.0)*
  - **ElevenLabs** *(hanya dibuka setelah pilot lolos ACC & atas izin eksplisit pemilik per pemakaian)* — memakai `ELEVENLABS_API_KEY`.
- **Adapter Generator Gambar/Video:**
  - Prioritas 1: **Google Flash Adapter** — memakai `GOOGLE_AI_API_KEY` (atau `GEMINI_API_KEY`).
  - Cadangan manual (saat kuota habis): **Google Flow** + upload ke **Google Drive**.
- **Alat Penghapus Background (Cutout):** `rembg` (`pip install "rembg[cli]"`, MIT) — verifikasi: `rembg --version`.
- **Alat Timing Subtitle Per Kata:** `faster-whisper` / `whisper` lokal (MIT) atau timestamp bawaan provider TTS — menghasilkan JSON timestamp per kata untuk `SubtitleEngine.tsx` & pemeriksaan `qc_video.py`.

---

## Cara Memasang Path Aset Privat & API Key di Luar Repo

Jangan pernah menuliskan API key atau meng-commit aset wajah ke repo ini. Pasang di terminal atau file `.env` lokal Anda (yang sudah masuk `.gitignore`):

```bash
# Opsional: arahkan ke folder privat aset wajah di luar repo (default: ./presenter-assets-private)
export PRESENTER_ASSETS_PRIVATE_DIR="/path/lokal/privat/presenter-assets-private"

# API key generator (jika memakai adapter otomatis)
export GOOGLE_AI_API_KEY="isi-kunci-anda-sendiri"
# Opsional, hanya bila pemilik mengizinkan pemakaian ElevenLabs setelah pilot ACC:
export ELEVENLABS_API_KEY="isi-kunci-anda-sendiri"
```
