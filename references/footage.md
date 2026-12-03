# Sumber Footage & Format `SOURCES` (`references/footage.md`)

Dokumen ini mengunci daftar sumber footage yang diizinkan, urutan pengadaan aset, kewajiban membedakan **author**, **uploader**, dan **kontributor asli**, serta format standar pencatatan `SOURCES.md` untuk seluruh episode `presenter-era-history`.

---

## 1. Daftar Sumber Footage Terkunci

Hanya sumber berikut yang diizinkan untuk aset footage asli:

| Jenis | Sumber Terkunci | Catatan Lisensi |
|---|---|---|
| **Foto** | **Wikimedia Commons** | Wajib cek lisensi per file (Public Domain / CC0 / CC-BY / CC-BY-SA) — bedakan author karya asli vs uploader Wikimedia! |
| **Foto** | **Pexels** | Pexels License (gratis komersial; catat fotografer & URL halaman asli). |
| **Foto** | **Pixabay** | Pixabay Content License (gratis komersial; cek bebas merek dagang/wajah tak berizin). |
| **Foto** | **Unsplash** | Unsplash License (gratis komersial; catat fotografer & URL halaman asli). |
| **Video** | **Coverr** | Coverr Free License (gratis komersial; potong klip 1–2 detik dari momen aksi terbaik). |
| **Video** | **Mixkit** | Mixkit Stock Video Free License (cek keterangan lisensi per klip). |

> **Larangan keras:** Sumber di luar daftar terkunci di atas **tidak dipakai**. Aset tanpa lisensi yang jelas, aset hasil *scraping* tanpa atribusi, atau aset yang sudah dipakai video lain **wajib ditolak**.

---

## 2. Urutan Pengadaan & Validasi Sinkronisasi

1. **Cari footage asli berlisensi yang sinkron dulu** dari daftar terkunci di atas (harus menampilkan subjek, aksi, lokasi, dan era yang tepat sesuai kata pemicu kalimat naskah).
2. **Jika footage asli yang sinkron tidak ditemukan**, barulah **generate** image/video yang persis mengikuti subjek, aksi, lokasi, dan era naskah (mengelilingi layer wajah privat di `presenter-assets-private/` tanpa pernah men-generate ulang wajah pemilik), lalu catat sebagai `generated` beserta `prompt` lengkapnya di `SOURCES.md`.
3. **Label generate wajib satu per aset:**
   - `IMAGE`: pose/diam yang **wajib terbukti digerakkan rig/layer** (bukan sekadar zoom kamera).
   - `VIDEO`: hanya untuk gerakan kontinu atau aksi fisik yang tidak efektif dicapai rig cutout; wajib lolos QC kesesuaian wajah terhadap cutout asli di `presenter-assets-private/`.
4. **Rasio aset asli yang dihitung:** Aset yang gagal sinkron **tidak boleh** dihitung sebagai aset asli yang valid. Laporkan rasio aktual **setelah** validasi sinkronisasi.

---

## 3. Kewajiban Pembedaan Author, Uploader, & Kontributor Asli

Banyak arsip (terutama **Wikimedia Commons**) menampilkan nama **uploader** yang berbeda dari pencipta asli karya. Pada setiap entri `SOURCES.md`, agen **wajib** membedakan tiga peran ini secara eksplisit:

- **`author` (Pencipta Karya Asli):** Fotografer, pelukis, pembuat ilustrasi, atau pembuat rekaman asli (misalnya `"Napoleon Sarony (c. 1890)"`, bukan nama akun yang mengunggah ulang).
- **`uploader` (Pengunggah ke Platform):** Akun/pengguna yang mengunggah file ke platform sumber (misalnya `"Wikimedia user: XYZ"` — bila sama dengan author, tulis eksplisit `"sama dengan author"`).
- **`kontributor_asli` (Institusi / Koleksi / Pemegang Arsip Asal):** Museum, perpustakaan, atau sumber digitasi asal karya bila ada (misalnya `"Library of Congress"`, `"Rijksmuseum"`, atau `"-"` jika karya langsung fotografer Pexels/Unsplash).

> Menyamakan `uploader` Wikimedia sebagai `author` tanpa mengecek metadata halaman file dianggap **cacat atribusi (`FAIL` QC)**.

---

## 4. Format Wajib `SOURCES.md` per Episode

### A. Tabel Aset Footage Asli (Sumber Terkunci)

| ID Aset | Beat | Jenis (`FOTO`/`VIDEO`) | Sumber Platform | Link Halaman Asli | Lisensi & Link Lisensi | Author (Pencipta Asli) | Uploader | Kontributor Asli / Arsip | Tanggal Ambil | Status Sinkron |
|---|---|---|---|---|---|---|---|---|---|---|
| `ft_01` | Beat 1 | `FOTO` | Wikimedia Commons | `https://commons.wikimedia.org/wiki/File:...` | Public Domain (`PD-US-expired`) | Nama pencipta asli | Akun pengunggah | Koleksi/institusi asal | `YYYY-MM-DD` | `SYNC` |

### B. Tabel Aset Generated (Jika Footage Asli Sinkron Tidak Ditemukan)

| ID Aset | Beat | Label (`IMAGE`/`VIDEO`) | Status Sumber | Provider & Model | Prompt Lengkap | Gerak Rig/Layer (Wajib untuk `IMAGE`) | Tanggal Generate | Status Sinkron |
|---|---|---|---|---|---|---|---|---|
| `gen_01` | Beat 2 | `IMAGE` | `generated` | Google Flash | `"prompt lengkap sesuai subjek/aksi/lokasi/era..."` | `rig torso + pivot lengan + pose-swap ekspresi` | `YYYY-MM-DD` | `SYNC` |

### C. Tabel Aset Audio (SFX & BGM — merujuk `references/sumber-audio.md`)

| ID Aset | Jenis (`SFX`/`BGM`) | Sumber / Tool | Title | Creator / Author | License | License URL | Foreign Landing URL / File | Tanggal Ambil |
|---|---|---|---|---|---|---|---|---|
| `sfx_01` | `SFX` | Openverse CC0 | `Deep Whoosh #1` | `Kinoton` | `cc0` | `https://creativecommons.org/publicdomain/zero/1.0/` | `https://freesound.org/people/Kinoton/sounds/351256` | `YYYY-MM-DD` |
