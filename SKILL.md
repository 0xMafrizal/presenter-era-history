---
name: presenter-era-history
description: >-
  Skill mandiri Presenter Era History untuk video vertikal 9:16 evolusi sejarah
  lintas era memakai rig badan penuh per era dengan wajah anchor konsisten pemilik
  channel dari path aset privat lokal (tanpa menyimpan aset wajah di repo).
  Mencakup Lembar DNA Style Lock, pipeline rig badan penuh 2.5D, aturan
  A-roll/B-roll/C-roll, subtitle verbatim tanpa pill,
  sinkronisasi footage sumber terkunci, routing skill otomatis, dan gate QC
  otomatis.
version: 1.0.0
license: MIT
compatibility: Claude, ChatGPT, Codex, Muse, Antigravity
---

# Presenter Era History — Standalone Production Skill (`v1.0.0`)

Skill ini adalah paket produksi mandiri untuk memproduksi video vertikal `1080x1920`, `30fps` bergaya **Presenter Era History** untuk channel **Geronimologi** — menelusuri evolusi satu topik melintasi berbagai era sejarah hingga masa kini, dengan **presenter satu badan penuh per era memakai wajah anchor konsisten pemilik channel sendiri** (dari path aset privat) yang berganti kostum mengikuti setiap era.

> **STATUS ASET WAJAH ANCHOR PEMILIK (PATH ASET PRIVAT — TIDAK PERNAH MASUK REPO):**
> - Aset wajah anchor privat pemilik (foto/referensi ekspresi, ZIP arsip wajah, dan `anchor.json`) **TIDAK PERNAH** disimpan atau di-commit ke repo `presenter-era-history` maupun repo Git lainnya.
> - Repo ini **hanya menunjuk path aset privat lokal** (di luar pelacakan Git, sudah masuk `.gitignore`):
>   - Path default lokal: **`presenter-assets-private/`** (berisi referensi wajah anchor pemilik + `presenter-assets-private/anchor.json` sebagai acuan identitas wajah konsisten per ekspresi), atau path eksternal privat yang dikonfigurasi melalui environment variable `PRESENTER_ASSETS_PRIVATE_DIR`.
> - Identitas **wajah anchor pemilik wajib konsisten 100%** di setiap era dan tidak boleh melenceng atau diganti orang lain; setiap era dibangun sebagai **rig badan penuh per era** (satu badan penuh utuh: torso, lengan pivot bahu-siku, dan pose tangan memegang prop) — **dilarang keras** metode kepala+leher ditempel ke outfit tanpa kepala.
> - **Bila folder/ZIP aset wajah privat tidak dapat diakses, produksi berhenti dan dilaporkan sebagai `BLOCKED`; dilarang keras memakai wajah pengganti.**

> **Catatan isolasi visual:** Aturan visual dari repo kinetic (kertas, stabilo, kata raksasa) dan gaya faceless lain (`Object History Comedy`, `Cartoon Head Biography`, `Prop Explainer 2.5D` di repo terpisah `faceless-video-clone`) **tidak boleh ikut campur** ke repo ini.

---

## 1. Lembar DNA Terkunci (Style Lock)

### Jurus Wajib (Seluruhnya Harus Hadir dalam Episode)
1. **Background Kosong → Presenter Badan Penuh Meluncur Masuk (`CutoutStage` — `slide-in`):** Lokasi era sejarah tampil utuh sejenak sebagai *establishing shot* kosong, lalu presenter satu badan penuh per era (wajah anchor konsisten + kostum era utuh) meluncur masuk dengan mulus.
2. **Blur-Rack dengan Properti Mendarat di Tangan (`CameraRig` — `blur-rack` + `CutoutStage`):** Latar/depan bergeser fokus (*blur-rack*) sambil properti kunci melayang masuk, mengecil sesuai perspektif, dan mendarat pas di tangan presenter (dengan pose tangan memegang prop dan *contact shadow*) tepat pada kata pemicu.
3. **Counter Tahun Besar (`VfxPack` — `counter angka besar`):** Angka tahun/era bergulir tegas dengan font **Bebas Neue** warna **hitam-putih netral** saat berpindah lintas zaman.
4. **Montage Ganti Outfit Cepat di Komposisi Sama:** Rangkaian 3–4 cut cepat berturut-turut di posisi kamera simetris yang identik sementara kostum presenter dan latar era berganti cepat (misalnya rangkaian era Nusantara/kerajaan atau dekade modern).

### Jurus Terlarang (Dilarang Muncul)
- Wajah pengganti/wajah orang lain selain wajah anchor konsisten pemilik dari path aset privat (`presenter-assets-private/`), atau identitas wajah yang melenceng dari anchor pemilik.
- Mata googly tempel & VHS rewind (*Object History Comedy*).
- Kepala kartun 2D & nomor bab kiri atas 1–5 (*Cartoon Head Biography*).
- Rig timbangan dua pan & alpha-mask sapuan kuas (*Prop Explainer 2.5D*).
- Aturan visual kertas/stabilo/kata raksasa dari repo kinetic, warna teks kuning/biru/neon slop, dan subtitle ber-stabilo/background pill.
- Zoom/swipe polos berulang tanpa kata pemicu.
- Kepala+leher ditempel ke outfit tanpa kepala. Metode ini dilarang: kepala terlihat melayang dan tidak konek ke baju.

