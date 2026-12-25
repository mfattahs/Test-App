# Implementation Guide: Aplikasi Manajemen Kode Rekening & Item Belanja

**Versi:** 1.0  
**Audiens:** Junior Programmer / AI Implementor  
**Dokumen Acuan Wajib (Baca Sebelum Coding):**
1. [PRD.md](./PRD.md) — Kebutuhan bisnis, aturan bisnis, alur pengguna, & *acceptance criteria*.
2. [data_model.md](./data_model.md) — Skema tabel `rekening_belanja`, tipe/panjang data, constraint, & DDL SQLite.
3. [API_spec.md](./API_spec.md) — Daftar endpoint `/api/v1/...`, validasi, format JSON, & kode error.
4. [UI_spec.md](./UI_spec.md) — Token Tailwind CSS, layout 1 halaman, komponen, modal, & state UI.

> **Prinsip Utama:** Ikuti dokumen di atas secara ketat. Jangan menambah fitur di luar cakupan (*Out of Scope*) agar aplikasi tetap sederhana, cepat selesai, dan mudah diuji secara lokal di Windows.

---

## 1. Struktur Folder yang Disarankan

Gunakan struktur sederhana memisahkan backend dan frontend dalam satu folder proyek:

```text
00 Test App/
├── PRD.md
├── data_model.md
├── API_spec.md
├── UI_spec.md
├── implementation_guide.md
├── backend/
│   ├── app/
│   │   ├── main.py          # Entry point FastAPI, konfigurasi CORS, startup init DB
│   │   ├── database.py      # Koneksi SQLite, eksekusi DDL inisialisasi tabel & index
│   │   ├── schemas.py       # Skema Pydantic (request, response, validasi & trim)
│   │   ├── service.py       # Logika bisnis CRUD, hitung total (Decimal), cek duplikat
│   │   └── routes.py        # Definisi endpoint /api/v1/...
│   ├── requirements.txt     # fastapi, uvicorn, pydantic (tanpa dependency berat)
│   └── app.db               # File database SQLite (dibuat otomatis, abaikan di Git)
└── frontend/
    ├── src/
    │   ├── api/
    │   │   └── rekeningApi.js   # Fungsi pemanggil HTTP ke backend
    │   ├── components/
    │   │   ├── Header.jsx       # Sticky header + garis aksen 4 warna + tombol Tambah
    │   │   ├── Toolbar.jsx      # Search (debounce) + filter Status + reset
    │   │   ├── RekeningTable.jsx# Tabel data + skeleton loading + empty/error state
    │   │   ├── FormModal.jsx    # Modal Tambah/Edit + live preview Total + error 422/409
    │   │   ├── ConfirmModal.jsx # Modal konfirmasi Nonaktifkan
    │   │   └── Toast.jsx        # Notifikasi sukses/gagal
    │   ├── utils/
    │   │   └── format.js        # Helper format Rupiah, koefisien, & mapping error API
    │   ├── App.jsx              # State utama halaman 1 layar
    │   ├── index.css            # Tailwind CSS + token @theme + font Instrument Sans
    │   └── main.jsx
    ├── .env.example             # VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
    └── package.json
```

> **Catatan Arsitektur:** Untuk skala MVP ini, gunakan modul bawaan Python **`sqlite3`** langsung (tidak wajib ORM berat seperti SQLAlchemy) agar kode sangat mudah dibaca dan constraint `CHECK` / `COLLATE NOCASE` dari `data_model.md` berjalan persis apa adanya.

---

## 2. Guardrails Penting (Wajib Diikuti Implementor)

### Lakukan (*Do*)
- **Inisialisasi database otomatis** saat backend dijalankan (`CREATE TABLE IF NOT EXISTS` dan `CREATE ... INDEX IF NOT EXISTS` sesuai DDL di `data_model.md`).
- **Gunakan `Decimal`** di backend saat menghitung `total = harga_satuan × koefisien`, lalu kembalikan sebagai angka JSON bersih (contoh: `300000`, bukan `300000.00000000004`).
- **Lakukan `trim()`** pada `kode_rekening`, `uraian_rekening`, dan `item_belanja` sebelum validasi maupun pengecekan duplikat.
- **Tangani duplikat dengan 2 lapis:** cek sebelum `INSERT`/`UPDATE` (agar bisa menyertakan info apakah baris lama berstatus `aktif` atau `nonaktif` di pesan `409`), **dan** tangkap `sqlite3.IntegrityError` sebagai `409 Conflict`.
- **Saat mode Edit (`PUT`)**, kecualikan baris itu sendiri (`WHERE id != ?`) ketika memeriksa duplikat.
- **Aktifkan CORS** untuk `http://localhost:5173` dan `http://127.0.0.1:5173`.
- **Urutkan hasil query** selalu dengan `ORDER BY kode_rekening ASC, item_belanja ASC`.
- **Tulis seluruh pesan UI, validasi, dan error API** dalam Bahasa Indonesia yang jelas.

