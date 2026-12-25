# API Specification: Aplikasi Manajemen Kode Rekening & Item Belanja

**Versi:** 1.0  
**Referensi:** [PRD.md](./PRD.md) (v1.0) · [data_model.md](./data_model.md) (v1.0)  
**Framework:** Python + FastAPI (REST JSON API)

---

## 1. Konvensi Umum

- **Base URL (Lokal):** `http://127.0.0.1:8000`
- **Prefix API:** `/api/v1`
- **Format Data:** `application/json` (UTF-8)
- **Autentikasi:** Tidak ada (single user lokal untuk testing, sesuai PRD).
- **CORS:** Diizinkan untuk origin dev server Vite lokal (misal `http://localhost:5173` / `http://127.0.0.1:5173`).
- **Timestamp:** ISO-8601 UTC (contoh: `2026-12-25T09:48:10Z`).
- **Normalisasi Input:** Field teks (`kode_rekening`, `uraian_rekening`, `item_belanja`) wajib di-*trim* (hapus spasi awal/akhir) sebelum validasi dan penyimpanan.
- **Computed Field:** `total` (`harga_satuan × koefisien`) **selalu dihitung di backend** (disarankan memakai `Decimal` agar bebas galat *floating-point*) dan disertakan di setiap respons data, tidak diterima sebagai input.
- **Pesan Error:** Bahasa Indonesia yang jelas agar dapat langsung ditampilkan di antarmuka pengguna.

---

## 2. Daftar Endpoint

| Method | Endpoint | Fungsi | Mapping PRD | Status Sukses |
| :--- | :--- | :--- | :--- | :---: |
| `GET` | `/api/v1/health` | Cek status server API (opsional untuk testing lokal) | — | `200 OK` |
| `GET` | `/api/v1/rekening-belanja` | Ambil daftar data (pencarian, filter status, urutan default) | FR-01, FR-06, FR-07, FR-08 | `200 OK` |
| `GET` | `/api/v1/rekening-belanja/{id}` | Ambil detail 1 data berdasarkan `id` | FR-03, FR-08 | `200 OK` |
| `POST` | `/api/v1/rekening-belanja` | Tambah data baru (status otomatis `aktif`) | FR-02, FR-08 | `201 Created` |
| `PUT` | `/api/v1/rekening-belanja/{id}` | Ubah seluruh field data utama (selain `status`) | FR-03, FR-08 | `200 OK` |
| `PATCH` | `/api/v1/rekening-belanja/{id}/nonaktifkan` | Ubah `status` menjadi `nonaktif` (*soft delete*) | FR-04 | `200 OK` |
| `PATCH` | `/api/v1/rekening-belanja/{id}/aktifkan` | Ubah `status` kembali menjadi `aktif` | FR-05 | `200 OK` |

### Endpoint yang Sengaja Tidak Dibuat (Sesuai PRD *Out of Scope*)
- **`DELETE` permanen:** Tidak disediakan karena aplikasi hanya mendukung *soft delete* (`nonaktifkan`).
- **Login / Auth / User Management:** Tidak diperlukan untuk 1 pengguna lokal.
- **Import / Export CSV atau Excel:** Di luar cakupan versi 1.0.
- **Dashboard / Grand Total / Audit Log:** Di luar cakupan versi 1.0.

---

## 3. Struktur Objek Respons (`RekeningBelanjaResponse`)

Seluruh endpoint yang mengembalikan data baris menggunakan format yang konsisten:

```json
{
  "id": 1,
  "kode_rekening": "5.1.02.01.01.0024",
  "uraian_rekening": "Belanja Alat Tulis Kantor",
  "item_belanja": "Kertas HVS A4 80 gsm",
  "harga_satuan": 55000,
  "koefisien": 10,
  "total": 550000,
  "status": "aktif",
  "created_at": "2026-12-25T09:48:10Z",
  "updated_at": "2026-12-25T09:48:10Z"
}
```

---

## 4. Detail Setiap Endpoint

### 4.1 Cek Status Server
- **`GET /api/v1/health`**
- **Tujuan:** Memastikan backend FastAPI berjalan normal.
- **Response `200 OK`:**
```json
{
  "status": "ok"
}
```

