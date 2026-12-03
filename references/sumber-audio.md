# Sumber Audio

## Sumber SFX tetap & Tool Audio Terverifikasi

- **Openverse API (CC0):** `https://api.openverse.org/v1/audio/?q=whoosh&license=cc0&format=json` — untuk video monetisasi **hanya gunakan lisensi `CC0`**; wajib catat `title`, `creator`, `license`, `license_url`, dan `foreign_landing_url` di `SOURCES.md`.
- **Real SFX:** `https://github.com/Clipwing/skills/tree/main/skills/real-sfx` (MIT; paket `uisfx` CC0) — bangun dan index library lokal hanya dari sumber rekaman berlisensi yang diizinkan (`setup.py add-library ... --index`).
- **Earshot:** `https://github.com/Leonxlnx/earshot` (MIT; hasil render bebas pakai komersial/CC0) — dipakai untuk memilih/mengukur SFX serta membuat SFX berbasis kode bila rekaman asli yang cocok tidak tersedia.
- **Sumber rekaman tambahan (wajib cek lisensi per file sebelum dipakai):**
  - **Mixkit** (kit SFX Mixkit berlisensi gratis)
  - **Freesound CC0** (filter khusus `CC0`)
  - **Pixabay** (Sound Effects — cek lisensi per file)
  - **Sonniss GDC** (bundle gratis — cek ketentuan lisensi tiap arsip)
  - **99sounds** dan **Zapsplat** (tetap cek ketentuan lisensi & atribusi per paket sebelum dipakai)

## Sumber backsound tetap

- **Kit musik royalty-free Mixkit** (dan sumber BGM bebas lisensi yang telah dicek lisensinya per file, mis. Pixabay / Openverse CC0)

## Aturan

- Setiap SFX dan backsound yang dipakai wajib dicatat sumber dan lisensi per asetnya di `SOURCES.md` dan laporan episode (termasuk `title`, `creator`, `license`, `license_url`, `foreign_landing_url` untuk Openverse CC0).
- Aset tanpa lisensi yang jelas wajib ditolak. Untuk video monetisasi, aset Openverse wajib `CC0`.
- Lagu komersial hanya boleh menjadi referensi mood, tidak pernah dipakai langsung.
- Backsound dipilih setelah naskah terkunci, mengikuti rasa/mood naskah. Satu video satu BGM utama, dan BGM yang sama persis dilarang diulang antar-episode.
- SFX wajib menempel tepat pada kata pemicu atau kejadian visual; BGM berada di bawah voice dengan auto-ducking.
- Master audio wajib memenuhi `loudnorm I=-14, TP=-1.0, LRA=7` (integrated loudness `-15` sampai `-13 LUFS`, true peak maksimal `-1.0 dBTP`), dengan hasil ukur dilaporkan.
- **Pemisahan tugas voice:** Pembuatan voice (Speechma dan ElevenLabs) merupakan urusan pemilik dan Muse, bukan tugas agen repo ini.