### Jangan Lakukan (*Don't*)
- Jangan menambahkan Login, Autentikasi, User/Role Management, Import/Export CSV/Excel, Dashboard/Grafik, Grand Total, atau Hierarki rekening induk-anak.
- Jangan menyediakan endpoint atau tombol **Hard Delete** (`DELETE` permanen). Penghapusan hanya melalui `/nonaktifkan`.
- Jangan menyimpan kolom `total` sebagai kolom fisik di database SQLite.
- Jangan menerima `status` atau `total` sebagai input dari form pada `POST`/`PUT`.
- Jangan memakai `float` biner mentah di Python untuk perhitungan nilai uang/total.
- Jangan membiarkan data `Nonaktif` muncul secara default saat halaman pertama kali dibuka (default filter harus `aktif`).
- Jangan *hardcode* URL backend di banyak file frontend; pusatkan di `src/api/rekeningApi.js` menggunakan variabel lingkungan `VITE_API_BASE_URL` (dengan fallback `http://127.0.0.1:8000/api/v1`).

---

## 3. Tahapan Implementasi (Urutan Eksekusi)

Kerjakan berurutan dari Tahap 0 sampai Tahap 4. Uji setiap tahap sebelum lanjut ke tahap berikutnya.

### Tahap 0: Persiapan Lingkungan (Windows)
- Pastikan **Python 3.10+** dan **Node.js 18+** (LTS) terinstal.
- Siapkan folder `backend/` dengan *virtual environment* (`python -m venv .venv`) dan folder `frontend/` menggunakan Vite (`React`).
- Tambahkan `.gitignore` dasar agar `.venv/`, `node_modules/`, `backend/app.db`, dan `.env` tidak ikut tersimpan ke repositori (jika memakai Git).

