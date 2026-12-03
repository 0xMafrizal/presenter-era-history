# Tool & Skill Routing Pipeline (`references/tool-routing.md`)

Dokumen ini memetakan adaptasi ekosistem **59 skill video** dan alat eksekusi ke dalam pipeline produksi **`presenter-era-history`** agar setiap skill/tool **dipanggil otomatis ketika kondisi pemicunya cocok**, bukan sekadar terpasang tanpa dipakai.

> **Aturan Keras Routing:**
> 1. **`SKILL.md` (`presenter-era-history`) tetap menjadi skill utama.** Skill pendukung pada tabel di bawah tidak pernah menggantikan gaya utama dan tidak boleh melanggar `Style Lock` Presenter Era History.
> 2. **Gate BOS tetap terkunci.** Tidak ada skill eksternal yang boleh melompati `Gate Pilihan Tema`, `Gate ACC Naskah`, `Gate ACC Footage`, `Gate Tiga Lapis`, `Gate Gerak dan Suara`, `Style Lock`, pemeriksaan privasi aset wajah privat (`presenter-assets-private/`), atau `Gate Produksi`.
> 3. **Skill niche bersifat kondisional.** Skill efek/gaya niche **hanya dipakai bila adegan benar-benar membutuhkan efek tersebut** — dilarang dipaksakan masuk ke episode yang tidak membutuhkannya.
> 4. **Wajib tercatat di laporan episode.** Setiap laporan episode **wajib** memuat log skill/tool yang benar-benar dipakai beserta alasan pemicunya (serta fallback yang dipakai bila suatu skill belum terpasang di lingkungan agen).
> 5. **Patuh Aturan Teks Netral & Subtitle Verbatim:** Output teks dari skill mana pun (`captions-overlay`, `remotion-captions`, `seecut`, `hyperframes`, dll.) wajib mengikuti aturan teks repo ini: **warna teks layar hanya hitam-putih netral**, dan **subtitle tanpa stabilo/background pill** (`Montserrat ExtraBold`, huruf kecil semua, tanpa tanda baca, verbatim, outline/shadow tipis).

---

## 1. Tabel Routing Inti Pipeline (Otomatis Sesuai Kondisi Pemicu)