### Rig Badan Penuh (Wajib)
- Presenter wajib tampil sebagai **satu badan penuh per era (`rig_mode: "full_body_rig"`)**: **torso utuh** sesuai era, **lengan pivot bahu-siku**, dan **pose tangan memegang prop** (serta pose tangan terpisah untuk gerakan besar seperti menunjuk atau menghitung).
- **Wajah anchor konsisten** dari path aset privat (`presenter-assets-private/` atau `PRESENTER_ASSETS_PRIVATE_DIR`); wajah, leher, kerah, torso, lengan, dan tangan menyatu sebagai satu tubuh utuh per era — bukan kepala+leher ditempel ke outfit tanpa kepala.
- **Sambungan leher-kerah wajib lolos cek zoom (`neck_collar_zoom_check: "pass"`)** di semua outfit sebelum render: leher masuk ke kerah secara alami, ada bayangan kontak, bebas celah transparan, seam/halo, misalignment leher-bahu, maupun lompatan warna/pencahayaan ekstrem.
- **Prop wajib mendarat dan dipegang di tangan presenter (`prop_in_hand: true`)** dengan pose tangan memegang prop, grip terlihat, dan *contact shadow* yang wajar (bukan melayang lepas di udara), serta **sinkron tepat pada kata pemicu** ucapannya.

### Turunan Khas Gaya — A-Roll, B-Roll, C-Roll/Overlay & Pemecahan Shot Panjang
- **Contoh A-roll yang sah:** Presenter rig badan penuh per era (satu badan penuh: torso + lengan pivot bahu-siku + pose tangan memegang prop + wajah anchor konsisten) yang meluncur masuk, melakukan *pose-swap* ekspresi/gestur lengan di kata pemicu, atau montage ganti outfit era pada komposisi sejajar.
- **Contoh B-roll yang sah:** Footage arsip/video berlisensi lokasi & era terkait (atau properti era yang mendarat ke tangan presenter dengan pose memegang prop, paralaks 2.5D, & *contact shadow* yang melekat tepat pada kata pemicu).
- **Contoh C-roll/overlay yang sah:** Counter tahun `Bebas Neue` hitam-putih, label era 1–2 kata, dan penanda panah/diagram ringkas — **tidak boleh** dimasukkan ke kolom B-roll pada beat table.
- **Cara memecah shot panjang menjadi beat (`<= 3–4 detik`):** Setiap segmen kronologi `> 4 detik` wajib dipecah ke pergantian state visual nyata di kata pemicu — misalnya: (1) *establishing* lokasi era + `slide-in` presenter → (2) *pose-swap* ekspresi + properti era mendarat (`blur-rack`) → (3) klip B-roll era/tokoh bernama yang sinkron → (4) montage ganti outfit ke era berikutnya.

### Preset Subtitle & Tipografi
- **Subtitle:** **Tanpa stabilo/background pill**; font **Montserrat ExtraBold**, warna putih `#FFFFFF`, **huruf kecil semua (*lowercase*)**, **tanpa tanda baca**, **verbatim** mengikuti ucapan persis pada timestamp-nya, dengan **outline/shadow tipis saja**, maksimal 2 baris di zona aman bawah, chunk 2–4 kata hilang 2 frame sebelum cut (sinkronisasi via `captions-overlay` / `remotion-captions` sesuai `references/tool-routing.md`).
- **Counter Tahun & Label Era:** Font **Bebas Neue** / **Montserrat**, **hanya warna netral hitam-putih** (`#FFFFFF` / `#000000` dengan outline/shadow tipis untuk keterbacaan) — dilarang variasi warna kuning, biru, oranye, atau warna neon.

### Set Kamera & Transisi
- **Kamera:** `blur-rack`, `push`, `punch-in`, `pov-2.5d`, `micro-shake`, `pan`, `pull` (mode kamera yang sama dilarang di 2 beat berturut-turut; dikalibrasi dengan `motion-doctrine` & `cut-the-curve`).
- **Transisi:** Mengikuti `references/transisi.md` dan `seam-craft` — terutama lompat waktu (`counter tahun`), pindah tempat (`travel`), *blink/whip transition* dan flash cepat pada montage ganti outfit, serta `zoom-blur`.

### Jurus Komedi & Punchline
- **Beat komedi tengah:** Anakronisme komedi di tengah era sejarah (ekspresi modern di situasi kuno, atau kerepotan praktis teknologi zaman dulu) dengan timing SFX tepat.
- **Payoff + Punchline penutup wajib:** Pertanyaan pada hook **wajib dijawab tuntas secara eksplisit (Payoff Jawaban)** sebelum masuk ke punchline komedi era modern di penutup.

---

## 2. Pipeline Rig Badan Penuh 2.5D & Dependensi Tool per Tahap

> **Implementasi default:** Memakai fondasi repo ini (`starter-remotion/` Remotion + GSAP, `rembg`, `ffmpeg`/`ffprobe`, `scripts/audio_master.py`, `scripts/qc_video.py`); `HyperFrames` bersifat opsi alternatif bila proyek episode memang memakainya. Jangan mengklaim tahap otomatis berjalan jika integrasinya belum tersedia atau belum diuji.