---

### 4.2 Ambil Daftar Data
- **`GET /api/v1/rekening-belanja`**
- **Tujuan:** Menampilkan daftar di tabel utama dengan dukungan pencarian dan filter status.
- **Query Parameters:**

| Parameter | Tipe | Wajib | Default | Keterangan |
| :--- | :--- | :---: | :--- | :--- |
| `search` | `string` | Tidak | `""` | Mencari kecocokan teks (*case-insensitive*, partial match) pada `kode_rekening`, `uraian_rekening`, atau `item_belanja`. |
| `status` | `string` | Tidak | `"aktif"` | Nilai valid: `aktif`, `nonaktif`, `semua`. Nilai di luar daftar ini mengembalikan `422`. |

- **Urutan Default:** `kode_rekening ASC`, lalu `item_belanja ASC` (sesuai Business Rule #8).
- **Contoh Request:**
  `GET /api/v1/rekening-belanja?status=aktif&search=kertas`
- **Response `200 OK`:**
```json
{
  "data": [
    {
      "id": 1,
      "kode_rekening": "5.1.02.01.01.0024",
      "uraian_rekening": "Belanja Alat Tulis Kantor",
      "item_belanja": "Kertas HVS A4 80 gsm",
      "harga_satuan": 55000,
      "koefisien": 10,
      "total": 550000,
      "status": "aktif",
      "created_at": "2026-12-25T09:48:10Z",
      "updated_at": "2026-12-25T09:48:10Z"
    }
  ],
  "count": 1
}
```
*(Jika tidak ada data yang cocok, mengembalikan `data: []` dan `count: 0`.)*

---

### 4.3 Ambil Detail Data
- **`GET /api/v1/rekening-belanja/{id}`**
- **Path Parameter:** `id` (`integer`, wajib).
- **Response `200 OK`:** Satu objek `RekeningBelanjaResponse`.
- **Error:** `404 Not Found` jika `id` tidak ditemukan.

---

### 4.4 Tambah Data Baru
- **`POST /api/v1/rekening-belanja`**
- **Request Body:**

| Field | Tipe | Wajib | Aturan Validasi |
| :--- | :--- | :---: | :--- |
| `kode_rekening` | `string` | Ya | Setelah *trim*: panjang 1–50; hanya karakter `0-9` dan `.`; tidak diawali/diakhiri `.`; tidak ada `..`. |
| `uraian_rekening` | `string` | Ya | Setelah *trim*: panjang 1–255; tidak boleh kosong. |
| `item_belanja` | `string` | Ya | Setelah *trim*: panjang 1–255; tidak boleh kosong. |
| `harga_satuan` | `integer` | Ya | Bilangan bulat Rupiah, nilai `>= 0`. |
| `koefisien` | `number` | Ya | Angka `> 0` (mendukung desimal, misal `2.5`). |

- **Contoh Request:**
```json
{
  "kode_rekening": "5.1.02.01.01.0024",
  "uraian_rekening": "Belanja Alat Tulis Kantor",
  "item_belanja": "Tinta Printer Hitam",
  "harga_satuan": 120000,
  "koefisien": 2.5
}
```
- **Perilaku Backend:**
  - `status` otomatis diset ke `"aktif"`.
  - `total` dihitung otomatis (`120000 × 2.5 = 300000`).
  - `created_at` dan `updated_at` diisi waktu UTC saat ini.
  - Mengecek duplikasi kombinasi `kode_rekening + item_belanja` (*case-insensitive*, *trimmed*) pada **seluruh data** (`aktif` dan `nonaktif`).
- **Response `201 Created`:** Objek `RekeningBelanjaResponse` data yang baru dibuat.
- **Error:**
  - `409 Conflict` jika kombinasi `kode_rekening + item_belanja` sudah ada (sertakan catatan jika data lama sedang `nonaktif` agar pengguna tahu bisa mengaktifkannya kembali).
  - `422 Unprocessable Entity` jika validasi field gagal.

---

### 4.5 Ubah Data
- **`PUT /api/v1/rekening-belanja/{id}`**
- **Path Parameter:** `id` (`integer`, wajib).
- **Request Body:** Sama persis dengan `POST /api/v1/rekening-belanja` (`kode_rekening`, `uraian_rekening`, `item_belanja`, `harga_satuan`, `koefisien`). Field `status` **tidak diubah** melalui endpoint ini.
- **Perilaku Backend:**
  - Mengecek keberadaan `id`.
  - Mengecek duplikasi kombinasi `kode_rekening + item_belanja` (*case-insensitive*, *trimmed*) terhadap **baris lain** (`id != target_id`), baik yang `aktif` maupun `nonaktif`.
  - Memperbarui `updated_at` ke waktu UTC saat ini dan menghitung ulang `total`.
- **Response `200 OK`:** Objek `RekeningBelanjaResponse` terbaru.
- **Error:**
  - `404 Not Found` jika `id` tidak ditemukan.
  - `409 Conflict` jika kombinasi baru bentrok dengan baris data lain.
  - `422 Unprocessable Entity` jika validasi field gagal.

---

### 4.6 Nonaktifkan Data (*Soft Delete*)
- **`PATCH /api/v1/rekening-belanja/{id}/nonaktifkan`**
- **Path Parameter:** `id` (`integer`, wajib).
- **Request Body:** Tidak ada.
- **Perilaku Backend:**
  - Jika data ditemukan dan berstatus `aktif`: ubah `status` menjadi `"nonaktif"` dan perbarui `updated_at`.
  - Jika data sudah berstatus `nonaktif`: kembalikan `200 OK` dengan data saat ini (*idempotent*).
- **Response `200 OK`:** Objek `RekeningBelanjaResponse` terbaru (`status: "nonaktif"`).
- **Error:** `404 Not Found` jika `id` tidak ditemukan.

---

### 4.7 Aktifkan Kembali Data
- **`PATCH /api/v1/rekening-belanja/{id}/aktifkan`**
- **Path Parameter:** `id` (`integer`, wajib).
- **Request Body:** Tidak ada.
- **Perilaku Backend:**
  - Jika data ditemukan dan berstatus `nonaktif`: ubah `status` menjadi `"aktif"` dan perbarui `updated_at`.
  - Jika data sudah berstatus `aktif`: kembalikan `200 OK` dengan data saat ini (*idempotent*).
- **Response `200 OK`:** Objek `RekeningBelanjaResponse` terbaru (`status: "aktif"`).
- **Error:** `404 Not Found` jika `id` tidak ditemukan.

---

## 5. Standar Respons Error

| HTTP Code | Penyebab | Contoh Respons |
| :---: | :--- | :--- |
| `404 Not Found` | `id` tidak ditemukan di database | `{ "detail": "Data rekening belanja tidak ditemukan." }` |
| `409 Conflict` | Duplikasi kombinasi `kode_rekening + item_belanja` (aktif maupun nonaktif) | `{ "detail": "Kombinasi kode rekening dan item belanja sudah ada (status: nonaktif). Silakan aktifkan kembali data yang ada." }` |
| `422 Unprocessable Entity` | Field wajib kosong, format `kode_rekening` salah, `harga_satuan` negatif/bukan bulat, `koefisien <= 0`, atau `status` filter tidak valid | Format validasi standar FastAPI (`{ "detail": [...] }`) dengan pesan yang dipetakan ke Bahasa Indonesia di UI |
| `500 Internal Server Error` | Gangguan tidak terduga pada server/database | `{ "detail": "Terjadi kesalahan pada server. Silakan coba lagi." }` |

> **Catatan Best Practice (`409` Race Condition):**  
> Selain pengecekan duplikasi sebelum `INSERT`/`UPDATE`, tangani error *unique constraint* (`IntegrityError`) dari SQLite sebagai `409 Conflict` agar respons error tetap konsisten.

---

## 6. Dokumentasi Interaktif Otomatis

Saat backend FastAPI dijalankan secara lokal, Swagger UI dan ReDoc otomatis tersedia untuk menguji seluruh endpoint di atas tanpa tools tambahan:
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
