# Tasks & Rencana Issue GitHub

**Versi:** 1.0  
**Tujuan:** Urutan pengerjaan bertahap dari awal hingga akhir. Setiap task dirancang seukuran **1 GitHub Issue = 1 Pull Request (PR)** agar mudah dieksekusi dan di-*code review* secara bertahap oleh Product Owner.

**Dokumen Acuan:** [PRD.md](./PRD.md) · [data_model.md](./data_model.md) · [API_spec.md](./API_spec.md) · [UI_spec.md](./UI_spec.md) · [implementation_guide.md](./implementation_guide.md)

---

## Ringkasan Urutan & Ketergantungan

```mermaid
flowchart TD
    T01["T-01: Setup Proyek"] --> T02["T-02: DB SQLite & Health"]
    T02 --> T03["T-03: Validasi & Kalkulasi Total"]
    T03 --> T04["T-04: GET List & Detail"]
    T03 --> T05["T-05: POST & PUT"]
    T03 --> T06["T-06: PATCH Nonaktifkan & Aktifkan"]
    T04 --> T07["T-07: Setup Tailwind & Tokens"]
    T05 --> T07
    T06 --> T07
    T07 --> T08["T-08: API Client & Error Helper"]
    T08 --> T09["T-09: Header & Toolbar"]
    T09 --> T10["T-10: Tabel Data & State UI"]
    T10 --> T11["T-11: Modal Form Tambah/Edit"]
    T11 --> T12["T-12: Konfirmasi Nonaktifkan & Toast"]
    T12 --> T13["T-13: Uji E2E & README Lokal"]
```

| ID | Judul Issue (Ringkas) | Label Saran | Depends On | Milestone |
| :---: | :--- | :--- | :---: | :--- |
| `T-01` | Setup struktur proyek & lingkungan lokal | `setup` | — | M1: Fondasi |
| `T-02` | Inisialisasi database SQLite, skema & endpoint health | `backend`, `database` | `T-01` | M2: Backend API |
| `T-03` | Skema Pydantic, validasi input & helper `total` (`Decimal`) | `backend` | `T-02` | M2: Backend API |
| `T-04` | Endpoint `GET` daftar (search, filter, sort) & detail | `backend` | `T-03` | M2: Backend API |
| `T-05` | Endpoint `POST` tambah & `PUT` edit (+ cek duplikat `409`) | `backend` | `T-03` | M2: Backend API |
| `T-06` | Endpoint `PATCH` nonaktifkan & aktifkan kembali | `backend` | `T-03` | M2: Backend API |
| `T-07` | Setup Tailwind CSS, design tokens & helper format | `frontend`, `ui` | `T-04`–`T-06` | M3: Frontend UI |
| `T-08` | API client frontend & pemetaan error Bahasa Indonesia | `frontend` | `T-07` | M3: Frontend UI |
| `T-09` | Komponen Header sticky (4-color bar) & Toolbar filter/cari | `frontend`, `ui` | `T-08` | M3: Frontend UI |
| `T-10` | Komponen Tabel data & seluruh state UI | `frontend`, `ui` | `T-09` | M3: Frontend UI |
| `T-11` | Modal form Tambah/Edit + live preview `Total` | `frontend`, `ui` | `T-10` | M3: Frontend UI |
| `T-12` | Modal konfirmasi Nonaktifkan, aksi Aktifkan & Toast | `frontend`, `ui` | `T-11` | M3: Frontend UI |
| `T-13` | Pengujian E2E, audit checklist PRD & panduan lokal (`README.md`) | `testing`, `docs` | `T-12` | M4: Verifikasi |

> **Tips Code Review di GitHub:**  
> Berhenti sejenak untuk review menyeluruh pada 3 titik checkpoint: setelah **`T-06`** (uji seluruh API di `/docs`), setelah **`T-10`** (cek tampilan visual & filter/search), dan pada **`T-13`** (uji penuh seluruh *acceptance criteria* `PRD.md`).

---

## Detail Tasks (Siap Disalin ke GitHub Issues)

---

