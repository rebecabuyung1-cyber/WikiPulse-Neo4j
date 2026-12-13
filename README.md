# WikiPulse — Graf Aktivitas Penyuntingan Wikipedia

Tugas Besar Pemrosesan Data Real Time (IF2546603) · S1 Informatika · Universitas Atma Jaya Yogyakarta  
Studi kasus 4.3 — Neo4j

## 1. Deskripsi

WikiPulse memantau aktivitas penyuntingan Wikipedia melalui Wikimedia Recent Changes Stream menggunakan Server-Sent Events (SSE). Kolektor Python memfilter event penyuntingan Wikipedia Indonesia (`idwiki`), memvalidasi data, menyamarkan identitas kontributor, dan menyimpannya ke Neo4j. Dashboard Streamlit menampilkan hasil query Cypher, status sumber, serta waktu pembaruan.

Tiga pertanyaan analitis:
- Halaman apa yang paling aktif disunting dalam 15 menit terakhir?
- Pasangan halaman berbeda apa yang disunting oleh kontributor yang sama?
- Berapa proporsi edit bot pada setiap wiki?

## 2. Struktur repositori

```text
02_Repositori/
├── src/
│   ├── common.py
│   ├── init_db.py
│   ├── collector.py
│   ├── dashboard.py
│   ├── replay.py
│   └── test_integrity.py
├── queries/
│   ├── 00_schema.cypher
│   ├── 01_active_pages.cypher
│   ├── 02_shared_contributors.cypher
│   ├── 03_bot_proportion.cypher
│   ├── 04_recent_events.cypher
│   └── 05_graph_demo.cypher
├── data/                 # Sampel aktual tersamar (JSONL)
├── logs/                 # Log akuisisi, ringkasan dan pengujian
├── .gitignore
├── compose.yaml
├── requirements.txt
├── setup_env.py
└── README.md
```

Diagram alur dan model graf disertakan dalam folder `03_Diagram_Rancangan` pada paket pengumpulan dan dalam laporan.

## 3. Persiapan lingkungan (instalasi baru)

Prasyarat: Python 3.11/3.12, Docker Desktop dengan Docker Compose, serta akses internet untuk instalasi dan akuisisi LIVE. Perintah berikut menggunakan PowerShell di Windows. Buka folder `02_Repositori` sebagai direktori kerja.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install altair
New-Item -ItemType Directory -Force -Path data,logs | Out-Null
python setup_env.py
```

Jika aktivasi PowerShell diblokir kebijakan eksekusi, jalankan Python langsung melalui `.\.venv\Scripts\python.exe` tanpa aktivasi. Semua perintah `python` di bawah dapat menggunakan interpreter tersebut.

**Proyek yang sudah berjalan:** lewati pembuatan ulang environment dan pertahankan `.env` lama secara lokal. Apabila virtual environment masih ada di proyek `Neo4j_Wikipedia` lama, contoh perintah untuk laptop yang digunakan dalam pengerjaan:

```powershell
$py = "D:\SEMESTER 5 kuyy\Pemrosesan Data Real Time\Neo4j_Wikipedia\.venv\Scripts\python.exe"
& $py --version
```

Gunakan `& $py` sebagai pengganti `python` pada perintah selanjutnya. Path absolut tersebut hanya contoh untuk komputer pengerjaan, bukan persyaratan bagi pengguna lain.

File `.env` memuat konfigurasi koneksi, password, kunci HMAC untuk pseudonimisasi, filter wiki, dan User-Agent. Jangan bagikan file tersebut. Pertahankan kunci pseudonimisasi yang sama agar ID kontributor konsisten dalam pengamatan berikutnya. Filter default `WIKIS=idwiki`; `enwiki` hanya ditambahkan apabila event terlalu jarang. Pengamatan yang dilaporkan menggunakan `idwiki` saja.

## 4. Menjalankan Neo4j

Buka Docker Desktop. Dari direktori repositori:

```powershell
docker compose up -d
docker compose ps
python src/init_db.py
```

Neo4j menggunakan image `neo4j:5.26`, port HTTP 7474 dan Bolt 7687 yang terikat pada localhost. Buka http://localhost:7474, gunakan `bolt://localhost:7687`, username `neo4j`, dan password dari `.env`. Periksa dengan Cypher:

```cypher
SHOW CONSTRAINTS;
```