| Tahap | Tool Pasangan | Input (Dependensi) | Proses & Aturan Gerak | Output (Masuk ke Tahap Berikutnya) |
|---|---|---|---|---|
| **1. Pengadaan Aset Era & Pose** | Sumber footage terkunci (`references/footage.md`) → Adapter image generation (hanya jika aset asli sinkron tidak ada) | Beat table + referensi wajah anchor di `presenter-assets-private/` (`anchor.json`) | Ambil latar/footage/properti era sinkron subjek-aksi-lokasi-era terlebih dulu; siapkan aset presenter **satu badan penuh per era** (torso, lengan, pose tangan memegang prop) dengan wajah anchor konsisten dari path aset privat (dilarang membuat outfit tanpa kepala untuk ditempeli kepala+leher). | `assets/raw/*.{png,jpg,mp4}` + catatan sumber/lisensi/prompt di `SOURCES.md` |
| **2. Cutout Transparan** | `rembg` (CLI / Python) | `assets/raw/*.{png,jpg}` (presenter badan penuh per era, lengan/pose tangan memegang prop, properti) | Pisahkan presenter badan penuh per era, lengan/pose tangan, dan properti menjadi PNG alpha transparan presisi tanpa halo/seam (wajah anchor di `presenter-assets-private/` dipakai sebagai acuan identitas konsisten, bukan cutout kepala tempelan). | `assets/cutouts/*.png` (PNG RGBA bersih) |
| **3. Penyusunan Rig Badan Penuh & Cek Zoom** | `starter-remotion/src/primitives/CutoutStage.tsx` + `presenter-assets-private/anchor.json` | `assets/cutouts/*.png` (badan penuh per era, lengan, pose tangan prop, properti) | Susun **rig badan penuh per era (`rig_mode: "full_body_rig"`)**: torso utuh menyatu alami dengan wajah anchor, lengan berpivot **bahu-siku**, dan **pose tangan memegang prop**; wajib lolos **cek zoom sambungan leher-kerah (`neck_collar_zoom_check: "pass"`)** di semua outfit sebelum animasi/render. | Konfigurasi rig episode (`rig-config.json` / komponen TSX) + bukti cek zoom leher-kerah |
| **4. Animasi Gerak, Kamera & Transisi** | `starter-remotion/` (**Remotion + GSAP**; opsi **HyperFrames + GSAP** bila sesuai proyek) | Rig episode + `motion-spec.json` + timestamp voice + beat table | Jalankan gerak berbasis kata pemicu: `pose-swap`, `slide`, `pop-in`, `scale`, `rotate kecil`, animasi **pivot bahu-siku**, prop mendarat ke tangan presenter (**`prop_in_hand: true`**) tepat pada kata pemicu, kamera `push`/`pan`/`pull`, `morph`, `overlay`, `hold` sampai punchline; eksplorasi lanjut: `parallax`, *build-on stagger*, *mask reveal*, *blink/whip transition*, dan *punch-in* situasional (zoom/swipe berulang dilarang). | Video hasil render mentah `out/raw.mp4` (`1080x1920`, `30fps`) |
| **5. Contact Shadow, Audio Master & QC Teknis** | `ffmpeg` / `ffprobe` + `scripts/audio_master.py` + `scripts/qc_video.py` (+ `real-sfx` / `earshot` / Openverse CC0 di `references/sumber-audio.md`) | `out/raw.mp4` + voice + BGM + SFX + beat table JSON + `SOURCES.md` + `references/registry-episode.md` | Terapkan *contact shadow* / compositing akhir bila perlu, master audio `-14 LUFS` (`TP <= -1.0 dBTP`), lalu jalankan QC otomatis lengkap (`PASS` / `FAIL` / `BLOCKED`). | `out/master.mp4` + laporan QC terukur + log pemakaian skill/tool |

---

## 3. Rantai Produksi Bank Ide → Bank Hook → Naskah → Visual → Registry

Seluruh referensi produksi mandiri tersedia di `references/`:
- `references/bank-ide-hook.md` (Bank Ide 72 niche + Checklist 6 pertanyaan + Bank Hook 6 tipe & 4 pembunuh hook)
- `references/pelafalan.md` (Kamus pelafalan + routing TTS & aturan voice per beat)
- `references/sumber-audio.md` (Sumber SFX & backsound tetap + aturan lisensi)
- `references/footage.md` (Sumber footage terkunci, format `SOURCES`, & kewajiban atribusi author/uploader/kontributor asli)
- `references/transisi.md` (Kondisi hubungan antar-adegan → jenis transisi + larangan)
- `references/registry-episode.md` (Catatan riwayat episode untuk mencegah pengulangan template)
- `references/tool-routing.md` (Tabel routing otomatis ekosistem 59 skill video, fallback, & format log laporan episode)