### `T-01` — Setup struktur proyek & lingkungan lokal
- **Label:** `setup`
- **Depends on:** —
- **Referensi:** [implementation_guide.md](./implementation_guide.md#1-struktur-folder-yang-disarankan)
- **Deskripsi:** Menyiapkan kerangka folder `backend/` (Python + FastAPI) dan `frontend/` (React + Vite) agar siap dipakai pada task berikutnya.
- **Cakupan:**
  - Buat folder `backend/app/`, `backend/requirements.txt` (`fastapi`, `uvicorn`, `pydantic`), dan virtual environment `.venv`.
  - Inisialisasi project React + Vite di `frontend/` dan siapkan `.env.example` (`VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1`).
  - Tambahkan `.gitignore` untuk mengabaikan `.venv/`, `node_modules/`, `backend/app.db`, dan `.env`.
- **Acceptance / Review Checklist:**
  - [ ] Struktur folder sesuai `implementation_guide.md`.
  - [ ] Tidak ada file environment lokal (`.venv`, `node_modules`, `.env`, `*.db`) yang ikut ter-track Git.
  - [ ] Dependency backend dan frontend dapat terinstal tanpa error di Windows.

---

### `T-02` — Inisialisasi database SQLite, skema & endpoint health
- **Label:** `backend`, `database`
- **Depends on:** `T-01`
- **Referensi:** [data_model.md](./data_model.md#6-referensi-skema-sql-sqlite-ddl), [API_spec.md](./API_spec.md#41-cek-status-server)
- **Deskripsi:** Membangun koneksi SQLite lokal, eksekusi DDL otomatis saat startup, konfigurasi CORS dasar, dan endpoint `GET /api/v1/health`.
- **Cakupan:**
  - Buat `backend/app/database.py` (koneksi `sqlite3` ke `backend/app.db`, `row_factory = sqlite3.Row`, fungsi inisialisasi tabel `rekening_belanja` + constraint `CHECK` + index `uq_rekening_belanja_kode_item` & `idx_rekening_belanja_status`).
  - Buat `backend/app/main.py` dengan startup/lifespan init DB, `CORSMiddleware` untuk `http://localhost:5173` dan `http://127.0.0.1:5173`.
  - Tambahkan endpoint `GET /api/v1/health` mengembalikan `{"status": "ok"}`.
- **Acceptance / Review Checklist:**
  - [ ] Saat server dijalankan, `backend/app.db` terbuat otomatis berisi tabel `rekening_belanja` dan 2 index sesuai `data_model.md`.
  - [ ] **Tidak ada kolom fisik `total`** di tabel `rekening_belanja`.
  - [ ] `GET http://127.0.0.1:8000/api/v1/health` mengembalikan `200 OK` dengan `{"status": "ok"}`.
  - [ ] Restart server tidak menghapus atau menggandakan skema/data.

---

### `T-03` — Skema Pydantic, validasi input & helper `total` (`Decimal`)
- **Label:** `backend`
- **Depends on:** `T-02`
- **Referensi:** [PRD.md](./PRD.md#6-business-rules), [data_model.md](./data_model.md#2-daftar-kolom--spesifikasi-tipe-data), [API_spec.md](./API_spec.md#44-tambah-data-baru)
- **Deskripsi:** Mendefinisikan kontrak input/output API dan seluruh aturan validasi bisnis dalam `backend/app/schemas.py`.
- **Cakupan:**
  - Skema request (`RekeningBelanjaCreate` / `RekeningBelanjaUpdate`) tanpa field `status` dan `total`.
  - Normalisasi `trim()` untuk `kode_rekening`, `uraian_rekening`, dan `item_belanja`.
  - Validasi `kode_rekening` (panjang 1–50, hanya `0-9` dan `.`, tidak diawali/diakhiri `.`, tidak ada `..`).
  - Validasi `uraian_rekening` & `item_belanja` (panjang 1–255, wajib tidak kosong).
  - Validasi `harga_satuan` (`integer >= 0`, tolak desimal/negatif) dan `koefisien` (`number > 0`).
  - Helper perhitungan `total = harga_satuan × koefisien` memakai `Decimal` (hasil angka JSON bersih tanpa galat *floating-point*).
  - Skema respons `RekeningBelanjaResponse` dan `RekeningBelanjaListResponse` (`{ data, count }`).
- **Acceptance / Review Checklist:**
  - [ ] Pesan validasi jelas dalam Bahasa Indonesia.
  - [ ] `harga_satuan: 120000` dan `koefisien: 2.5` menghasilkan `total: 300000` (bukan error *float*).
  - [ ] `kode_rekening` seperti `.5.1`, `5.1.`, `5..1`, `5.1a`, atau spasi di tengah ditolak.
  - [ ] `status` dan `total` tidak diterima sebagai field input.

---

### `T-04` — Endpoint `GET` daftar (search, filter, sort) & detail
- **Label:** `backend`
- **Depends on:** `T-03`
- **Referensi:** [API_spec.md](./API_spec.md#42-ambil-daftar-data), [API_spec.md](./API_spec.md#43-ambil-detail-data)
- **Deskripsi:** Mengimplementasikan pengambilan daftar data dengan filter status, pencarian teks, pengurutan default, dan detail per ID.
- **Cakupan:**
  - `GET /api/v1/rekening-belanja` dengan query params `search` (opsional, default `""`) dan `status` (`aktif` | `nonaktif` | `semua`, default `aktif`).
  - Pencarian *case-insensitive* pada `kode_rekening`, `uraian_rekening`, dan `item_belanja` memakai *parameterized query* (`?`).
  - Pengurutan wajib `ORDER BY kode_rekening ASC, item_belanja ASC`.
  - Sertakan `total` hasil hitungan dan `count`.
  - `GET /api/v1/rekening-belanja/{id}` mengembalikan `404` dengan pesan Bahasa Indonesia jika tidak ditemukan.
- **Acceptance / Review Checklist:**
  - [ ] Request tanpa parameter hanya mengembalikan data berstatus `aktif`.
  - [ ] `status` selain `aktif`, `nonaktif`, atau `semua` mengembalikan `422`.
  - [ ] `search` dan `status` bisa dikombinasikan dan aman terhadap karakter khusus (mis. `%`, `'`).
  - [ ] Data kosong mengembalikan `{"data": [], "count": 0}`.
  - [ ] `GET /{id}` yang tidak ada mengembalikan `404`.

---

### `T-05` — Endpoint `POST` tambah & `PUT` edit (+ cek duplikat `409`)
- **Label:** `backend`
- **Depends on:** `T-03`
- **Referensi:** [API_spec.md](./API_spec.md#44-tambah-data-baru), [API_spec.md](./API_spec.md#45-ubah-data)
- **Deskripsi:** Mengimplementasikan tambah data baru dan edit data lengkap dengan pencegahan duplikasi 2 lapis.
- **Cakupan:**
  - `POST /api/v1/rekening-belanja`: status otomatis `'aktif'`, isi `created_at` & `updated_at` (ISO-8601 UTC), return `201 Created`.
  - `PUT /api/v1/rekening-belanja/{id}`: ubah 5 field utama tanpa mengubah `status`, perbarui `updated_at`, return `200 OK` (atau `404` bila ID tidak ada).
  - Cek duplikasi kombinasi `kode_rekening + item_belanja` (*case-insensitive*, *trimmed*) terhadap **seluruh data** (`aktif` dan `nonaktif`); pada `PUT` kecualikan baris sendiri (`id != target_id`).
  - Jika duplikat, kembalikan `409 Conflict` dengan pesan Bahasa Indonesia (sebutkan status `nonaktif` + saran mengaktifkan kembali bila baris lama di arsip).
  - Tangkap juga `sqlite3.IntegrityError` sebagai `409 Conflict`.
- **Acceptance / Review Checklist:**
  - [ ] Kode rekening sama dengan `item_belanja` berbeda berhasil disimpan (`201`).
  - [ ] Kombinasi duplikat (termasuk beda huruf besar/kecil atau spasi awal/akhir) ditolak `409` baik terhadap data `aktif` maupun `nonaktif`.
  - [ ] Edit tanpa mengganti `kode_rekening` & `item_belanja` (misal hanya mengubah harga) tidak dianggap duplikat.
  - [ ] Edit tidak mengubah nilai `status` yang sedang berlaku.

---

### `T-06` — Endpoint `PATCH` nonaktifkan & aktifkan kembali
- **Label:** `backend`
- **Depends on:** `T-03`
- **Referensi:** [API_spec.md](./API_spec.md#46-nonaktifkan-data-soft-delete), [API_spec.md](./API_spec.md#47-aktifkan-kembali-data)
- **Deskripsi:** Mengimplementasikan mekanisme *soft delete* dan pemulihan status tanpa menyediakan hard delete.
- **Cakupan:**
  - `PATCH /api/v1/rekening-belanja/{id}/nonaktifkan`: ubah `status` ke `'nonaktif'` dan perbarui `updated_at` (idempotent bila sudah `nonaktif`).
  - `PATCH /api/v1/rekening-belanja/{id}/aktifkan`: ubah `status` ke `'aktif'` dan perbarui `updated_at` (idempotent bila sudah `aktif`).
  - Pastikan tidak ada endpoint `DELETE` permanen.
  - Kembalikan `404` jika ID tidak ditemukan.
- **Acceptance / Review Checklist *(Checkpoint Backend)*:**
  - [ ] Seluruh 7 endpoint di Swagger UI (`http://127.0.0.1:8000/docs`) berhasil diuji dari awal hingga akhir.
  - [ ] Memanggil `/nonaktifkan` 2 kali berturut-turut tetap mengembalikan `200 OK` tanpa error.
  - [ ] Tidak ada endpoint hard `DELETE`.
  - [ ] Penanganan error tak terduga mengembalikan `500` dengan pesan Bahasa Indonesia yang aman.

---

### `T-07` — Setup Tailwind CSS, design tokens & helper format
- **Label:** `frontend`, `ui`
- **Depends on:** `T-04`, `T-05`, `T-06`
- **Referensi:** [UI_spec.md](./UI_spec.md#2-design-tokens-tailwind-css)
- **Deskripsi:** Memasang Tailwind CSS, icon library outline (`lucide-react`), font `Instrument Sans`, design tokens gaya `dpiindonesia.id`, dan fungsi utilitas format.
- **Cakupan:**
  - Konfigurasi Tailwind CSS dan seluruh token warna/font di `frontend/src/index.css`.
  - Muat font `Instrument Sans` (bobot `400`, `500`, `600`, `700`).
  - Buat `frontend/src/utils/format.js` berisi helper format Rupiah (`Rp 55.000`), format `koefisien` (`10`, `2,5`), dan helper hitung pratinjau `total` di form.
- **Acceptance / Review Checklist:**
  - [ ] Warna brand (`#162d6a`, `#0e1c42`, `#aaccec`, `#e1edf8`, `#fdc401`, `#ae2424`, `#15803d`, `#eef2f8`) terdefinisi konsisten sesuai `UI_spec.md`.
  - [ ] Font `Instrument Sans` aktif di browser (bukan fallback default).
  - [ ] Helper format Rupiah dan koefisien menangani nilai `0`, bilangan bulat, dan desimal dengan benar.

---

### `T-08` — API client frontend & pemetaan error Bahasa Indonesia
- **Label:** `frontend`
- **Depends on:** `T-07`
- **Referensi:** [API_spec.md](./API_spec.md#5-standar-respons-error), [implementation_guide.md](./implementation_guide.md#2-guardrails-penting-wajib-diikuti-implementor)
- **Deskripsi:** Membuat modul pemanggilan HTTP terpusat di `frontend/src/api/rekeningApi.js` dan parser pesan error.
- **Cakupan:**
  - Gunakan `import.meta.env.VITE_API_BASE_URL` dengan fallback `http://127.0.0.1:8000/api/v1`.
  - Sediakan fungsi: `getRekeningList({ search, status })`, `getRekeningById(id)`, `createRekening(payload)`, `updateRekening(id, payload)`, `nonaktifkanRekening(id)`, `aktifkanRekening(id)`.
  - Petakan respons error API (`422` → error per field + pesan umum, `409` → pesan konflik duplikat, `404`/`500`/network error → pesan Bahasa Indonesia ramah pengguna).
- **Acceptance / Review Checklist:**
  - [ ] Tidak ada URL backend yang di-*hardcode* di luar `rekeningApi.js`.
  - [ ] Jika backend mati, fungsi mengembalikan error Bahasa Indonesia yang mudah dipahami (bukan *unhandled promise rejection*).

---

### `T-09` — Komponen Header sticky (4-color bar) & Toolbar filter/cari
- **Label:** `frontend`, `ui`
- **Depends on:** `T-08`
- **Referensi:** [UI_spec.md](./UI_spec.md#3-tata-letak-halaman-utama-1-halaman)
- **Deskripsi:** Membangun kerangka halaman utama, header *sticky* dengan ciri khas garis aksen 4 warna, judul seksi (*eyebrow dash* kuning), serta toolbar pencarian dan filter status.
- **Cakupan:**
  - `Header.jsx`: `sticky top-0`, ikon kotak lembut `#e1edf8`, judul `Manajemen Kode Rekening Belanja`, tombol **`+ Tambah Data`**, dan garis aksen `4px` (4 segmen `#162d6a`, `#aaccec`, `#fdc401`, `#ae2424`).
  - `App.jsx`: latar `#eef2f8`, container `max-w-6xl`, eyebrow `MASTER DATA BELANJA` dengan garis `#fdc401`, dan tampilan jumlah `{count} data`.
  - `Toolbar.jsx`: input pencarian (*debounce* 250–300 ms + tombol clear `×`) dan filter Status (`Aktif` [default], `Nonaktif`, `Semua`).
- **Acceptance / Review Checklist:**
  - [ ] Tampilan visual selaras dengan palet dan proporsi `UI_spec.md`.
  - [ ] Default filter saat halaman dibuka adalah **`Aktif`**.
  - [ ] Mengetik cepat di kolom pencarian tidak memicu spam request ke backend (debounce bekerja).

---

### `T-10` — Komponen Tabel data & seluruh state UI
- **Label:** `frontend`, `ui`
- **Depends on:** `T-09`
- **Referensi:** [UI_spec.md](./UI_spec.md#3-tata-letak-halaman-utama-1-halaman), [UI_spec.md](./UI_spec.md#5-matriks-state-ui)
- **Deskripsi:** Menampilkan tabel daftar rekening belanja lengkap dengan format angka, badge status, aksi baris, serta seluruh state UI.
- **Cakupan:**
  - `RekeningTable.jsx`: dibungkus kartu putih `rounded-2xl shadow-sm` dan `overflow-x-auto`.
  - Kolom sesuai urutan `UI_spec.md`: `Kode Rekening` (`font-mono`), `Uraian Rekening`, `Item Belanja`, `Harga Satuan` (rata kanan, `tabular-nums`, Rupiah), `Koefisien` (rata kanan, `tabular-nums`), `Total` (rata kanan, bold, `tabular-nums`), `Status` (badge pill `Aktif`/`Nonaktif`), `Aksi` (`Edit`, `Nonaktifkan`/`Aktifkan`).
  - Baris `Nonaktif` memiliki warna teks lebih lembut (`#4b5563`).
  - State: *skeleton loading*, *empty state* awal (+ tombol `Tambah Data`), *empty state* pencarian/filter (+ tombol `Reset Pencarian`), dan error koneksi (+ tombol `Coba Lagi`).
- **Acceptance / Review Checklist *(Checkpoint Visual UI)*:**
  - [ ] Angka Rupiah, Koefisien, dan Total rata kanan serta sejajar vertikal (`tabular-nums`).
  - [ ] Tabel tidak merusak layout halaman di layar laptop kecil (bisa di-scroll horizontal dengan rapi).
  - [ ] Seluruh state (*loading*, kosong awal, kosong hasil cari, error backend mati) tampil dengan baik.

---

### `T-11` — Modal form Tambah/Edit + live preview `Total`
- **Label:** `frontend`, `ui`
- **Depends on:** `T-10`
- **Referensi:** [UI_spec.md](./UI_spec.md#41-modal-form-tambah--edit-data), [PRD.md](./PRD.md#7-user-workflow)
- **Deskripsi:** Membuat modal bersama untuk Tambah Data dan Edit Data dengan pratinjau `Total` otomatis dan penanganan error lengkap.
- **Cakupan:**
  - `FormModal.jsx`: garis aksen atas (`#162d6a` untuk Tambah, `#fdc401` untuk Edit), 5 field wajib sesuai urutan `UI_spec.md`.
  - Kotak **Perkiraan Total** real-time (`bg-[#e1edf8]/60 border-l-4 border-[#fdc401]`) yang langsung berubah saat `Harga Satuan` atau `Koefisien` diubah.
  - Validasi dasar klien + pemetaan error `422` tepat di bawah masing-masing field (border `#ae2424`) + banner error `409` di atas form.
  - State *submitting* (`Simpan` disabled + label `"Menyimpan..."`), auto-fokus ke input `Kode Rekening`, dan dukung tutup dengan tombol `Esc`.
  - Segarkan daftar dari server setelah simpan berhasil.
- **Acceptance / Review Checklist:**
  - [ ] Tambah data baru langsung muncul di tabel dan tetap ada setelah refresh browser.
  - [ ] Edit data mengisi seluruh field dengan benar dan menyimpan perubahan tanpa mengubah `status`.
  - [ ] Error `409` duplikasi (termasuk terhadap data `nonaktif`) tampil jelas di dalam modal tanpa menutup form / menghilangkan ketikan user.
  - [ ] Tidak mungkin terjadi *double-submit* saat tombol diklik cepat.

---

### `T-12` — Modal konfirmasi Nonaktifkan, aksi Aktifkan & Toast
- **Label:** `frontend`, `ui`
- **Depends on:** `T-11`
- **Referensi:** [UI_spec.md](./UI_spec.md#42-modal-konfirmasi-nonaktifkan), [UI_spec.md](./UI_spec.md#44-toast-notifikasi)
- **Deskripsi:** Melengkapi siklus hidup data (*soft delete*, reaktivasi) beserta umpan balik notifikasi singkat di layar.
- **Cakupan:**
  - `ConfirmModal.jsx`: aksen atas `#ae2424`, menampilkan ringkasan `Kode Rekening` + `Item Belanja`, catatan bahwa data tidak dihapus permanen, tombol `Batal` dan `Ya, Nonaktifkan`.
  - Integrasi aksi `Aktifkan` untuk baris berstatus `Nonaktif` (melalui `PATCH /aktifkan`).
  - `Toast.jsx`: notifikasi sukses (`#15803d`) dan error (`#ae2424`) di pojok layar, hilang otomatis ±3,5 detik dan dapat ditutup manual.
  - Segarkan daftar dari server setelah status berubah.
- **Acceptance / Review Checklist:**
  - [ ] Klik `Nonaktifkan` memunculkan dialog konfirmasi; klik `Batal` tidak mengubah data.
  - [ ] Setelah dikonfirmasi, baris hilang dari filter `Aktif` dan muncul di filter `Nonaktif` & `Semua`.
  - [ ] Klik `Aktifkan` mengembalikan status ke `Aktif` dan menampilkan toast sukses.

---

### `T-13` — Pengujian E2E, audit checklist PRD & panduan lokal (`README.md`)
- **Label:** `testing`, `docs`
- **Depends on:** `T-12`
- **Referensi:** [PRD.md](./PRD.md#10-acceptance-criteria), [implementation_guide.md](./implementation_guide.md#4-checklist-verifikasi-akhir-definition-of-done)
- **Deskripsi:** Menjalankan pengujian menyeluruh dari awal hingga akhir di Windows serta menulis panduan singkat cara menjalankan aplikasi.
- **Cakupan:**
  - Jalankan seluruh checklist pada **Definition of Done** di `implementation_guide.md` (termasuk skenario restart backend untuk verifikasi persistensi SQLite).
  - Pastikan tidak ada error/warning penting di Console browser maupun traceback tidak tertangani di terminal backend.
  - Buat `README.md` ringkas berisi cara setup, cara menjalankan 2 terminal (backend & frontend) di Windows, URL Swagger `/docs`, dan cara reset `backend/app.db` untuk testing ulang.
- **Acceptance / Review Checklist *(Final Review)*:**
  - [ ] Semua poin *Acceptance Criteria* di `PRD.md` lulus uji.
  - [ ] Semua poin *Visual & Kualitas Dasar* di `implementation_guide.md` terpenuhi.
  - [ ] `README.md` cukup jelas untuk diikuti langsung di Windows tanpa bertanya ulang.