```cypher
SHOW INDEXES;
```

Model: `(Contributor)-[:MADE]->(Edit)-[:ON_PAGE]->(Page)-[:IN_WIKI]->(Wiki)`. Kunci unik masing-masing adalah `anon_id`, `event_id`, `page_key`, dan `wiki_id`. Indeks `edit_time_idx` mendukung filter waktu kejadian. Kolektor memvalidasi data sebelum penyimpanan; `MERGE` mencegah duplikasi event. ID event dibentuk dari wiki dan ID recent change; identitas halaman dari wiki dan judul. ID kontributor menggunakan HMAC-SHA256 atas wiki dan identitas sumber. Identitas mentah tidak disimpan dalam sampel.

Compose memakai nama proyek `neo4j_wikipedia` dan volume persisten. Jangan menghapus volume (`docker compose down -v`) jika ingin mempertahankan data lama. Pada komputer baru, database awal kosong sampai data diakuisisi atau diputar ulang.

## 5. Akuisisi langsung dan integritas

Sinkronkan jam komputer sebelum pengamatan. Uji sumber (mengambil satu sampel aktual tanpa menulis ke Neo4j):

```powershell
python src/collector.py --probe --minutes 3
```

Jalankan sesi utama minimal 30 menit:

```powershell
python src/collector.py --minutes 30
```

Biarkan kolektor selesai secara otomatis. Sampel tersamar tersimpan di `data/live_<ID>.jsonl`; log sesi di `logs/session_<ID>.jsonl`; ringkasan di `logs/summary_<ID>.json`. Status kolektor untuk dashboard berada pada `logs/status.json` dan dihasilkan saat program berjalan.

Hasil sesi utama yang dilaporkan: `20261203_200830_aa922e`.

| Parameter | Hasil aktual |
|---|---:|
| Tanggal | 3 Desember 2026 |
| Durasi | 1800,015 detik |
| Event diterima sesuai filter | 75 |
| Event unik tersimpan | 75 |
| Event di luar filter | 67.373 |
| Duplikasi / penolakan / kesalahan DB selama sesi | 0 / 0 / 0 |
| Jumlah reconnect | 1 |
| Jumlah sampel latensi | 75 |
| Median latensi | 0,824 detik |
| P95 latensi | 8,655 detik |

Latensi dihitung dari `received_ts - event_ts` dalam detik; P95 menggunakan nearest-rank. Beberapa nilai negatif kemungkinan dipengaruhi perbedaan jam atau resolusi waktu sumber. Nilai asli dipertahankan. Gangguan aktual `ChunkedEncodingError` berhasil dipulihkan dalam 6,062 detik. Event kembali diterima setelah pemulihan, tetapi tidak dapat dipastikan bahwa tidak ada event yang terlewat selama jeda.

Uji duplikasi dan payload invalid menggunakan sampel LIVE yang sudah tersimpan pada database:

```powershell
python src/test_integrity.py "data/live_20261203_200830_aa922e.jsonl"
```

Untuk sesi baru, ganti nama file dengan sampel aktual yang sudah tersimpan. Hasil uji dilaporkan pada `logs/integrity_tests.jsonl`: jumlah event yang diuji tetap 1 setelah pengiriman ulang; payload invalid ditolak dan 0 data invalid tersimpan. Kedua uji lulus pada pengerjaan.

## 6. Query dan dashboard

Buka Neo4j Browser. Untuk menjalankan file query, atur parameter berikut satu per satu:

```cypher
:param mode => 'LIVE'
```

```cypher
:param as_of => toInteger(timestamp() / 1000)
```

Salin dan jalankan isi file sesuai tujuan:

| File query | Tujuan |
|---|---|
| `01_active_pages.cypher` | Halaman paling aktif dalam 15 menit terakhir |
| `02_shared_contributors.cypher` | Pasangan halaman berbeda dengan kontributor bersama |
| `03_bot_proportion.cypher` | Proporsi edit bot per wiki |
| `04_recent_events.cypher` | Event terbaru untuk dashboard/demo |
| `05_graph_demo.cypher` | Visualisasi lintasan antarhalaman melalui kontributor |