**Rantai produksi wajib (satu mata rantai putus → episode berhenti di mata rantai itu):**
1. **Niche & Topik lewat `Gate Pilihan Tema` (`references/bank-ide-hook.md`):** Bila pengguna belum menyebut topik, AI **wajib berhenti dulu di `Gate Pilihan Tema`** sebelum menyusun naskah — menampilkan pilihan tema evolusi sejarah lintas era dari Bank Ide memakai **UI pertanyaan interaktif bawaan platform (bubble opsi yang bisa diketuk, bukan daftar teks biasa)**, dengan **judul tema dan sudut kontrasnya dalam satu baris pendek** per opsi. Setelah pengguna memilih satu tema, barulah naskah disusun. Bila pengguna sudah menyebut topik sejak awal, `Gate Pilihan Tema` dilewati. Topik terpilih wajib punya sudut kontras *"yang orang kira melawan kenyataannya"* dan lulus checklist 6 pertanyaan.
2. **Pemilihan Hook Internal (`references/bank-ide-hook.md`):** Pemilihan hook **tetap merupakan proses internal AI dan tidak ditampilkan sebagai pilihan kepada pengguna**. AI secara internal menulis **12 hook** (2 dari tiap 6 tipe), menilai 1–5 pada empat kriteria (*spesifik, jelas untuk siapa, dibayar konten, pendek*; maks 20), membuang semua hook `< 16/20`, mengaudit 4 pembunuh hook (`DELAY`, `CONFUSION`, `IRRELEVANCE`, `DISINTEREST`), lalu mengambil 3 teratas untuk memilih 1 hook terbaik. Pengguna **hanya menerima naskah final untuk ACC**, bukan 12 draf hook.
   - Pola hook boleh bercabang dan diturunkan menjadi varian baru, tetapi redaksi tidak boleh copy-paste persis antar-episode.
   - Hook terpilih **melebur menjadi kalimat narasi pertama** (bukan blok tempelan terpisah) dan janjinya wajib dibuktikan naskah.
3. **Naskah & Komedi:** Pembawaan wajib **fun dan tidak kaku**, wajib memuat **beat komedi di bagian tengah** dan **payoff jawaban + punchline di penutup**. Episode yang hanya berisi fakta datar tanpa komedi & punchline otomatis **GAGAL QC**.
4. **Visual Beat:** Setiap kalimat bukti menentukan visual beat dan animasi rig badan penuhnya (hidup dan bergerak, bukan slide gambar diam).
5. **Pencatatan Registry (`references/registry-episode.md`):** Sebelum render, cek episode baru terhadap `references/registry-episode.md`. Kombinasi topik, hook, urutan shot, kamera, efek, transisi, footage, dan backsound yang sama persis dengan baris yang sudah ada **otomatis ditolak**. Setelah episode selesai, catat sebagai 1 baris baru di `references/registry-episode.md`.

---

## 4. Gate Produksi & Aturan Inti (Mandiri di Repo Ini)

### 0. Gate Pilihan Tema (Wajib Sebelum Naskah Disusun)
- **Kapan aktif:** Saat pengguna memanggil skill ini dan **belum menyebut topik**.
- **Cara tampil:** Wajib menampilkan kandidat tema dari `references/bank-ide-hook.md` memakai **UI pertanyaan interaktif bawaan platform** (bubble opsi yang bisa diketuk — bukan daftar teks biasa), masing-masing 1 baris pendek berisi judul tema + sudut kontras (`Judul Tema — orang kira X, nyatanya Y`).
- **Syarat lanjut:** AI **dilarang memilih tema sepihak dan dilarang langsung menyusun naskah** sebelum pengguna mengetuk satu tema. Jika topik sudah disebut sejak awal, gate ini dilewati.
- **Batas ruang lingkup:** Pemilihan hook tetap proses internal AI; pemilihan footage, backsound, dan SFX tetap situasional oleh AI (tunduk pada `Gate ACC Naskah` dan `Gate ACC Footage`).

### A. Gate Tiga Lapis (Berurutan, Tidak Boleh Dilompati)
1. **Lapis 1 — Hook:** Wajib membuat penonton bertahan di **2 detik pertama** dan janjinya wajib dibuktikan naskah.
2. **Lapis 2 — Ide:** Wajib punya **payoff jawaban yang jelas**, bukan fakta lepas tanpa jawaban.
3. **Lapis 3 — Visual:** Wajib **hidup mengikuti narasi**, bukan slide gambar diam dengan subtitle.

> Bila satu lapis saja gagal, episode gugur sebelum render dan kembali diperbaiki di lapis itu.

### B. Gate Gerak dan Suara (A-Roll / B-Roll / C-Roll & Sinkronisasi Adegan)
- **Definisi lapisan visual:**
  - **A-roll:** aksi visual utama yang membawa bukti atau aksi kalimat.
  - **B-roll:** footage pendukung yang bergerak, atau motion graphics yang benar-benar melekat pada footage dan memperkaya/menggerakkan adegan. Overlay informasi yang berdiri sendiri tetap **C-roll** dan **tidak memenuhi kewajiban B-roll**.
  - **C-roll/overlay:** label, counter, panah, diagram, badge, dan penanda informasi. **C-roll/overlay bukan B-roll dan bukan pengganti subtitle.**
