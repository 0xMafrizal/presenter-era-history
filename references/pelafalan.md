# Kamus Pelafalan

Wajib dibaca sebelum generate voice. File ini dimulai 28 Nov 2026 sebagai kamus hidup; entri baru ditambah dari koreksi pemilik sesudah mendengar hasil voice.

## Aturan
- Angka panjang dieja dalam naskah voice.
- Nama asing/peneliti: tulis pelafalan fonetik Indonesia di kolom "Baca" sebelum generate.
- Kata yang pernah salah baca TTS wajib masuk tabel dan tidak boleh terulang.

## Tabel entri
| Tulis | Baca | Catatan |
|---|---|---|
| (contoh format) | (fonetik) | (konteks) |

Entri terverifikasi ditambah hanya dari koreksi pemilik, bukan tebakan.

---

## Routing TTS & Aturan Voice Per Beat Pendek (Step 2)

- **Chunk pendek per beat**: generate **maksimal 1 beat atau sekitar `12 detik` per chunk** — **DILARANG** men-generate 2 chunk panjang untuk seluruh naskah.
- **Speed terkunci `1x`**: penyesuaian ritme dilakukan lewat **jeda antar beat**, bukan mempercepat atau memperlambat speed voice.
- **Routing Bahasa Indonesia**:
  - Utama: **Speechma** (`speed 1x`).
  - Stok / test Indonesia: **Google AI Studio TTS** (`speed 1x`).
  - Opsional berbayar: **ElevenLabs** — **HANYA dengan izin eksplisit pemilik per pemakaian** (konektor opsional: `scripts/elevenlabs_tts.py`, API key hanya dari env var `ELEVENLABS_API_KEY`, wajib estimasi karakter/kredit sebelum generate, otomatis fallback bila tidak tersedia).
- **Routing Bahasa Inggris**:
  - Utama (lokal gratis): **Kokoro** (`speed 1x`).
  - Alternatif: **Speechma** atau **ElevenLabs** **HANYA bila dipilih pemilik**.
- **Verifikasi wajib pasca-voice (sebelum animasi)**:
  - Cocokkan transkrip hasil voice terhadap naskah final.
  - Pastikan **kata terakhir utuh** dan **tidak ada kata hilang/terpotong**.
  - Hitung **WPM nyata dari timestamp kata asli**; deviasi **`> ±5 WPM` = GAGAL** dan voice wajib diperbaiki sebelum animasi.