| Tahap Produksi | Kondisi Pemicu | Skill / Tool yang Dipakai | Output yang Diharapkan | Fallback Bila Skill Tidak Tersedia |
|---|---|---|---|---|
| **Riset Referensi & Audit Shot** | Membedah video referensi baru atau mengkalibrasi ritme cut, durasi beat, dan benchmark gaya sebelum pilot. | `rea-video` (opsional `reverse-any-video` saat perlu rekonstruksi frame-by-frame) | Shotlist terukur (durasi cut, ritme kamera, profil audio) sebagai acuan kalibrasi `Style Lock`. | `ffprobe` + ekstraksi contact sheet frame via `ffmpeg` + audit manual terhadap pilot. |
| **Perencanaan Pipeline & Cutting** | Merancang orkestrasi episode end-to-end, memotong klip video asli 1–2 detik dari momen terbaiknya, atau review *pairwise* visual pasca-render. | `video-production` dan `seecut` | Rencana produksi per beat, klip video 1–2 detik tajam bebas dead-air, serta catatan evaluasi *pairwise* antar-versi. | Shotlist manual berbasis `motion-spec.json` + pemotongan presisi `ffmpeg -ss ... -t ...` + evaluasi contact sheet frame. |
| **Pengambilan Footage & B-Roll Utama** | Mengumpulkan aset foto/video bebas lisensi dari daftar sumber terkunci (`references/footage.md`), cutout, dan penyelarasan warna natural tanpa neon. | `media-use` | Aset lokal terverifikasi + catatan sumber & lisensi lengkap (`SOURCES.md`), cutout bersih, dan gradasi warna natural. | Pengambilan langsung dari daftar sumber tetap (`Wikimedia Commons`, `Pexels`, `Pixabay`, `Unsplash`, `Coverr`, `Mixkit`) + `rembg` CLI + `ffmpeg` color normalization. |
| **Gerak Kamera & Doktrin Ritme** | Menyusun gerakan kamera 2.5D/paralaks per beat (`blur-rack`, `push`, `punch-in`, `pov-2.5d`, `micro-shake`, `pan`, `pull`) agar bebas slideshow dan nol freeze frame `> 0,7 detik`. | `motion-doctrine` | Rencana gerak per beat dengan variasi mode kamera non-berulang, tempo hidup, dan zero dead-frame. | `starter-remotion/src/primitives/CameraRig.tsx` (`blur-rack`, `push`, `pull`, `pan`, `punch-in`, `micro-shake`, `pov-2.5d`). |
| **Easing & Velocity Matching Antar-Potongan** | Menyambung gerak masuk/keluar antar-beat supaya kecepatan gerak selaras di titik cut (*cut on motion*) tanpa hentakan kaku. | `cut-the-curve` | Kurva easing GSAP terkalibrasi per transisi sehingga perpindahan shot terasa mulus dan bertenaga. | `starter-remotion/src/primitives/easing.ts` (`gsap.parseEase` dengan kurva `power3.inOut` / `back.out` / `expo.out`) + `reanimate`. |
| **Komposisi Transisi Bebas Artefak** | Memasang transisi antar-adegan (`references/transisi.md`) tanpa *white-flash*, *black-dip*, atau tumpang tindih track ilegal, termasuk *blink/whip* pada montage ganti outfit. | `seam-craft` | Timeline transisi bersih tanpa kedipan kosong, durasi wrapper aman, dan batas adegan rapi. | `starter-remotion/src/primitives/Transitions.tsx` (`whip-pan`, `zoom-blur`, `flash`, `film-burn`) dengan opaque stage guard. |
| **Animasi Presenter & Fisika Properti** | Menghidupkan cutout presenter (`slide-in`, *pose-swap* ekspresi & gestur tangan, montage ganti outfit, properti era melayang mendarat dengan *contact shadow*). | `disney-animation-rule-skill` | Animasi berkarakter dengan antisipasi, bobot, *follow-through*, dan pose tangan/lengan ekspresif di kata pemicu. | Rig berlapis di `CutoutStage.tsx` (`SlideInCutout`, `TwoPartPivotRig`, `PoseSwapCutout`) + kurva GSAP `back.out`/`elastic.out`. |
| **Subtitle Sinkron Voice (Verbatim)** | Membangun subtitle yang mengunci timestamp ucapan per kata/chunk 2–4 kata, tanpa pill/stabilo, `Montserrat ExtraBold` huruf kecil semua, tanpa tanda baca, outline/shadow tipis, hilang 2 frame sebelum cut. | `captions-overlay` atau `remotion-captions` | Lapisan subtitle verbatim sinkron frame di zona aman bawah, nol overlap `> 2 frame`, tanpa kotak pill/stabilo. | `starter-remotion/src/primitives/SubtitleEngine.tsx` + alignment `faster-whisper` / timestamp TTS + audit `scripts/qc_video.py`. |
| **Cutout & Layer Rigging (2.5D)** | Memotong outfit era/torso/lengan/properti menjadi PNG transparan dan mengunci layer wajah murni dari `presenter-assets-private/anchor.json` (tanpa pernah men-generate ulang wajah). | `rembg` + `CutoutStage.tsx` | PNG transparan bersih (`assets/cutouts/*.png`) + konfigurasi rig berpivot yang siap digerakkan Remotion/GSAP. | `rembg` CLI lokal (`rembg i in.png out.png`) + `TwoPartPivotRig` / `PoseSwapCutout`. |
| **Audio Mixing, SFX & Loudness Broadcast** | Memilih/membuat SFX berlisensi yang menempel ke kata pemicu, menggabungkan voiceover pemilik/Muse + 1 BGM berlisensi (`references/sumber-audio.md`) dengan auto-ducking ke standar `-14 LUFS`. | `real-sfx`, `earshot`, Openverse CC0 API + `scripts/audio_master.py` + `AudioLayer.tsx` | Master audio 48 kHz stereo `I=-14 LUFS` (`-15..-13`), `TP <= -1.0 dBTP`, `LRA=7`, plus atribusi lengkap di `SOURCES.md`. | `earshot make` untuk SFX kode CC0 + 2-pass `ffmpeg loudnorm=I=-14:TP=-1.0:LRA=7`. |
| **Render Master Video & Cover** | Merender video final `1080x1920 30fps` (H.264 + AAC-LC) dan cover `1080x1920` bersih tanpa watermark sesuai mesin komposisi episode. | `remotion-render` (mesin Remotion) atau `hyperframes` (mesin HTML/HyperFrames) | Master MP4 siap QC (`1080x1920`, `30fps`) + cover PNG `1080x1920` bersih (`gap >= 52px`, tanpa watermark). | `npx remotion render` + `npx remotion still` di `starter-remotion/` + muxing `ffmpeg`. |
| **QC Otomatis, Privasi Aset, & Perbandingan Frame Pilot** | Memverifikasi seluruh angka terukur, kebersihan Git dari aset wajah privat, dan perbandingan terhadap pilot sebelum review visual pemilik. | `scripts/qc_video.py` + `reanimate` (opsional `seecut` visual watch) | Laporan `PASS`/`FAIL`/`BLOCKED` dengan angka ukur loudness, freeze frame, beat density/B-roll/sync, double subtitle, duplikat registry, dan privasi `presenter-assets-private/`. | Eksekusi langsung `python3 scripts/qc_video.py --video ... --beat-table ... --registry references/registry-episode.md --check-presenter-privacy --require-presenter-assets`. |

