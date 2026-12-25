# PRD: Aplikasi Manajemen Kode Rekening & Item Belanja (MVP Testing)

**Versi:** 1.0  
**Status:** Disetujui Product Owner

> **Legenda Penanda:**
> - **[FAKTA]** Informasi langsung dari konteks awal.
> - **[DISETUJUI]** Keputusan yang telah dikonfirmasi Product Owner.
> - **[ASUMSI]** Nilai default paling sederhana yang telah direview dan diterima Product Owner.

---

## 1. Project Overview

**[FAKTA]** Aplikasi web lokal sederhana (berjalan di Windows) untuk mengelola data **kode rekening belanja instansi pemerintahan** beserta rincian item belanja menggunakan operasi CRUD (*Create, Read, Update, Delete*). Aplikasi ini ditujukan untuk keperluan testing pribadi.

**Stack yang Digunakan [FAKTA]:**
- Backend: Python + FastAPI
- Frontend: React.js + Vite
- Styling: Tailwind CSS
- Database: SQLite (lokal)

---

## 2. Objectives

1. Menyediakan aplikasi CRUD sederhana yang cepat dibuat dan mudah diuji secara lokal.
2. Memungkinkan pencatatan kode rekening beserta item belanja, harga satuan, koefisien, dan perhitungan total otomatis tanpa kesalahan hitung manual.
3. Menjaga data tetap rapi dengan aturan validasi dasar dan mekanisme arsip (`Nonaktif`) alih-alih hapus permanen.

---

## 3. Target Users

- **[FAKTA]** **Single User (Product Owner):** Satu pengguna lokal yang menguji alur tambah, lihat, cari, ubah, nonaktifkan, dan aktifkan kembali data belanja.

---

## 4. Scope & Out of Scope

### In Scope (Termasuk di Versi Ini)
- **[DISETUJUI]** Melihat daftar data belanja dalam bentuk tabel datar (*flat list*).
- **[DISETUJUI]** Menambah data baru melalui form.
- **[DISETUJUI]** Mengubah data yang sudah ada (termasuk Kode Rekening dan Item Belanja selama tidak melanggar aturan duplikasi).
- **[DISETUJUI]** Menonaktifkan data (*soft delete*) dengan konfirmasi sebelum berubah menjadi `Nonaktif`.
- **[DISETUJUI]** Mengaktifkan kembali data yang berstatus `Nonaktif`.
- **[DISETUJUI]** Pencarian berdasarkan Kode Rekening, Uraian Rekening, atau Item Belanja.
- **[DISETUJUI]** Filter daftar berdasarkan Status (`Aktif`, `Nonaktif`, `Semua`), dengan default `Aktif`.
- **[DISETUJUI]** Perhitungan `Total = Harga Satuan × Koefisien` secara otomatis.

### Out of Scope (Tidak Termasuk di Versi Ini)
- **[ASUMSI]** Login, autentikasi, dan manajemen role/user.
- **[DISETUJUI]** Hierarki rekening induk-anak (*parent-child* otomatis).
- **[DISETUJUI]** Import/Export file CSV atau Excel.
- **[ASUMSI]** Dashboard, grafik, atau laporan cetak/PDF.
- **[ASUMSI]** Riwayat perubahan data (*audit log*).
- **[ASUMSI]** Kolom tambahan di luar daftar inti (seperti Tahun Anggaran, Satuan, Keterangan).
- **[ASUMSI]** Perhitungan *Grand Total* keseluruhan tabel.
- **[ASUMSI]** Deployment ke server online / multi-device.

---

## 5. Functional Requirements

| ID | Fitur | Deskripsi | Status |
| :--- | :--- | :--- | :--- |
| FR-01 | Daftar Data | Menampilkan daftar data belanja dalam tabel dengan kolom: Kode Rekening, Uraian Rekening, Item Belanja, Harga Satuan, Koefisien, Total, Status, dan Aksi. Default hanya menampilkan data `Aktif`. | [DISETUJUI] |
| FR-02 | Tambah Data | Pengguna dapat menambahkan data baru melalui form dengan field wajib: Kode Rekening, Uraian Rekening, Item Belanja, Harga Satuan, dan Koefisien. Data baru otomatis berstatus `Aktif`. | [DISETUJUI] |
| FR-03 | Edit Data | Pengguna dapat mengubah seluruh field data (Kode Rekening, Uraian Rekening, Item Belanja, Harga Satuan, Koefisien) dan menyimpan perubahannya. | [DISETUJUI] |
| FR-04 | Nonaktifkan Data | Pengguna dapat mengubah status data `Aktif` menjadi `Nonaktif` melalui tombol aksi dengan popup konfirmasi. Data tidak dihapus dari database. | [DISETUJUI] |
| FR-05 | Aktifkan Kembali Data | Saat melihat data `Nonaktif`, pengguna dapat mengaktifkannya kembali menjadi `Aktif`. | [DISETUJUI] |
| FR-06 | Pencarian | Pengguna dapat mencari data berdasarkan kecocokan teks pada Kode Rekening, Uraian Rekening, atau Item Belanja. | [DISETUJUI] |
| FR-07 | Filter Status | Pengguna dapat memilih tampilan status: `Aktif` (default), `Nonaktif`, atau `Semua`. Pencarian dan filter dapat digunakan bersamaan. | [DISETUJUI] |
| FR-08 | Kalkulasi Total Otomatis | Aplikasi menghitung dan menampilkan `Total = Harga Satuan × Koefisien` secara otomatis pada form (saat input/edit) maupun di tabel daftar. | [DISETUJUI] |

