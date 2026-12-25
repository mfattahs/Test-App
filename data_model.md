# Data Model: Aplikasi Manajemen Kode Rekening & Item Belanja

**Versi:** 1.0  
**Referensi:** [PRD.md](./PRD.md) (v1.0 — Disetujui Product Owner)  
**Database:** SQLite (lokal)

> **Catatan Penting tentang SQLite:**  
> SQLite bersifat *dynamic typing* dan tidak membatasi panjang `VARCHAR(N)` secara otomatis seperti PostgreSQL/MySQL. Oleh karena itu, dokumen ini mencantumkan **Tipe SQLite** (tipe fisik di database), **Rekomendasi Panjang / Presisi Logis** (divalidasi di FastAPI/Pydantic dan frontend), serta **Constraint `CHECK`** untuk menjaga integritas data langsung di level database.

---

## 1. Gambaran Struktur (1 Tabel Datar)

Sesuai PRD, aplikasi menggunakan pendekatan **daftar datar (*flat list*)** sehingga cukup menggunakan **1 tabel utama**: `rekening_belanja`.

```mermaid
erDiagram
    rekening_belanja {
        INTEGER id PK
        TEXT kode_rekening UK
        TEXT uraian_rekening
        TEXT item_belanja UK
        INTEGER harga_satuan
        REAL koefisien
        TEXT status
        TEXT created_at
        TEXT updated_at
    }
```