- **Beat table wajib per beat:** Setiap beat wajib memiliki baris beat table lengkap berisi: `frame mulai/akhir`, `kalimat naskah`, `kata pemicu`, `A-roll`, `B-roll`, `C-roll/overlay`, `aset`, `sumber`, dan `status sinkron`.
- **Batas state visual bermakna:** Maksimal **3–4 detik** per state visual bermakna. Gerak kamera pelan dan pergantian subtitle **tidak dihitung** sebagai beat baru.
- **Anti-slideshow:** Hasil yang terasa slideshow otomatis **GAGAL QC** walaupun `freeze-detect` lolos. QC otomatis **GAGAL** bila gerak hanya berasal dari kamera/subtitle, atau bila kolom B-roll kosong / diisi `C-roll/overlay`.
- **Cek sinkron adegan wajib per beat:** Visual wajib menunjukkan **subjek, aksi, lokasi, dan era** yang disebut kalimat naskah tepat pada kata pemicunya. Footage yang hanya mirip suasana tetapi subjeknya tidak tampil dianggap **tidak sinkron**.
- **Tokoh atau pihak bernama:** Tokoh/pihak yang disebut namanya wajib tampil nyata tepat saat namanya disebut (potret, foto, atau footage asli pihak tersebut dari sumber berlisensi bebas). Bila tidak ada aset asli yang sinkron, generate mengikuti ciri tokoh dan eranya; **dilarang mengganti subjek bernama dengan latar generik**.
- **Lokasi & era adegan:** Lokasi harus terbaca sebagai lokasi naskah dan era harus cocok dengan adegan. Crop, ganti, atau generate ulang aset bila penanda lokasi atau benda dari era lain mengubah bacaan adegan.
- **SFX & BGM:** SFX wajib menandai gerakan dan kata pemicu pada frame yang tepat; backsound berada di bawah voice dengan auto-ducking. Frame diam total `> 0,7 detik` dilarang dan hening tanpa gerakan serta konteks dilarang.
- **Validasi rasio aset:** **Aset yang gagal sinkron tidak boleh dihitung sebagai aset asli yang memenuhi target**; laporkan rasio aktual setelah validasi sinkronisasi.

### C. Gate Audit Naskah (Sebelum Generate Voice → `Gate ACC Naskah`)
- Bahasa Indonesia santai sehari-hari seperti ngobrol dengan teman; pakai kata **"kamu"**, **tidak pernah "kau"**.
- Angka panjang wajib **dieja** dalam naskah voice.
- Kata eksplisit gore dan kekerasan wajib disapu dari naskah dan teks layar, diganti padanan yang lebih aman.
- Hitung jumlah kata dari teks final; **satu kalimat satu ide dan satu napas**; peristiwa berbeda tidak boleh dipadatkan dalam satu kalimat; urutan waktu fakta tidak boleh dicampur.
- Nama asing wajib punya entri di `references/pelafalan.md` sebelum generate voice (jangan biarkan TTS menebak).
- Klaim kunci wajib bersumber atau ditandai `butuh sumber`.
- **Durasi mengikuti naskah utuh:** tidak ada target detik paksa; kalimat dilarang dipotong demi mengejar durasi.
- Berhenti di **`Gate ACC Naskah`** sebelum masuk ke voice dan footage.

### D. Aturan Footage 3 Jalur & `Gate ACC Footage`
Setiap aset yang digenerate wajib diputuskan labelnya secara otomatis sebelum prompt dibuat: **satu keputusan final `IMAGE` atau `VIDEO`** per aset (tanpa memberi opsi pilihan ke pemilik).
- Label **`IMAGE`**: untuk pose/diam yang digerakkan rig atau kamera 2.5D. **Aset `IMAGE` wajib terbukti punya gerakan visual melalui rig/layer, bukan hanya zoom kamera.**
- Label **`VIDEO`** (jalur pengecualian): hanya untuk gerakan kontinu atau aksi fisik yang tidak efektif dicapai rig badan penuh; wajib lolos QC identitas terhadap wajah anchor di `presenter-assets-private/`.

**Urutan footage wajib (rujuk detail sumber & format atribusi di `references/footage.md`):**
1. **Urutan 1 — Footage Asli Berlisensi dari Daftar Sumber Terkunci (Cari Sinkron Dulu):**
   - Foto: **Wikimedia Commons**, **Pexels**, **Pixabay**, **Unsplash**.
   - Video: **Coverr**, **Mixkit**.
   - Di luar daftar ini **tidak dipakai**. Aset tanpa lisensi jelas atau yang sudah dipakai video lain **wajib ditolak**.
2. **Urutan 2 — Generate Otomatis via Adapter Provider (Hanya Bila Footage Asli Sinkron Tidak Ditemukan):**
   - Generate image/video yang persis mengikuti subjek, aksi, lokasi, dan era naskah (untuk presenter, wajib berupa **satu badan penuh per era** — torso, lengan pivot bahu-siku, pose tangan memegang prop — dengan **wajah anchor konsisten** dari path aset privat `presenter-assets-private/` atau `PRESENTER_ASSETS_PRIVATE_DIR`; dilarang membuat outfit tanpa kepala untuk ditempeli kepala+leher), lalu catat prompt-nya di `SOURCES.md`.
   - Prioritas adapter default: **Adapter `Google Flash`** dengan kontrak input `{ prompt, media_type: "IMAGE" | "VIDEO", size }` dan output `{ file_path, provider, model }`.
