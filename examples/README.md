# Contoh Episode Pilot (`examples/`)

Folder ini hanya menyimpan **naskah (`naskah.md`)** dan **spec gerak (`motion-spec.json`)** episode pilot untuk gaya **Presenter Era History**. Sesuai aturan privasi dan repo ramping, **aset wajah pemilik (`presenter-assets-private/`), master video `.mp4`, dan audio mentah `.wav` tidak pernah disimpan di repo ini**.

## Status Pilot (`v1.0.0`)

| File | Benchmark Internal | Status Pilot |
|---|---|---|
| [`pilot/naskah.md`](pilot/naskah.md) & [`pilot/motion-spec.json`](pilot/motion-spec.json) | Fidelitas `7/10`, Eksekusi `5/10` | **WAITING_OWNER_ANCHOR_SHEET** — menunggu folder lokal privat `presenter-assets-private/` (`cutouts/*.png` + `anchor.json`) tersedia saat pemilik memberi instruksi; dilarang memakai wajah pengganti |

## Syarat Lolos Pilot

Episode pilot wajib lolos dua syarat sebelum produksi rutin berjalan:
1. Skor rubrik **naik di atas benchmark** (`Fidelitas >= 8.5/10`, `Eksekusi >= 7.5/10`) dan lolos `scripts/qc_video.py` (`PASS`).
2. Video pilot yang sudah jadi mendapat **ACC eksplisit pemilik**.

Episode pilot yang lolos ACC menjadi acuan target rasa pada pemeriksaan ketiga **Style Lock** untuk episode-episode berikutnya.