---

## 6. Business Rules

1. **[DISETUJUI]** **Struktur Data:** Setiap baris adalah data mandiri (*flat list*) yang merepresentasikan 1 item belanja pada 1 kode rekening.
2. **[DISETUJUI]** **Field Wajib:** `Kode Rekening`, `Uraian Rekening`, `Item Belanja`, `Harga Satuan`, dan `Koefisien` tidak boleh kosong.
3. **[DISETUJUI]** **Format Kode Rekening:** Hanya boleh berisi angka (`0-9`) dan tanda titik (`.`), contoh: `5.1.02.01`.
   - **[ASUMSI]** Tidak boleh diawali/diakhiri tanda titik dan tidak boleh mengandung titik ganda (`..`).
4. **[DISETUJUI]** **Pengulangan & Keunikan:** Satu `Kode Rekening` boleh digunakan pada banyak baris untuk `Item Belanja` berbeda. Kombinasi `Kode Rekening + Item Belanja` **harus unik** (tidak boleh duplikat).
   - **[ASUMSI]** Pengecekan duplikat mengabaikan perbedaan huruf besar/kecil (*case-insensitive*) dan spasi berlebih di awal/akhir (*trim*).
   - **[ASUMSI]** Pengecekan duplikat mencakup data `Aktif` maupun `Nonaktif`, sehingga pengguna diarahkan mengaktifkan kembali data lama jika pasangan yang sama sudah ada di arsip.
5. **[DISETUJUI]** **Aturan Edit:** Pengguna boleh mengubah `Kode Rekening` maupun `Item Belanja` pada data yang sudah ada, selama kombinasi barunya tidak bentrok dengan baris data lain.
6. **[DISETUJUI]** **Aturan Nilai Numerik & Total:**
   - `Harga Satuan` berupa angka. **[ASUMSI]** Bilangan bulat Rupiah, nilai `>= 0`.
   - `Koefisien` berupa angka (mendukung desimal, contoh: `12` atau `2.5`). **[ASUMSI]** Nilai `> 0`.
   - `Total` dihitung otomatis (`Harga Satuan × Koefisien`) dan tidak diinput manual.
7. **[DISETUJUI]** **Status & Penghapusan:** Tidak ada hapus permanen di antarmuka aplikasi. Aksi hapus hanya mengubah `Status` menjadi `Nonaktif`. Data `Nonaktif` dapat diubah kembali menjadi `Aktif`.
8. **[ASUMSI]** **Pengurutan Default:** Daftar diurutkan berdasarkan `Kode Rekening` lalu `Item Belanja` secara naik (*ascending*) agar item dengan kode rekening sama selalu berkelompok.

---

## 7. User Workflow

1. **Membuka Aplikasi:** Pengguna membuka aplikasi di browser lokal → langsung melihat halaman daftar data dengan filter default `Aktif` (tanpa login).
2. **Menambah Data:** Klik tombol **Tambah Data** → isi Kode Rekening, Uraian Rekening, Item Belanja, Harga Satuan, Koefisien → lihat pratinjau Total otomatis → klik **Simpan** → jika valid, data tersimpan sebagai `Aktif` dan muncul di tabel.
3. **Mencari & Memfilter Data:** Ketik kata kunci di kotak pencarian dan/atau ubah pilihan filter Status (`Aktif` / `Nonaktif` / `Semua`) → tabel menampilkan hasil yang sesuai.
4. **Mengubah Data:** Klik tombol **Edit** pada salah satu baris → ubah nilai yang diperlukan → Total terhitung ulang otomatis → klik **Simpan** → perubahan tersimpan dan muncul di tabel.
5. **Menonaktifkan Data:** Klik tombol **Nonaktifkan** pada baris `Aktif` → popup konfirmasi muncul → klik konfirmasi → status berubah menjadi `Nonaktif` dan baris tidak lagi tampil pada filter `Aktif`.
6. **Mengaktifkan Kembali Data:** Ubah filter Status ke `Nonaktif` atau `Semua` → klik tombol **Aktifkan** pada baris `Nonaktif` → status kembali menjadi `Aktif`.