Untuk mengulang analisis historis sesi utama yang telah selesai, gunakan `:param as_of => 1796305110` sebagai acuan akhir sesi. Jangan menyebut hasil historis tersebut sebagai jendela 15 menit dari waktu sekarang. Query pasangan halaman dan proporsi bot memakai seluruh dataset mode terpilih.

Jalankan dashboard pada terminal terpisah (gunakan interpreter Python yang telah dipersiapkan):

```powershell
python -m streamlit run src/dashboard.py
```

Buka URL lokal yang ditampilkan di terminal (biasanya http://localhost:8501; dapat berbeda jika port terpakai). Dashboard WikiPulse menampilkan kartu statistik, grafik halaman aktif, komposisi bot, tabel kolaborasi, event terbaru, status sumber, dan waktu pembaruan. Tersedia pilihan LIVE/REPLAY, acuan waktu, pencarian, dan pembaruan otomatis. Untuk hasil sesi LIVE yang telah selesai, pilih acuan `Akhir sesi` atau `Otomatis` ketika status sesi selesai. Untuk pemantauan berlangsung, pilih LIVE dan `Waktu sekarang` atau `Otomatis`.

Hasil query LIVE pada pengerjaan: 77 edit (75 dari sesi utama dan 2 dari uji awal), 29 edit bot (37,66%) dan 48 non-bot. Halaman Wikipedia:Permintaan pelindungan halaman/Peningkatan memperoleh 3 edit pada jendela historis 15 menit. Pasangan CodeVana dan Pangu Pati memiliki satu kontributor bersama. Hasil pengamatan terbatas pada wiki Indonesia dan periode pengambilan data yang singkat.

## 7. Demo cadangan — REPLAY

Hentikan kolektor LIVE sebelum menjalankan REPLAY. Gunakan rekaman tersamar dari sesi utama:

```powershell
python src/replay.py "data/live_20261203_200830_aa922e.jsonl" --delay 0.5
```

Pilih dataset `REPLAY` pada sidebar dashboard. Mode ini harus diberi label rekaman aktual, bukan stream yang sedang berlangsung. Pada database lama, 75 event yang diputar ulang semuanya sudah ada sehingga tidak menghasilkan node Edit baru (75 duplikat, 0 penolakan). Dashboard REPLAY menampilkan 75 edit, 62 halaman unik, 31 kontributor samaran dan 29 edit bot (38,67%). Pada database baru, replay dapat menambahkan event tersebut sebagai data REPLAY; angka duplikasi akan berbeda. Gunakan mode REPLAY untuk melihat hasil rekaman tersebut, bukan mode LIVE. Replay tidak dihitung sebagai sesi akuisisi langsung.

## 8. Bukti pengujian dan keamanan berkas

Pertahankan sampel aktual serta log sesi utama, ringkasan, uji integritas, dan replay di repositori. Sertakan bukti hasil query, pengujian, dan dashboard dalam paket pengumpulan/laporan. File status runtime dibuat ulang saat kolektor atau replay berjalan. Jangan mengunggah `.env`, `.venv`, `__pycache__/`, kata sandi, token, atau identitas kontributor asli. Periksa `.gitignore` sebelum mengunggah repositori.

## 9. Sumber dan atribusi

Sumber data: Wikimedia Recent Changes Stream, https://stream.wikimedia.org/v2/stream/recentchange. Pengambilan utama tanggal 3 Desember 2026 pukul 20.08.30–20.38.30 WIB berdasarkan ringkasan sesi.

- Wikimedia Recent Changes Stream: https://www.mediawiki.org/wiki/API:Recent_changes_stream
- Wikimedia EventStreams: https://wikitech.wikimedia.org/wiki/Event_Platform/EventStreams_HTTP_Service
- Neo4j Python Driver: https://neo4j.com/docs/python-manual/current/
- Cypher: https://neo4j.com/docs/cypher-manual/current/
- Streamlit: https://docs.streamlit.io/
- Altair: https://altair-viz.github.io/
- Pandas: https://pandas.pydata.org/docs/
- Requests: https://requests.readthedocs.io/
- python-dotenv: https://pypi.org/project/python-dotenv/
- Docker Compose: https://docs.docker.com/compose/

Penyusunan kode dan dokumentasi dibantu ChatGPT; implementasi, pengujian, serta hasil pengamatan dilaporkan berdasarkan pengerjaan aktual kelompok. Cantumkan nama, peran, dan kontribusi anggota pada laporan akhir.