### Tahap 1: Implementasi Backend & Database (`FastAPI + SQLite`)
1. **Database (`database.py`):**
   - Implementasikan koneksi SQLite ke `backend/app.db` (gunakan `sqlite3.Row` agar baris mudah dikonversi ke `dict`).
   - Jalankan DDL dan index persis sesuai [data_model.md](./data_model.md#6-referensi-skema-sql-sqlite-ddl) saat aplikasi startup.
2. **Skema & Validasi (`schemas.py`):**
   - Terapkan normalisasi `trim()` dan validasi semua field sesuai [API_spec.md](./API_spec.md#44-tambah-data-baru):
     - `kode_rekening`: panjang 1–50, hanya `0-9` dan `.`, tidak diawali/diakhiri `.`, tidak ada `..`.
     - `uraian_rekening` & `item_belanja`: panjang 1–255, tidak kosong.
     - `harga_satuan`: `integer >= 0` (tolak angka desimal/string non-angka).
     - `koefisien`: `number > 0` (mendukung desimal).
   - Gunakan `Decimal` untuk helper hitung `total`.
   - Bentuk skema respons sesuai `RekeningBelanjaResponse` di `API_spec.md`.
3. **Layanan Data (`service.py`) & Endpoint (`routes.py`):**
   - Gunakan **parameterized query (`?`)** untuk semua query SQLite (termasuk pencarian `LIKE`) guna mencegah bug karakter khusus maupun SQL injection.
   - Implementasikan 7 endpoint di bawah prefix `/api/v1`:
     - `GET /health`
     - `GET /rekening-belanja` (`search`, `status` default `aktif`, sort `kode_rekening ASC, item_belanja ASC`)
     - `GET /rekening-belanja/{id}`
     - `POST /rekening-belanja` (`201 Created`, status default `'aktif'`)
     - `PUT /rekening-belanja/{id}` (`200 OK`, tanpa ubah `status`, perbarui `updated_at`)
     - `PATCH /rekening-belanja/{id}/nonaktifkan` (`200 OK`, idempotent, perbarui `updated_at`)
     - `PATCH /rekening-belanja/{id}/aktifkan` (`200 OK`, idempotent, perbarui `updated_at`)
   - Pastikan pemetaan error tepat: `404` (ID tidak ada), `409` (duplikat `kode_rekening + item_belanja`), `422` (validasi gagal), `500` (error tak terduga dengan pesan generik aman).
4. **Entry Point (`main.py`):**
   - Daftarkan router `/api/v1`, konfigurasi `CORSMiddleware`, dan jalankan inisialisasi DB pada *lifespan*/startup.
5. **Verifikasi Tahap 1 (Sebelum Lanjut ke Frontend):**
   - Jalankan server backend dan buka Swagger UI di `http://127.0.0.1:8000/docs`.
   - Uji manual: `POST` data valid → `POST` duplikat (harus `409`) → `POST` kode rekening salah (harus `422`) → `GET` filter/search → `PUT` edit → `PATCH /nonaktifkan` → `POST` ulang kombinasi yang sudah nonaktif (harus `409` dengan hint) → `PATCH /aktifkan`.

### Tahap 2: Setup Frontend & Design System (`React + Vite + Tailwind CSS`)
1. Konfigurasi Tailwind CSS dan definisikan token warna + font `Instrument Sans` sesuai [UI_spec.md](./UI_spec.md#2-design-tokens-tailwind-css).
2. Buat `src/utils/format.js`:
   - Formatter Rupiah (`Rp 55.000`, tanpa desimal kecuali hasil perkalian koefisien desimal menghasilkan pecahan yang perlu ditangani secara konsisten).
   - Formatter `koefisien` (contoh: `10`, `2,5` tanpa nol berlebih).
   - Parser pesan error API: pisahkan error per field (`422`), error banner (`409`), dan error umum (`404`/`500`/koneksi putus).
3. Buat `src/api/rekeningApi.js` untuk membungkus seluruh pemanggilan ke endpoint `/api/v1/rekening-belanja`.
4. Pasang library ikon outline ringan (disarankan `lucide-react`) agar gaya ikon selaras dengan `UI_spec.md`.

### Tahap 3: Implementasi Antarmuka CRUD (1 Halaman)
1. **Kerangka Utama (`App.jsx` & `Header.jsx`):**
   - Latar halaman `#eef2f8`, container `max-w-6xl mx-auto px-4 sm:px-6`.
   - Header *sticky* putih + tombol **`+ Tambah Data`** + **garis aksen 4 warna (`4px`)**.
   - Eyebrow dengan garis kuning (`#fdc401`), judul halaman, dan badge/teks `{count} data`.
2. **Toolbar & Tabel (`Toolbar.jsx` & `RekeningTable.jsx`):**
   - Kotak pencarian dengan *debounce* ~250–300 ms dan tombol clear (`×`).
   - Filter Status (`Aktif` default, `Nonaktif`, `Semua`) yang bekerja bersamaan dengan pencarian.
   - Tabel di dalam kartu putih (`rounded-2xl shadow-sm`) dengan `overflow-x-auto`, kolom dan perataan sesuai `UI_spec.md` (`font-mono` untuk `Kode Rekening`, `tabular-nums` untuk angka).
   - Terapkan seluruh state dari [UI_spec.md](./UI_spec.md#5-matriks-state-ui): *skeleton loading*, *empty state* awal, *empty state* hasil pencarian (dengan tombol **Reset Pencarian**), dan banner error koneksi (dengan tombol **Coba Lagi**).
3. **Modal Tambah / Edit (`FormModal.jsx`):**
   - Validasi dasar di klien (untuk umpan balik cepat) **tetap** mengandalkan validasi backend sebagai penentu akhir.
   - Tampilkan pratinjau **`Perkiraan Total`** secara *real-time* di dalam callout biru lembut bergaris kiri kuning (`#fdc401`).
   - Tampilkan error `422` tepat di bawah field terkait dan error `409` di banner atas form.
   - Nonaktifkan tombol **`Simpan`** selama request berjalan (*submitting state*).
   - Dukung penutupan modal dengan tombol `Esc` (jika tidak sedang *submitting*).
4. **Modal Konfirmasi & Toast (`ConfirmModal.jsx` & `Toast.jsx`):**
   - Klik **`Nonaktifkan`** selalu membuka modal konfirmasi dengan ringkasan `Kode Rekening` + `Item Belanja`.
   - Klik **`Aktifkan`** boleh langsung memanggil API lalu menampilkan toast sukses (atau konfirmasi ringan).
   - Segarkan ulang daftar data dari server setelah setiap operasi tambah, edit, nonaktifkan, atau aktifkan agar tampilan selalu sinkron dengan database.

### Tahap 4: Menjalankan Secara Lokal di Windows
Buka **2 terminal terpisah** di folder proyek:

1. **Terminal 1 — Backend:**
   - Aktifkan virtual environment `backend/.venv`.
   - Jalankan Uvicorn: `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`.
   - Cek `http://127.0.0.1:8000/api/v1/health` (harus mengembalikan `{"status": "ok"}`).
2. **Terminal 2 — Frontend:**
   - Jalankan Vite di folder `frontend/`: `npm run dev`.
   - Buka alamat yang ditampilkan di browser Chrome/Edge (umumnya `http://localhost:5173`).

> **Tips Testing Lokal:** Untuk mengosongkan seluruh data testing dan mulai dari awal, hentikan backend lalu hapus file `backend/app.db`. Saat backend dijalankan kembali, database kosong dengan skema dan index yang benar akan dibuat ulang otomatis.

---

## 4. Checklist Verifikasi Akhir (*Definition of Done*)

Implementasi dianggap selesai dan siap direview Product Owner jika seluruh poin berikut lulus uji:

### Fungsional & Aturan Bisnis (Selaras `PRD.md`)
- [ ] Halaman langsung terbuka ke daftar data `Aktif` tanpa login.
- [ ] Tambah data valid berhasil tersimpan sebagai `Aktif`, `Total` terhitung otomatis, dan data **tetap ada** setelah browser di-refresh maupun backend di-restart.
- [ ] Input tidak valid (field kosong, `kode_rekening` mengandung huruf/spasi/titik ganda/titik di awal-akhir, `harga_satuan` negatif/desimal, `koefisien <= 0`) ditolak dengan pesan Bahasa Indonesia yang jelas.
- [ ] Dua baris dengan `Kode Rekening` sama **bisa disimpan** selama `Item Belanja` berbeda.
- [ ] Kombinasi `Kode Rekening + Item Belanja` yang sama (termasuk beda huruf besar/kecil atau spasi pinggir) **ditolak (`409`)**, baik terhadap data `Aktif` maupun `Nonaktif`.
- [ ] Edit data berhasil untuk semua field termasuk `Kode Rekening` dan `Item Belanja`; `Total` ikut terhitung ulang; edit ditolak jika hasilnya bentrok dengan baris lain.
- [ ] Klik **Nonaktifkan** menampilkan dialog konfirmasi; setelah dikonfirmasi, status menjadi `Nonaktif` dan hilang dari filter `Aktif`, namun muncul di filter `Nonaktif` dan `Semua`.
- [ ] Klik **Aktifkan** pada data `Nonaktif` mengembalikan status ke `Aktif`.
- [ ] Pencarian bekerja pada `Kode Rekening`, `Uraian Rekening`, dan `Item Belanja`, serta bisa dikombinasikan dengan filter Status.
- [ ] Urutan default tabel konsisten: `kode_rekening ASC`, lalu `item_belanja ASC`.

### Visual & Kualitas Dasar (Selaras `UI_spec.md`)
- [ ] Warna utama (`#162d6a`), latar admin (`#eef2f8`), font `Instrument Sans`, garis aksen 4 warna di bawah header, dan callout pratinjau `Total` bergaris kiri kuning (`#fdc401`) sudah diterapkan.
- [ ] `Kode Rekening` memakai `font-mono` dan angka (`Harga Satuan`, `Koefisien`, `Total`) rata kanan dengan `tabular-nums`.
- [ ] Tidak ada error di Console browser maupun traceback tidak tertangani di terminal backend selama seluruh alur diuji.
- [ ] Tampilan rapi pada layar laptop/desktop (`>= 1024px`) dan tabel bisa digeser horizontal pada layar yang lebih sempit.