3. **Urutan 3 — Cadangan Manual (Hanya Saat Kuota Generate Habis):**
   - Bila kuota generate otomatis habis, AI **wajib berhenti**, melaporkan kuota habis dan waktu cooldown, lalu menawarkan jalur cepat manual: pemilik generate sendiri dari **Google Flow** sesuai label `IMAGE`/`VIDEO` lalu upload ke **Google Drive** untuk diambil AI.
   - Jika pemilik tidak memilih jalur manual, produksi **menunggu cooldown selesai** — **DILARANG** render memakai footage asal.

**QC & Persetujuan Footage (berlaku untuk ketiga jalur):**
- Tidak boleh dipakai mentah; setiap footage wajib masuk **contact sheet per beat dengan 1 hero utama** dan diajukan ke **`Gate ACC Footage`** sebelum render.
- **Kolom wajib contact sheet `Gate ACC Footage` (cek sinkron per beat & verifikasi rig):** `kalimat naskah`, `kata pemicu`, `subjek visual yang tampil`, `sumber aset (asli atau generated)`, `status sinkron`, serta tabel verifikasi rig per outfit (`rig_mode: "full_body_rig"`, komponen torso/pivot bahu-siku/pose tangan memegang prop/wajah anchor, bukti **cek zoom sambungan leher-kerah** `neck_collar_zoom_check: "pass"` untuk semua outfit sebelum render, dan `prop_in_hand: true` sinkron kata pemicu — detail format di `references/footage.md`). **Beat yang tidak sinkron atau outfit yang gagal cek zoom leher-kerah tidak boleh diajukan sebagai `PASS`.**
- Catat sumber di `SOURCES.md` (`references/footage.md`): untuk aset asli catat `link`, `lisensi`, pembedaan `author`/`uploader`/`kontributor_asli`, dan `tanggal_ambil`; untuk hasil generate catat sebagai `generated` beserta `provider` dan `prompt`-nya.
- Lolos QC visual: sinkron subjek/aksi/lokasi/era beat, bebas teks ngaco di gambar, anatomi & proporsi benar, cutout presisi, sambungan leher-kerah semua outfit lolos cek zoom (leher masuk kerah, ada bayangan kontak alami, bebas celah/seam/halo), dan prop mendarat di tangan presenter sinkron kata pemicu.

### E. Gerakan Karakter, Kamera POV 2.5D & Style Lock
- **Gerakan presenter:** jalur utama **rig badan penuh 2.5D (`full_body_rig`)** mengikuti 5 tahap pipeline di Bagian 2 (satu badan penuh per era: torso, lengan pivot bahu-siku, pose tangan memegang prop, wajah anchor konsisten 100%); jalur kedua **video generation** hanya untuk shot aksi fisik berlabel `VIDEO` dan ditolak jika wajah melenceng dari wajah anchor privat.
- **Kamera POV 2.5D:** pisahkan gambar menjadi lapisan depan, tengah, belakang (paralaks kedalaman + napas halus + geser fokus); **mode kamera yang sama dilarang di 2 beat berturut-turut**.
- **Transisi:** wajib mengikuti `references/transisi.md`; swipe polos dan pengulangan zoom-in/zoom-out/swipe dilarang; kombinasi transisi yang sama persis dilarang di 2 video berturut-turut.
- **Style Lock (3 pemeriksaan sebelum render final):**
  1. Semua **4 jurus wajib** pada Lembar DNA hadir.
  2. Tidak ada **jurus terlarang** yang muncul.
  3. Frame dibandingkan dengan **episode pilot** sebagai target rasa.