> **Kenapa `total` tidak ditampilkan sebagai kolom fisik?**  
> Lihat penjelasan pada bagian [3. Data Turunan (Computed Field)](#3-data-turunan-computed-field).

### Catatan Desain: 1 Tabel vs 2 Tabel
- **Keputusan saat ini (1 tabel `rekening_belanja`):** Paling sederhana, cepat dibuat, dan sesuai PRD bahwa setiap baris berdiri sendiri (edit `kode_rekening` dan `uraian_rekening` di satu baris tidak memengaruhi baris lain).
- **Kapan perlu dipecah menjadi 2 tabel (`kode_rekening` dan `item_belanja`)?** Jika nanti aplikasi berkembang melampaui testing, misalnya satu kode rekening harus punya satu uraian resmi yang otomatis sinkron ke semua item belanja di bawahnya.

---

## 2. Daftar Kolom & Spesifikasi Tipe Data

### Tabel: `rekening_belanja`

| Nama Kolom | Sumber | Tipe SQLite | Tipe Logis & Panjang (Best Practice) | Wajib (NOT NULL) | Default | Aturan & Validasi |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| `id` | Best Practice | `INTEGER` | 64-bit Integer (PK, Auto Increment) | Ya | Auto | Kunci utama unik permanen (*surrogate key*) agar `kode_rekening` & `item_belanja` tetap bebas diedit. |
| `kode_rekening` | PRD | `TEXT` | `VARCHAR(50)` | Ya | — | Hanya angka (`0-9`) dan titik (`.`); tidak diawali/diakhiri titik; tanpa titik ganda (`..`); di-*trim*. |
| `uraian_rekening` | PRD | `TEXT` | `VARCHAR(255)` | Ya | — | Tidak boleh kosong / hanya spasi; di-*trim*. |
| `item_belanja` | PRD | `TEXT` | `VARCHAR(255)` | Ya | — | Tidak boleh kosong / hanya spasi; di-*trim*. |
| `harga_satuan` | PRD | `INTEGER` | `BIGINT` (Rupiah bulat, tanpa desimal) | Ya | — | Bilangan bulat `>= 0`. Hindari `REAL`/`FLOAT` untuk nilai uang agar bebas galat pembulatan. |
| `koefisien` | PRD | `REAL` | `DECIMAL(12, 2)` (maks. 2–4 desimal di app) | Ya | — | Angka `> 0` (mendukung bilangan bulat maupun desimal, misal `12` atau `2.5`). |
| `status` | PRD | `TEXT` | `ENUM('aktif','nonaktif')` / `VARCHAR(10)` | Ya | `'aktif'` | Hanya menerima `'aktif'` atau `'nonaktif'` (huruf kecil di DB, ditampilkan `Aktif`/`Nonaktif` di UI). |
| `created_at` | Best Practice | `TEXT` | `DATETIME` ISO-8601 UTC (`VARCHAR(24)`) | Ya | Waktu UTC saat simpan | Format contoh: `2026-12-25T09:48:10Z`. |
| `updated_at` | Best Practice | `TEXT` | `DATETIME` ISO-8601 UTC (`VARCHAR(24)`) | Ya | Waktu UTC saat simpan | Diperbarui setiap kali data diedit atau status diubah (`nonaktif` ↔ `aktif`). |

### Alasan Pemilihan Panjang & Jenis Data
- **`kode_rekening` (`VARCHAR(50)`):** Kode rekening belanja pemerintah Indonesia (mengacu standar SIPD/Kemendagri, misal `5.1.02.01.01.0024`) umumnya 12–20 karakter. Panjang 50 memberi ruang aman untuk format yang lebih panjang tanpa pemborosan.
- **`uraian_rekening` & `item_belanja` (`VARCHAR(255)`):** Uraian belanja pemerintah bisa cukup panjang (misal 60–120 karakter). Batas 255 karakter adalah standar industri yang lega untuk nama/deskripsi singkat.
- **`harga_satuan` (`INTEGER` / `BIGINT`):** `INTEGER` di SQLite menyimpan hingga 64-bit (±9,2 × 10¹⁸), sangat aman untuk nilai Rupiah berapa pun sekaligus menghindari *floating-point bug*.
- **`koefisien` (`REAL`):** Mendukung angka desimal seperti `2.5` atau `0.75`. Disarankan memvalidasi rentang & jumlah desimal (misal maksimal 2 atau 4 angka di belakang koma) di layer aplikasi.
- **`status` (`TEXT` dengan `CHECK`):** Lebih mudah dibaca saat debugging/testing di SQLite dibanding angka `0`/`1`, dan tetap terkunci oleh constraint.
- **`created_at` & `updated_at` (ISO-8601 UTC):** Standar best practice SQLite (tidak punya tipe `DATETIME` asli), mudah diurutkan secara kronologis, dan tidak bermasalah saat pindah zona waktu.

---

## 3. Data Turunan (*Computed Field*)

| Field di UI | Rumus | Disimpan di DB? | Tipe Logis Output |
| :--- | :--- | :---: | :--- |
| `total` | `harga_satuan × koefisien` | **Tidak (direkomendasikan)** | Numerik (Rupiah) |

**Alasan best practice:**  
Menyimpan `total` sebagai kolom biasa berisiko menimbulkan *data inconsistency* (nilai `total` tidak cocok jika `harga_satuan` atau `koefisien` berubah langsung di database). Dengan menghitungnya secara otomatis di layer aplikasi (backend/frontend), nilai `total` selalu akurat 100%.

**Tips akurasi perhitungan:**  
Saat menghitung `harga_satuan × koefisien` di Python/FastAPI, gunakan tipe `Decimal` (bukan `float` biner) agar tidak muncul angka aneh seperti `10000.000000000002`, lalu bulatkan ke Rupiah sesuai kebutuhan tampilan jika koefisien desimal menghasilkan pecahan sen.

---

## 4. Constraint & Index

| Nama | Jenis | Kolom | Tujuan (Mapping ke PRD) |
| :--- | :--- | :--- | :--- |
| `pk_rekening_belanja` | Primary Key | `id` | Identitas baris permanen; aman saat kode/item diubah (FR-03). |
| `uq_kode_item` | Unique Index (`COLLATE NOCASE`) | `(kode_rekening, item_belanja)` | Mencegah duplikasi kombinasi `Kode Rekening + Item Belanja` tanpa membedakan huruf besar/kecil, mencakup data `aktif` dan `nonaktif` (Business Rule #4). Sekaligus mempercepat pengurutan default `ORDER BY kode_rekening, item_belanja` (Business Rule #8). |
| `idx_status` | Index | `(status)` | Mempercepat filter default `Aktif`, `Nonaktif`, dan `Semua` (FR-07). |

> **Catatan Pencarian (`FR-06`):**  
> Untuk skala testing ratusan hingga ribuan baris di SQLite lokal, pencarian `LIKE '%kata_kunci%'` pada `kode_rekening`, `uraian_rekening`, dan `item_belanja` sudah sangat cepat tanpa memerlukan index teks khusus (*FTS5*).

> **Catatan Validasi Trim & Spasi:**  
> Constraint `COLLATE NOCASE` hanya menangani perbedaan huruf besar/kecil (untuk karakter ASCII). Pembersihan spasi di awal/akhir (`trim`) wajib dilakukan di FastAPI sebelum validasi dan simpan, serta diperkuat dengan `CHECK` di tabel.

---

## 5. Contoh Data (Ilustrasi)

| id | kode_rekening | uraian_rekening | item_belanja | harga_satuan | koefisien | status | *(total - dihitung)* |
| :-: | :--- | :--- | :--- | ---: | ---: | :--- | ---: |
| 1 | `5.1.02.01.01.0024` | Belanja Alat Tulis Kantor | Kertas HVS A4 80 gsm | 55000 | 10 | `aktif` | 550000 |
| 2 | `5.1.02.01.01.0024` | Belanja Alat Tulis Kantor | Tinta Printer Hitam | 120000 | 2.5 | `aktif` | 300000 |
| 3 | `5.1.02.02.01.0003` | Honorarium Narasumber | Narasumber Eselon III | 900000 | 2 | `nonaktif` | 1800000 |

*(Kolom `created_at` dan `updated_at` diisi otomatis oleh sistem dalam format ISO-8601 UTC.)*

---

## 6. Referensi Skema SQL (SQLite DDL)

Skema siap pakai untuk inisialisasi database SQLite:

```sql
CREATE TABLE IF NOT EXISTS rekening_belanja (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_rekening   TEXT    NOT NULL
                            CHECK (
                                kode_rekening = trim(kode_rekening)
                                AND length(kode_rekening) BETWEEN 1 AND 50
                                AND kode_rekening NOT GLOB '*[^0-9.]*'
                                AND kode_rekening NOT LIKE '.%'
                                AND kode_rekening NOT LIKE '%.'
                                AND kode_rekening NOT LIKE '%..%'
                            ),
    uraian_rekening TEXT    NOT NULL
                            CHECK (
                                uraian_rekening = trim(uraian_rekening)
                                AND length(uraian_rekening) BETWEEN 1 AND 255
                            ),
    item_belanja    TEXT    NOT NULL
                            CHECK (
                                item_belanja = trim(item_belanja)
                                AND length(item_belanja) BETWEEN 1 AND 255
                            ),
    harga_satuan    INTEGER NOT NULL
                            CHECK (
                                typeof(harga_satuan) = 'integer'
                                AND harga_satuan >= 0
                            ),
    koefisien       REAL    NOT NULL
                            CHECK (
                                koefisien > 0
                            ),
    status          TEXT    NOT NULL
                            DEFAULT 'aktif'
                            CHECK (status IN ('aktif', 'nonaktif')),
    created_at      TEXT    NOT NULL
                            DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at      TEXT    NOT NULL
                            DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

-- Unik kombinasi kode_rekening + item_belanja (case-insensitive, aktif & nonaktif)
-- Sekaligus mendukung pengurutan default (kode_rekening ASC, item_belanja ASC)
CREATE UNIQUE INDEX IF NOT EXISTS uq_rekening_belanja_kode_item
    ON rekening_belanja (kode_rekening COLLATE NOCASE, item_belanja COLLATE NOCASE);

-- Mendukung filter status (aktif / nonaktif / semua)
CREATE INDEX IF NOT EXISTS idx_rekening_belanja_status
    ON rekening_belanja (status);
```
