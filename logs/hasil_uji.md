
# C. Bukti Akuisisi dan Pengujian

## C.1 Hasil Akuisisi Data

| Parameter | Hasil |
|---|---|
| ID sesi 30 menit | 20261203_200830_aa922e |
| Mulai (WIB) | 3 Desember 2026, 20:08:30 |
| Selesai (WIB) | 3 Desember 2026, 20:38:30 |
| Durasi (detik) | 1800,015 |
| Event sesuai filter diterima | 75 |
| Event unik baru tersimpan | 75 |
| Duplikasi | 0 |
| Payload ditolak | 0 |
| DB error | 0 |
| Jumlah sampel latensi | 75 |
| Median selisih waktu (detik) | 0,824 |
| P95 selisih waktu (detik) | 8,655 |
| Jumlah reconnect dan durasi jeda | 1 kali, 6,062 detik |

Akuisisi data dilakukan secara langsung menggunakan Wikimedia
Recent Changes Stream pada Wikipedia bahasa Indonesia (idwiki).
Selama pengamatan 30 menit, seluruh 75 event yang sesuai dengan
filter berhasil disimpan ke Neo4j tanpa duplikasi, penolakan
payload, maupun kesalahan database.

## C.2 Hasil Pengujian Integritas

| Uji | Ekspektasi | Hasil aktual | Bukti/log |
|---|---|---|---|
| Duplikasi | Event tetap satu | Jumlah event yang diuji sebelum dan sesudah pengiriman ulang tetap 1. Pengujian lulus. | integrity_tests.jsonl |
| Payload tidak valid | Ditolak, tidak tersimpan | Payload berhasil ditolak dan jumlah data yang tersimpan adalah 0. Pengujian lulus. | integrity_tests.jsonl |
| Gangguan stream | Status putus, reconnect, dan event masuk kembali | Terjadi ChunkedEncodingError. Koneksi berhasil dipulihkan dalam 6,062 detik dan penyimpanan event dilanjutkan. | session_20261203_200830_aa922e.jsonl |

## C.3 Pengujian Replay

| Parameter | Hasil |
|---|---|
| Mode | REPLAY |
| Status | REPLAY_STOPPED |
| Event diproses | 75 |
| Event unik baru tersimpan | 0 |
| Event duplikat | 75 |
| Event ditolak | 0 |
| Hasil pengujian | Berhasil |
| Bukti/log | replay.jsonl |

Pengujian replay menggunakan rekaman 75 event aktual dari sesi
akuisisi 30 menit. Seluruh event berhasil diproses kembali tanpa
menghasilkan duplikasi node Edit. Dashboard menampilkan penanda
REPLAY untuk membedakan rekaman data dengan stream langsung.

## C.4 Analisis dan Keterbatasan Pengujian

### Sinkronisasi Jam

Terdapat beberapa nilai selisih waktu negatif yang kemungkinan
disebabkan oleh perbedaan sinkronisasi jam antara sumber data
dan komputer kolektor. Nilai tersebut tetap dipertahankan agar
hasil pengukuran sesuai dengan data aktual.

### Gangguan Koneksi

Selama akuisisi terjadi satu gangguan koneksi dengan durasi
pemulihan 6,062 detik. Terdapat kemungkinan event tidak diterima
selama gangguan tersebut. Jumlah event yang mungkin hilang
tidak dapat dipastikan.

### Perbedaan Jumlah Data

Jumlah event keseluruhan pada dataset LIVE adalah 77 event,
terdiri dari 2 event pengujian awal dan 75 event dari sesi
akuisisi 30 menit. Sementara itu, dataset REPLAY menggunakan
75 event dari sesi akuisisi utama.

### Metode Perhitungan Latensi

Selisih waktu dihitung berdasarkan waktu penerimaan event
dikurangi waktu kejadian event.

Median diperoleh dari nilai tengah 75 sampel latensi yang
telah diurutkan.

Persentil ke-95 (P95) dihitung menggunakan metode nearest-rank,
yaitu pembulatan ke atas dari 0,95 dikalikan jumlah sampel.

Posisi P95 = ceil(0,95 x 75) = 72

Hasil median adalah 0,824 detik dan hasil P95 adalah
8,655 detik.

## C.5 Kesimpulan Pengujian

Sistem berhasil melakukan akuisisi data aktual selama minimal
30 menit, menyimpan event unik, mencegah duplikasi, menolak
payload tidak valid, dan memulihkan koneksi ketika terjadi
gangguan. Mode replay juga berhasil dijalankan sebagai
alternatif demo cadangan.