### F. Format Master, Teks Netral, Subtitle Verbatim, Watermark, Cover & Gate Produksi (`scripts/qc_video.py`)
- **Format master terkunci:** `1080x1920`, `30fps`, vertikal (MP4 H.264 + AAC-LC 48 kHz stereo `faststart`).
- **Font terkunci:** **Montserrat** (teks & subtitle) dan **Bebas Neue** (counter tahun, label era, & angka besar).
- **Aturan Warna Teks Netral Hitam-Putih:** Counter tahun, label era, label data, dan seluruh teks layar **hanya memakai warna netral hitam-putih** (`#FFFFFF` / `#000000` atau kontras abu netral seperlunya). **Dilarang memakai kuning, biru, oranye, atau warna neon slop.**
- **Aturan Subtitle Verbatim Tanpa Pill:** Subtitle **tanpa stabilo dan tanpa background pill**; teks putih **Montserrat ExtraBold**, **huruf kecil semua (*lowercase*)**, **tanpa tanda baca**, **verbatim** mengikuti kata yang terucap pada timestamp-nya (tanpa parafrase), dengan **outline/shadow tipis saja**, maksimal **2 baris** di zona aman bawah, chunk **2–4 kata** yang hilang **2 frame sebelum cut**.
- **Watermark terkunci:** teks `"GERONIMOLOGI"` font **Bebas Neue** *letterspaced*, ukuran sekitar `30px` pada `1080x1920`, di tengah **zona atas aman** dengan **kontras adaptif** terhadap terang/gelap latar.
- **Cover terkunci:** `1080x1920`, dibangun dari **cutout bersih episode** (bukan frame film), hero seukuran tampilannya di video, judul di zona aman (warna teks netral hitam-putih) dengan **gap bersih minimal `52px`** antara judul dan visual, **tanpa watermark**. Paket posting tidak dikerjakan repo ini.
- **Suara & TTS:** identitas suara adalah suara clone pemilik channel (pembuatan voice Speechma / ElevenLabs merupakan urusan pemilik dan Muse, bukan tugas agen repo ini). API key tidak boleh disimpan di repo. Timing visual mengikuti timestamp voice terukur dan `references/pelafalan.md`; sumber SFX & BGM merujuk `references/sumber-audio.md`.
- **Gate Produksi & QC Otomatis (`scripts/qc_video.py`):**
  - Status QC dibedakan tegas menjadi **`PASS`**, **`FAIL`**, dan **`BLOCKED`** (hambatan akses eksternal/API/folder atau ZIP aset wajah privat/tool). **Dilarang mengubah `FAIL` menjadi `PASS` dengan melonggarkan gate.**
  1. **Proporsi & Format:** `1080x1920` (9:16), `30fps`.
  2. **Audio Loudness:** master audio `loudnorm I=-14, TP=-1.0, LRA=7`; **PASS** jika integrated loudness **`-15` sampai `-13 LUFS`** dan true peak **`<= -1.0 dBTP`**, dengan hasil ukur dilaporkan.
  3. **Frame Beku, Kepadatan Beat, & Anti-Slideshow:** **FAIL** jika frame diam total `> 0,7 detik`, jika state visual bermakna `> 4 detik`, jika gerak hanya kamera pelan/subtitle, jika kolom `B-roll` kosong atau terisi `C-roll/overlay`, jika beat tidak sinkron subjek/aksi/lokasi/era, atau jika aset `IMAGE` tidak memiliki gerakan rig/layer.
  4. **Subtitle Verbatim:** potongan persis kata yang terucap pada timestamp-nya, **tanpa stabilo/background pill**, **Montserrat ExtraBold huruf kecil semua**, **tanpa tanda baca**, outline/shadow tipis saja, maksimal **2 baris**, chunk **2–4 kata** hilang **2 frame sebelum cut**; **FAIL** jika dua chunk tampil bersamaan `> 2 frame`. Kalimat yang sama dilarang tampil di bubble dan subtitle sekaligus.
  5. **Duplikat Registry:** **FAIL** jika kombinasi episode sama persis dengan baris di `references/registry-episode.md`.
  6. **Struktur, Fakta, & Atribusi `SOURCES`:** wajib memenuhi struktur `Hook → Bukti → Payoff Jawaban → Punchline`, audit fakta/sejarah/kostum, serta kelengkapan atribusi (`author`/`uploader`/`kontributor_asli`, link, lisensi, tanggal ambil, atau prompt `generated`).
  7. **Rig Badan Penuh, Cek Zoom Leher-Kerah, Prop di Tangan, & Privasi Aset Wajah Privat (`--check-presenter-privacy`, `--require-presenter-assets`):** **FAIL** jika `rig_mode` bukan `"full_body_rig"` (termasuk metode kepala+leher tempel), jika ada outfit tanpa `neck_collar_zoom_check: "pass"` sebelum render, jika beat prop tidak `prop_in_hand: true` sinkron kata pemicu, jika ada file aset wajah privat (PNG/JPG/ZIP/`anchor.json`) ter-track di Git, atau jika `presenter-assets-private/` tidak masuk `.gitignore`; **BLOCKED** jika aset wajah privat lokal belum tersedia saat hendak produksi.
  8. **Verifikasi Tools & Routing:** semua tools wajib di `TOOLS.md` dan skill yang terpicu di `references/tool-routing.md` benar-benar terpakai (atau fallback tercatat jelas). Laporan QC otomatis terpisah dari QC visual pemilik pada gate ACC.

### G. Gate Khas Presenter Era History
1. **Integritas Rig Badan Penuh & Privasi Wajah Anchor Pemilik (`presenter-assets-private/`):**
   - Presenter wajib tampil sebagai **rig badan penuh per era (`rig_mode: "full_body_rig"`)**: satu badan penuh utuh (torso, lengan pivot bahu-siku, pose tangan memegang prop) dengan **wajah anchor konsisten** dari path aset privat **`presenter-assets-private/`** (atau env `PRESENTER_ASSETS_PRIVATE_DIR`, dengan metadata referensi di `presenter-assets-private/anchor.json`). **Dilarang keras** metode kepala+leher ditempel ke outfit tanpa kepala.
   - Semua outfit wajib lolos **cek zoom sambungan leher-kerah (`neck_collar_zoom_check: "pass"`)** sebelum render (leher masuk ke kerah secara alami, ada bayangan kontak, bebas celah/seam/halo), dan setiap prop wajib mendarat serta dipegang di tangan presenter (**`prop_in_hand: true`**) tepat pada kata pemicu.
   - **Dilarang memakai wajah pengganti** atau membiarkan identitas wajah melenceng dari wajah anchor pemilik; bila folder/ZIP aset wajah privat tidak dapat diakses, status produksi wajib **`BLOCKED`**.
   - **Dilarang keras meng-commit** file aset wajah privat, ZIP wajah, atau `anchor.json` ke repo Git (`presenter-assets-private/` wajib terverifikasi ter-ignore oleh `.gitignore`).
   - Shot apa pun yang wajahnya melenceng dari wajah anchor privat, gagal cek zoom leher-kerah, atau tidak memakai rig badan penuh **otomatis ditolak di QC**. Pemakaian wajah pemilik **hanya untuk peran presenter gaya ini** dan wajib lolos **`Gate ACC Footage` eksplisit per episode** sebelum render.