---

## 8. UI Requirements

- **[ASUMSI]** Cukup **1 halaman utama** yang bersih dan rapi agar navigasi cepat.
- **Bagian Atas (Header & Toolbar):**
  - Judul aplikasi sederhana.
  - Kotak pencarian (*placeholder*: "Cari kode rekening, uraian, atau item belanja...").
  - Pilihan filter Status (`Aktif`, `Nonaktif`, `Semua`) dengan default `Aktif`.
  - Tombol **Tambah Data**.
- **Bagian Tengah (Tabel Daftar Data):**
  - Kolom: `Kode Rekening`, `Uraian Rekening`, `Item Belanja`, `Harga Satuan`, `Koefisien`, `Total`, `Status` (badge visual `Aktif`/`Nonaktif`), dan `Aksi` (`Edit`, `Nonaktifkan` / `Aktifkan`).
  - **[ASUMSI]** Nilai `Harga Satuan` dan `Total` diformat dalam Rupiah (contoh: `Rp 50.000`).
  - Pesan kondisi kosong (*empty state*) yang jelas saat belum ada data atau hasil pencarian tidak ditemukan.
- **Form Tambah / Edit:**
  - **[ASUMSI]** Ditampilkan dalam modal/dialog agar pengguna tetap berada di halaman utama.
  - Menampilkan pratinjau `Total` secara langsung saat `Harga Satuan` atau `Koefisien` diubah.
  - Menampilkan pesan error validasi tepat di bawah field terkait atau di dalam form (dalam Bahasa Indonesia yang jelas).
- **Konfirmasi & Umpan Balik:**
  - Dialog konfirmasi saat menekan tombol **Nonaktifkan**.
  - Notifikasi singkat saat aksi berhasil (simpan, edit, nonaktifkan, aktifkan) atau gagal.

---

## 9. Non-Functional Requirements

- **Lingkungan Operasi [FAKTA]:** Berjalan secara lokal di OS Windows menggunakan browser modern (Chrome/Edge).
- **Persistensi Data [FAKTA]:** Seluruh data tersimpan secara permanen di database lokal SQLite sehingga tidak hilang saat aplikasi ditutup atau di-restart.
- **Kemudahan Penggunaan:** Antarmuka berbahasa Indonesia, ringkas, dan dapat dipahami tanpa panduan penggunaan.
- **Responsivitas Dasar:** Nyaman digunakan pada layar laptop/desktop. **[ASUMSI]** Optimasi layar mobile bukan prioritas utama untuk testing lokal.
- **Kecepatan [ASUMSI]:** Aksi CRUD, pencarian, dan filter terasa instan untuk skala data testing ratusan hingga ribuan baris.

---

## 10. Acceptance Criteria

- [ ] Saat aplikasi pertama kali dibuka, pengguna langsung melihat daftar data berstatus `Aktif` tanpa diminta login.
- [ ] Pengguna dapat menambah data baru dengan field valid, `Total` terhitung otomatis (`Harga Satuan × Koefisien`), dan data tersimpan sebagai `Aktif` (tetap ada setelah halaman di-refresh).
- [ ] Sistem menolak penyimpanan jika ada field wajib yang kosong, jika `Kode Rekening` mengandung karakter selain angka dan titik, atau jika format angka tidak valid sesuai aturan bisnis.
- [ ] Dua baris dengan `Kode Rekening` sama **berhasil disimpan** jika `Item Belanja` berbeda, dan **ditolak** dengan pesan error jelas jika kombinasi `Kode Rekening + Item Belanja` duplikat.
- [ ] Pengguna dapat mengedit semua field termasuk `Kode Rekening` dan `Item Belanja`; `Total` ikut berubah otomatis; edit ditolak jika hasilnya bentrok dengan data lain.
- [ ] Klik **Nonaktifkan** menampilkan dialog konfirmasi; jika dikonfirmasi, status berubah menjadi `Nonaktif` dan data hilang dari filter `Aktif`, tetapi masih muncul di filter `Nonaktif` dan `Semua`.
- [ ] Pengguna dapat mengaktifkan kembali data `Nonaktif` sehingga statusnya kembali menjadi `Aktif`.
- [ ] Kotak pencarian dapat menemukan data berdasarkan `Kode Rekening`, `Uraian Rekening`, maupun `Item Belanja` dan bekerja bersamaan dengan filter Status.
