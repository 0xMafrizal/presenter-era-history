# Presenter Era History (`v1.0.0`)

Repo privat mandiri berisi skill lengkap **Presenter Era History** untuk video vertikal `1080x1920`, `30fps` (evolusi sejarah lintas era memakai layer wajah murni pemilik channel), lengkap dengan aturan produksi inti (`A-roll/B-roll/C-roll`, subtitle verbatim tanpa pill, sinkronisasi footage sumber terkunci), `starter-remotion/`, referensi produksi mandiri, dan script QC otomatis. Kompatibel untuk **Claude, ChatGPT, Codex, Muse, dan Antigravity**.

> **Privasi Aset Wajah Pemilik:**
> **Tidak ada file wajah pemilik yang disimpan di repo ini maupun di repo lain.** Repo ini hanya menunjuk path aset privat lokal **`presenter-assets-private/`** (sudah di-ignore di `.gitignore`) atau path eksternal lewat environment variable `PRESENTER_ASSETS_PRIVATE_DIR`. Bila aset wajah privat lokal tidak ditemukan, produksi wajib berhenti sebagai **`BLOCKED`** — dilarang memakai wajah pengganti.

> **Pemisahan Repo:** Gaya ini sebelumnya berada di `faceless-video-clone` dan kini berdiri sendiri sebagai repo privat `presenter-era-history`. Untuk 3 gaya faceless murni (*Object History Comedy*, *Cartoon Head Biography*, *Prop Explainer 2.5D*), gunakan repo terpisah `0xMafrizal/faceless-video-clone`.

---

## Panduan Ringkas Penggunaan

### 1. Install Tools Wajib & Verifikasi
Pastikan seluruh tools wajib di [`TOOLS.md`](TOOLS.md) terpasang:

```bash
git --version
node -v && npm -v
ffmpeg -version
python3 --version
```

Pasang starter Remotion:

```bash
git clone https://github.com/0xMafrizal/presenter-era-history.git
cd presenter-era-history/starter-remotion
npm install
npx remotion --version
```

### 2. Siapkan Path Aset Wajah Privat (Lokal, Di Luar Git)
Buat folder lokal `presenter-assets-private/` di root proyek (atau arahkan `PRESENTER_ASSETS_PRIVATE_DIR` ke folder privat di luar repo):

```text
presenter-assets-private/        # TER-IGNORE di .gitignore — JANGAN PERNAH DI-COMMIT!
├── anchor.json                  # Nama file ekspresi & koordinat neck_pivot_px
└── cutouts/                     # PNG RGBA transparan wajah murni pemilik per ekspresi
    ├── netral.png
    ├── kaget.png
    ├── smirk.png
    └── ...
```

### 3. Pasang Skill di AI yang Dipakai
- **Antigravity / Claude Code / Codex / Muse:** Arahkan folder skill ke root folder `presenter-era-history/` (tempat [`SKILL.md`](SKILL.md) berada).
- **ChatGPT (Custom GPT / Projects):** Unggah `SKILL.md` dan seluruh folder `references/`.
- Pasang API key (bila memakai adapter generate otomatis) lewat environment variable sesuai [`TOOLS.md`](TOOLS.md), **jangan pernah** tulis ke dalam repo.

### 4. Alur Produksi & Gate Wajib
1. **`Gate Pilihan Tema`:** Jika topik belum disebut, AI menampilkan pilihan tema evolusi lintas era dari `references/bank-ide-hook.md` lewat bubble opsi ketuk (1 baris pendek judul + sudut kontras).
2. **`Gate ACC Naskah`:** AI menyusun hook secara internal (12 → 3 → 1) yang melebur di kalimat pertama, lalu menyerahkan naskah final (fun + beat komedi tengah + payoff jawaban hook + punchline penutup) untuk ACC.
3. **`Gate ACC Footage`:** AI menyusun contact sheet per beat beserta cek sinkron subjek/aksi/lokasi/era dan atribusi `SOURCES.md` (`references/footage.md`) untuk ACC sebelum render.
4. **QC Otomatis (`scripts/qc_video.py`):**

```bash
python3 scripts/qc_video.py \
  --video out/episode.mp4 \
  --beat-table path/to/beat-table.json \
  --registry references/registry-episode.md \
  --check-presenter-privacy \
  --require-presenter-assets
```

Verifikasi test suite QC bawaan:

```bash
python3 scripts/test_qc_video.py
```

---

## Struktur Repo

```text
presenter-era-history/
├── SKILL.md                          # Skill mandiri lengkap (Style Lock + seluruh aturan produksi & QC)
├── README.md                         # Panduan setup, privasi aset wajah, & alur kerja
├── TOOLS.md                          # Supporting Skills & Execution Tools
├── CHANGELOG.md                      # Riwayat versi & pemisahan dari faceless-video-clone
├── LICENSE                           # Lisensi MIT
├── .gitignore                        # Mengunci agar presenter-assets-private/, ZIP wajah, & master MP4 tidak ter-commit
├── references/                       # Sumber daya produksi mandiri
│   ├── bank-ide-hook.md              # Bank Ide 72 niche + Bank Hook 6 tipe & 4 pembunuh hook
│   ├── footage.md                    # Sumber footage terkunci & format atribusi SOURCES
│   ├── pelafalan.md                  # Kamus pelafalan & aturan voice per beat
│   ├── registry-episode.md           # Tabel riwayat episode anti-duplikat
│   ├── sumber-audio.md               # Sumber SFX/BGM tetap & aturan lisensi
│   ├── tool-routing.md               # Routing otomatis ekosistem 59 skill video & format log
│   └── transisi.md                   # Kondisi hubungan antar-adegan → jenis transisi
├── starter-remotion/                 # Starter project Remotion 4 + GSAP 3 + primitives 2.5D
├── scripts/                          # Script QC otomatis, test suite QC, & audio master -14 LUFS
└── examples/                         # Contoh naskah & spec gerak pilot (tanpa aset wajah privat)
    ├── README.md
    └── pilot/
        ├── naskah.md
        └── motion-spec.json
```