2. **Payoff Menjawab Hook Pertanyaan:** Bila hook berbentuk pertanyaan (*"Kenapa..."*, *"Kalau..."*), naskah wajib mengandung kalimat jawaban inti secara eksplisit sebelum punchline penutup.
3. **Akurasi Sejarah & Kostum:** Detail era, tahun, simbol, dan properti kostum wajib terverifikasi sebelum render final; teks dekoratif acak hasil generate AI di dalam latar wajib dibuang/ditolak.

### H. Routing Skill & Tool Otomatis (`references/tool-routing.md`) & Log Laporan Episode
- Pada setiap tahap produksi, agen wajib mengecek tabel di `references/tool-routing.md` dan memanggil skill/tool yang cocok secara otomatis (atau menjalankan fallback yang tertulis bila skill tidak tersedia).
- Skill niche kondisional hanya dipakai bila adegan benar-benar membutuhkan efeknya dan tidak boleh melanggar `Style Lock` atau aturan teks netral hitam-putih.
- Setiap laporan episode **wajib** mencantumkan tabel **Log Skill & Tool yang Dipakai beserta alasan pemicunya** sesuai format di `references/tool-routing.md`.

---

## 5. Rubrik Penilaian Dua Skor & Benchmark Pilot

- Pilot lolos hanya jika **dua syarat** terpenuhi: (a) skor naik di atas benchmark, dan (b) pemilik memberi **ACC eksplisit** atas video pilot jadi.

| Aspek Penilaian | Benchmark Saat Ini | Syarat Lolos Pilot |
|---|---|---|
| **Fidelitas Adaptasi Gaya** | `7/10` | Naik di atas benchmark (`>= 8.5/10`) + seluruh 4 jurus wajib hadir, presenter rig badan penuh per era dengan wajah anchor 100% konsisten dari `presenter-assets-private/`, sambungan leher-kerah lolos cek zoom, prop mendarat di tangan sinkron kata pemicu, dan hook pertanyaan terjawab tuntas oleh payoff. |
| **Kualitas Eksekusi Visual** | `5/10` | Naik di atas benchmark (`>= 7.5/10`) + gerak rig badan penuh (torso, pivot bahu-siku, pose tangan memegang prop) hidup (anti-slideshow), sinkron subjek/aksi/lokasi/era, bebas teks ganda/ngaco, akurasi sejarah bersih, lolos `scripts/qc_video.py` (`PASS`) + **ACC eksplisit pemilik**. |

> Naskah dan spec gerak episode pilot disimpan di `examples/pilot/` (tanpa menyertakan aset wajah privat pemilik).

---

## 6. Primitives (`starter-remotion/src/primitives/`) & Catatan Adapter Platform

### Primitives Siap Pakai
- `CameraRig.tsx`: `push`, `pull`, `pan`, `punch-in`, `micro-shake`, `blur-rack`, `pov-2.5d` (GSAP easing).
- `Transitions.tsx`: `whip-pan`, `zoom-blur`, `flash`, `film-burn`.
- `CutoutStage.tsx`: `slide-in`, `pose-swap`, `duplikasi karakter`, `rig badan penuh & pivot lengan bahu-siku`, `alpha-mask reveal`.
- `VfxPack.tsx`: `counter angka besar`, `kaca pembesar`, `sparkle`, `speech bubble`, dll. (pakai hanya yang lolos Style Lock Presenter Era).
- `SubtitleEngine.tsx`: mesin subtitle verbatim tanpa pill (`Montserrat ExtraBold`, lowercase, 2-frame pre-cut clear, zona aman).
- `AudioLayer.tsx`: BGM auto-ducking & trigger SFX presisi per frame.
- `Watermark.tsx` & `CoverBuilder.tsx`: watermark adaptif dan cover `1080x1920` sesuai spec terkunci.

### Catatan Adapter Platform
- **`Gate Pilihan Tema` (bubble opsi ketuk):** Pada platform yang mendukung UI pertanyaan interaktif bawaan, tampilkan kandidat tema sebagai bubble opsi ketuk (1 baris pendek judul + sudut kontras) lalu tunggu pilihan pengguna. Pada chat murni tanpa UI pertanyaan interaktif, tampilkan pilihan bernomor ringkas.
- **Eksekusi render & QC:** Jalankan `npm run render` dan `python3 scripts/qc_video.py --check-presenter-privacy --require-presenter-assets ...` melalui terminal lingkungan masing-masing.
- **Konfigurasi path aset privat & API key:** Aset wajah privat ditaruh di folder lokal `presenter-assets-private/` (atau path via `PRESENTER_ASSETS_PRIVATE_DIR`) di luar Git; API key dipasang via environment variable sesuai `TOOLS.md` — **tidak pernah** ditulis ke file di dalam repo.