---

## 2. Tabel Routing Skill Niche Kondisional (Ekosistem 59 Skill Video)

Skill di bawah **tidak aktif secara default**. Panggil **hanya** bila kondisi pemicu spesifik muncul di satu adegan, dan **wajib tunduk** pada `Style Lock` Presenter Era History serta aturan teks hitam-putih netral:

| Kategori Niche | Kondisi Pemicu Spesifik | Contoh Skill dalam Ekosistem 59 Skill | Output yang Diharapkan | Fallback Bila Skill Tidak Tersedia |
|---|---|---|---|---|
| **Motion Graphics & Data Visualisasi** | Adegan membutuhkan peta rute animasi, grafik/bagan sejarah, atau *kinetic callout* hitam-putih yang tidak tersedia di primitives dasar. | `bang-motion`, `hyperframes-registry` | Komponen peta/chart/callout hitam-putih bersih terintegrasi ke A-roll (bukan warna neon/slop). | SVG/Canvas custom di `starter-remotion/src/primitives/VfxPack.tsx` + GSAP. |
| **Ilustrasi Editorial & Gaya Lukis** | Adegan kilas balik kuno memerlukan satu beat latar ilustrasi bergaya arsip/lukis natural tanpa neon (tetap menjaga layer wajah presenter murni). | `lemo-opuscar`, `style-sampling` | Satu shot latar/ilustrasi bergaya arsip bersih yang menyatu dengan pencahayaan episode. | Foto arsip Public Domain (`Wikimedia Commons`) + kamera `pov-2.5d`. |
| **UI / Cursor / Dokumen Digital** | Adegan era modern menampilkan bukti layar digital (artikel berita, pencarian, saldo/QR) yang butuh sorotan kursor/fokus singkat. | `oversized-cursor`, `changelog-video` | Animasi kursor/sorotan minimalis hitam-putih pada bukti nyata (tanpa antarmuka palsu). | `MagnifyingGlass` di `VfxPack.tsx` + `CameraRig` `punch-in`. |

---

## 3. Format Wajib Log Skill/Tool di Laporan Episode

Setiap laporan episode yang diserahkan ke pemilik **wajib** menyertakan bagian berikut agar tidak ada skill yang hanya terpasang di lingkungan tanpa bukti pemakaian nyata:

```markdown
## Log Skill & Tool yang Dipakai
| Tahap Produksi | Skill / Tool Dipakai | Kondisi Pemicu & Alasan Dipakai | Output / Status |
|---|---|---|---|
| Subtitle sinkron voice | `remotion-captions` (atau `captions-overlay`) | Menyelaraskan chunk verbatim lowercase tanpa pill ke audio voice per beat | PASS (0 overlap) |
| Footage & B-roll | `media-use` | Mengambil foto/video arsip era sumber terkunci + catatan atribusi | ACC + tercatat di `SOURCES.md` |
| Cutout & Rig 2.5D | `rembg`, `CutoutStage.tsx` | Cutout outfit/properti era + kunci layer wajah murni dari `presenter-assets-private/anchor.json` | PASS (0 aset wajah di Git) |
| Gerak / easing / transisi | `motion-doctrine`, `cut-the-curve`, `seam-craft`, `disney-animation-rule-skill` | Menjaga tempo anti-slideshow, velocity match cut, & montage ganti outfit | PASS (max freeze 0,0s) |
| Cutting / pipeline | `seecut`, `video-production` | Memotong klip video asli 1–2 detik dari aksi terbaik & orkestrasi shotlist | PASS |
| Render | `remotion-render` (atau `hyperframes`) | Render master 1080x1920 30fps + cover 1080x1920 bersih | PASS |
| QC Otomatis | `scripts/qc_video.py`, `scripts/audio_master.py` | Validasi -14 LUFS, freeze frame, beat density/B-roll/sync, double subtitle, registry, & privasi aset wajah | PASS |
```

> Bila sebuah skill tidak tersedia di lingkungan AI yang dipakai, catat nama **fallback** yang dijalankan beserta alasannya pada kolom yang sama.
