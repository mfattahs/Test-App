# UI Specification: Aplikasi Manajemen Kode Rekening & Item Belanja

**Versi:** 1.0  
**Referensi Kebutuhan:** [PRD.md](./PRD.md) · [data_model.md](./data_model.md) · [API_spec.md](./API_spec.md)  
**Teknologi UI:** React.js + Vite + Tailwind CSS  
**Referensi Gaya Visual:** [https://dpiindonesia.id/](https://dpiindonesia.id/) (karakter visual modern-institusional Indonesia yang bersih, kontras tinggi, dan lapang)

---

## 1. Adaptasi dari Referensi (`dpiindonesia.id`)

| Elemen dari `dpiindonesia.id` | Keputusan | Alasan |
| :--- | :---: | :--- |
| Palet warna biru navy (`#162d6a`), biru muda (`#aaccec` / `#e1edf8`), kuning emas (`#fdc401`), merah (`#ae2424`) | **Diadopsi** | Memberi kesan resmi, tenang, dan mudah dibaca untuk aplikasi instansi pemerintahan. |
| Garis aksen 4 warna institusional (`4px`) di bawah header | **Diadopsi** | Ciri khas visual paling kuat dari situs referensi, ringan untuk diaplikasikan di CRUD. |
| Tipografi *Instrument Sans* + `monospace` untuk kode | **Diadopsi** | Modern, tegas, sangat terbaca untuk label, angka, dan tabel data. |
| Radius membulat sedang (`8px` tombol/input, `12–16px` kartu/modal, `full` badge) | **Diadopsi** | Bersih, tidak kaku, dan konsisten. |
| Bayangan halus (`shadow-xs` / `shadow-sm`) + border tipis `#e5e7eb` | **Diadopsi** | Hierarki visual jelas tanpa terlihat berat. |
| Callout garis kiri kuning emas (`border-l-4 border-[#fdc401]`) | **Diadopsi** | Dipakai untuk kotak pratinjau `Total` otomatis di dalam form Tambah/Edit. |
| Latar area admin lembut (`#eef2f8`) | **Diadopsi** | Tersedia di token CSS situs referensi; membuat kartu tabel putih menonjol rapi. |
| Hero besar, section landing page, kartu statistik, tombol Login/Daftar, sidebar | **Tidak diadopsi** | Di luar cakupan PRD (aplikasi 1 halaman CRUD tanpa login & tanpa dashboard). |

---

## 2. Design Tokens (Tailwind CSS)

### 2.1 Palet Warna

| Token | Hex | Penggunaan |
| :--- | :--- | :--- |
| `brand-primary` | `#162d6a` | Tombol utama (`Tambah Data`, `Simpan`), aksen aktif, judul brand di header |
| `brand-primary-hover` | `#122455` | Hover tombol utama |
| `brand-primary-dark` | `#0e1c42` | Teks judul utama (`H1` / judul modal) |
| `brand-secondary` | `#aaccec` | Segmen garis aksen, ring fokus, aksen dekoratif halus |
| `brand-primary-soft` | `#e1edf8` | Latar hover tombol outline/ikon, kotak pratinjau `Total`, badge netral biru |
| `brand-yellow` | `#fdc401` | Segmen garis aksen, *eyebrow dash*, garis kiri callout pratinjau `Total` |
| `brand-red` / `danger` | `#ae2424` | Segmen garis aksen, tombol konfirmasi `Nonaktifkan`, pesan error validasi & `409` |
| `success` | `#15803d` | Badge `Aktif` (teks), notifikasi sukses |
| `warning` | `#8a6100` | Peringatan lunak (misal info duplikasi data `nonaktif`) |
| `surface-page` | `#eef2f8` | Latar belakang utama halaman (*admin surface* lembut) |
| `surface-card` | `#ffffff` | Latar header, kartu toolbar/tabel, modal form & konfirmasi |
| `surface-muted` | `#f3f4f6` | Latar header tabel, hover baris, badge `Nonaktif` |
| `text-main` | `#1f2937` | Teks isi utama dan sel tabel |
| `text-muted` | `#4b5563` | Subjudul, label sekunder, placeholder/meta |
| `border-default` | `#e5e7eb` | Garis pemisah header, baris tabel, border kartu |
| `border-input` | `#d1d5db` | Border input, select, dan filter |

### 2.2 Tipografi

- **Font Utama:** `"Instrument Sans", ui-sans-serif, system-ui, sans-serif` (load dari Google Fonts atau self-host; bobot `400`, `500`, `600`, `700`).
- **Font Angka & Kode:** `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace` untuk kolom `Kode Rekening`.
- **Tabular Numbers:** Wajib gunakan `tabular-nums` pada `Harga Satuan`, `Koefisien`, dan `Total` agar angka sejajar vertikal di tabel.

| Elemen | Ukuran / Tailwind | Bobot | Warna |
| :--- | :--- | :---: | :--- |
| Eyebrow / Label seksi | `text-xs uppercase tracking-[0.14em]` | `600` (`font-semibold`) | `#4b5563` (didahului garis `#fdc401` `w-5 h-0.5`) |
| Judul Aplikasi (Header) | `text-lg sm:text-xl tracking-tight` | `700` (`font-bold`) | `#0e1c42` |
| Judul Modal | `text-lg tracking-tight` | `700` (`font-bold`) | `#0e1c42` |
| Header Kolom Tabel | `text-xs uppercase tracking-wider` | `600` (`font-semibold`) | `#4b5563` |
| Isi Tabel & Input | `text-sm` (`14px`) | `400`–`500` | `#1f2937` |
| Teks Tombol | `text-sm` (`14px`) | `500`–`600` | Sesuai varian tombol |
| Helper / Pesan Error | `text-xs` (`12px`) | `400`–`500` | `#4b5563` / `#ae2424` |

### 2.3 Radius, Bayangan & Ikon

- **Border Radius:**
  - Tombol, input, select: `rounded-md` (`8px`)
  - Kartu tabel & toolbar: `rounded-2xl` (`16px`)
  - Modal dialog: `rounded-2xl` (`16px`)
  - Badge status (`Aktif` / `Nonaktif`): `rounded-full`
- **Bayangan & Garis:**
  - Input & tombol: `shadow-xs` + border `1px` (`#d1d5db` / `#e5e7eb`)
  - Kartu utama tabel: `shadow-sm` + `ring-1 ring-[#162d6a]/10`
  - Modal dialog: `shadow-xl` di atas backdrop `bg-[#0e1c42]/45 backdrop-blur-[2px]`
- **Ikon:** Gaya *outline* stroke `2px` (misal **Lucide React**), ukuran `size-4` (`16px`) pada tombol dan baris aksi, `size-5` (`20px`) pada empty state / header modal.

### 2.4 Contoh Token Tailwind CSS (v4 `@theme`)

```css
@import "tailwindcss";

@theme {
  --font-sans: "Instrument Sans", ui-sans-serif, system-ui, sans-serif;
  --color-brand-primary: #162d6a;
  --color-brand-primary-hover: #122455;
  --color-brand-primary-dark: #0e1c42;
  --color-brand-secondary: #aaccec;
  --color-brand-primary-soft: #e1edf8;
  --color-brand-yellow: #fdc401;
  --color-brand-red: #ae2424;
  --color-brand-surface: #eef2f8;
  --color-status-success: #15803d;
  --color-status-warning: #8a6100;
}
```
*(Jika proyek memakai Tailwind v3, pindahkan daftar warna dan font tersebut ke `theme.extend` di `tailwind.config.js`.)*

---

## 3. Tata Letak Halaman Utama (1 Halaman)

Container utama: `max-w-6xl mx-auto px-4 sm:px-6` (lebar maksimal `1152px`, selaras dengan `dpiindonesia.id`).

```text
┌────────────────────────────────────────────────────────────────────────┐
│ [HEADER STICKY - #ffffff/95 backdrop-blur, h-16]                       │
│  [Icon] Manajemen Kode Rekening Belanja              [+ Tambah Data]   │
├──────────────┬──────────────┬──────────────┬───────────────────────────┤
│   #162d6a    │   #aaccec    │   #fdc401    │         #ae2424           │  ← Garis aksen 4px
├──────────────┴──────────────┴──────────────┴───────────────────────────┤
│  Latar halaman: #eef2f8                                                │
│                                                                        │
│  ── MASTER DATA BELANJA                                                │
│  Daftar Rekening & Item Belanja                              12 data   │
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ [TOOLBAR - #ffffff]                                              │  │
│  │  [🔍 Cari kode rekening, uraian, atau item...]   [Status: Aktif] │  │
│  ├──────────────────────────────────────────────────────────────────┤  │
│  │ [TABEL DATA - overflow-x-auto]                                   │  │
│  │ Kode Rekening | Uraian | Item | Harga | Koef | Total | Status | A│  │
│  │ ---------------------------------------------------------------- │  │
│  │ 5.1.02.01...  | ...    | ...  | Rp... | 10   | Rp... | Aktif  |  │  │
│  │ ...                                                              │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                        │
│  Catatan kaki tipis: "Data tersimpan lokal di SQLite"                  │
└────────────────────────────────────────────────────────────────────────┘
```

### Detail Bagian Halaman

1. **Header Sticky (`sticky top-0 z-40`):**
   - Tinggi `h-16` (`64px`), latar `bg-white/95 backdrop-blur`.
   - Kiri: Ikon kecil di dalam kotak `rounded-xl bg-[#e1edf8] text-[#162d6a]` + judul aplikasi (`Manajemen Kode Rekening Belanja`).
   - Kanan: Tombol primary solid **`+ Tambah Data`** (`bg-[#162d6a] hover:bg-[#122455] text-white h-9 px-4 rounded-md`).
   - Tepat di tepi bawah header: **Garis aksen 4 warna** (`h-1 grid grid-cols-4` dengan warna `#162d6a`, `#aaccec`, `#fdc401`, `#ae2424`).

2. **Judul Ringkas Area Konten:**
   - Baris atas: dash kuning (`w-5 h-0.5 bg-[#fdc401]`) + teks eyebrow `MASTER DATA BELANJA`.
   - Baris bawah: judul `Daftar Rekening & Item Belanja` di kiri, serta ringkasan jumlah baris (`{count} data` dari API) di kanan.

3. **Kartu Utama (`rounded-2xl bg-white ring-1 ring-[#162d6a]/10 shadow-sm overflow-hidden`):**
   - **Toolbar (`p-4 sm:p-5 border-b border-[#e5e7eb]`):**
     - Kiri (lebar fleksibel): Kotak pencarian dengan ikon kaca pembesar (`placeholder: "Cari kode rekening, uraian, atau item belanja..."`), termasuk tombol `×` kecil untuk bersihkan teks saat terisi.
     - Kanan: Filter Status (`Aktif`, `Nonaktif`, `Semua`) dengan default **`Aktif`** — dapat berupa dropdown `<select>` ringkas atau *segmented tabs* (`Aktif` | `Nonaktif` | `Semua`) dengan state aktif `bg-[#162d6a] text-white`.
   - **Tabel Data (dibungkus `overflow-x-auto` agar aman di layar laptop kecil):**

| Kolom | Perataan | Format & Styling |
| :--- | :---: | :--- |
| **Kode Rekening** | Kiri | `font-mono text-xs sm:text-sm font-medium text-[#0e1c42] whitespace-nowrap` |
| **Uraian Rekening** | Kiri | Teks normal `#1f2937`, `min-w-[180px]` |
| **Item Belanja** | Kiri | Teks `#1f2937` bobot `font-medium`, `min-w-[180px]` |
| **Harga Satuan** | Kanan | `tabular-nums whitespace-nowrap`, format Rupiah (`Rp 55.000`) |
| **Koefisien** | Kanan | `tabular-nums whitespace-nowrap`, tampil tanpa nol berlebih (mis. `10` atau `2,5`) |
| **Total** | Kanan | `tabular-nums whitespace-nowrap font-semibold text-[#0e1c42]`, format Rupiah (`Rp 550.000`) |
| **Status** | Tengah | Pill badge: `Aktif` (`bg-emerald-50 text-[#15803d] ring-1 ring-emerald-200`) / `Nonaktif` (`bg-[#f3f4f6] text-[#4b5563] ring-1 ring-[#e5e7eb]`) |
| **Aksi** | Kanan | Tombol ringkas `whitespace-nowrap`: **`Edit`** (untuk semua status) + **`Nonaktifkan`** (jika `Aktif`) atau **`Aktifkan`** (jika `Nonaktif`) |

   - Hover baris: `hover:bg-[#eef2f8]/60 transition-colors`.
   - Baris `Nonaktif` (saat filter `Nonaktif` atau `Semua`): warna teks sedikit lebih lembut (`text-[#4b5563]`) agar langsung terbedakan dari data `Aktif`.

4. **Footer Tipis:**
   - Satu baris ringan (`text-xs text-[#4b5563] py-6`) yang menampilkan informasi singkat aplikasi lokal, misalnya: `Aplikasi Pengujian Lokal • FastAPI + React + SQLite`.

---

## 4. Spesifikasi Modal & Komponen Interaktif

### 4.1 Modal Form Tambah / Edit Data
- **Ukuran:** `max-w-lg w-full rounded-2xl bg-white shadow-xl`.
- **Aksen Atas Modal:** Garis tipis `h-1 bg-[#162d6a]` (atau kuning `#fdc401` saat mode Edit agar terasa beda dengan Tambah).
- **Header Modal:** Judul (`Tambah Data Rekening Belanja` / `Edit Data Rekening Belanja`) + tombol tutup (`×`).
- **Urutan Field (1 kolom, spasi `space-y-4`):**
  1. `Kode Rekening` *(wajib)* — `font-mono`, `maxLength={50}`, placeholder `5.1.02.01.01.0024`, teks bantuan singkat: *Hanya angka dan titik*.
  2. `Uraian Rekening` *(wajib)* — text input, `maxLength={255}`, placeholder `Belanja Alat Tulis Kantor`.
  3. `Item Belanja` *(wajib)* — text input, `maxLength={255}`, placeholder `Kertas HVS A4 80 gsm`.
  4. Baris 2 kolom (`grid grid-cols-1 sm:grid-cols-2 gap-4`):
     - `Harga Satuan (Rp)` *(wajib)* — input angka bulat `min=0`, `step=1`.
     - `Koefisien` *(wajib)* — input angka desimal `min=0.01`, `step=any`.
- **Kotak Pratinjau Total Otomatis:**
  - Tepat di bawah `Harga Satuan` & `Koefisien`, terinspirasi motif callout `dpiindonesia.id`:
  - `bg-[#e1edf8]/60 border-l-4 border-[#fdc401] rounded-r-md px-4 py-3`
  - Label kecil: `Perkiraan Total (Harga Satuan × Koefisien)`
  - Nilai besar: `text-lg font-bold text-[#0e1c42] tabular-nums` (contoh: `Rp 300.000`, atau `Rp 0` bila input belum valid/lengkap).
  - Catatan: Nilai final tetap dihitung ulang oleh backend saat disimpan.
- **Area Error Validasi:**
  - Error per field (`422` / validasi klien): teks `text-xs text-[#ae2424] mt-1` di bawah input + border input berubah `border-[#ae2424]`.
  - Error konflik (`409` duplikasi): banner ringkas di bagian atas form (`bg-red-50 border border-[#ae2424]/30 text-[#ae2424] text-sm rounded-md p-3`).
- **Footer Modal:**
  - Kanan: Tombol secondary outline **`Batal`** + tombol primary solid **`Simpan`** (menampilkan status loading/spinner dan *disabled* saat mengirim request).

### 4.2 Modal Konfirmasi Nonaktifkan
- **Ukuran:** `max-w-md w-full rounded-2xl bg-white shadow-xl`.
- **Aksen Atas Modal:** Garis tipis `h-1 bg-[#ae2424]`.
- **Konten:**
  - Ikon peringatan dalam lingkaran lembut (`bg-red-50 text-[#ae2424]`).
  - Judul: `Nonaktifkan Data Ini?`
  - Ringkasan baris yang dipilih: `Kode Rekening` + `Item Belanja` (dalam kotak `bg-[#f3f4f6] rounded-md p-3 text-sm`).
  - Penjelasan: *Data tidak akan dihapus permanen. Anda dapat melihat dan mengaktifkannya kembali melalui filter Status `Nonaktif`.*
- **Tombol:**
  - **`Batal`** (outline netral).
  - **`Ya, Nonaktifkan`** (solid `bg-[#ae2424] hover:bg-[#8f1d1d] text-white`).

### 4.3 Varian Tombol

| Varian | Tailwind Ringkas | Penggunaan |
| :--- | :--- | :--- |
| Primary Solid | `bg-[#162d6a] hover:bg-[#122455] text-white rounded-md h-9 px-4 text-sm font-medium shadow-xs` | `Tambah Data`, `Simpan` |
| Secondary Outline | `bg-white hover:bg-[#e1edf8] text-[#162d6a] border border-[#162d6a]/30 rounded-md h-9 px-4 text-sm font-medium` | `Batal`, tombol `Edit` di tabel |
| Danger Solid | `bg-[#ae2424] hover:bg-[#8f1d1d] text-white rounded-md h-9 px-4 text-sm font-medium` | `Ya, Nonaktifkan` |
| Row Action - Nonaktifkan | `text-[#ae2424] hover:bg-red-50 rounded-md px-2.5 py-1.5 text-xs font-medium` | Aksi `Nonaktifkan` di baris `Aktif` |
| Row Action - Aktifkan | `text-[#15803d] hover:bg-emerald-50 rounded-md px-2.5 py-1.5 text-xs font-medium` | Aksi `Aktifkan` di baris `Nonaktif` |

### 4.4 Toast Notifikasi
- Muncul di sudut kanan atas/bawah (`fixed bottom-5 right-5 z-50`), hilang otomatis setelah ±3,5 detik (ada tombol tutup manual).
- Sukses (`#15803d`): *"Data berhasil ditambahkan."*, *"Perubahan berhasil disimpan."*, *"Data berhasil dinonaktifkan."*, *"Data berhasil diaktifkan kembali."*
- Error jaringan / `500` / `404` (`#ae2424`): tampilkan pesan `detail` dari API dalam Bahasa Indonesia.

---

## 5. Matriks State UI

| State | Kondisi | Tampilan |
| :--- | :--- | :--- |
| **Loading Awal** | Mengambil `GET /rekening-belanja` | 4–5 baris *skeleton loader* (`animate-pulse bg-[#f3f4f6]`) di dalam tabel |
| **Kosong (Belum Ada Data)** | `count = 0` dan `search` kosong | Ikon dokumen di kotak `#e1edf8`, teks *"Belum ada data rekening belanja."*, dan tombol **`+ Tambah Data`** |
| **Hasil Pencarian Kosong** | `count = 0` dan `search` terisi / filter `Nonaktif` | Teks *"Tidak ada data yang cocok dengan pencarian atau filter saat ini."* + tombol link **`Reset Pencarian`** |
| **Error Server / Koneksi** | Backend tidak aktif / `500` | Banner merah lembut di dalam kartu tabel + tombol **`Coba Lagi`** |
| **Form Submitting** | Request `POST`/`PUT`/`PATCH` sedang berjalan | Tombol submit *disabled* dengan teks *"Menyimpan..."* untuk mencegah klik ganda |
| **Form Error `422`** | Field kosong / format salah | Border field merah `#ae2424` + pesan Bahasa Indonesia di bawah field |
| **Form Error `409`** | Duplikat kombinasi kode + item | Banner error di atas form (menjelaskan jika data lama berstatus `nonaktif`) |

---

## 6. Responsivitas & Aksesibilitas Dasar

- **Target Utama:** Layar laptop/desktop (`>= 1024px`). Pada layar lebih sempit (`< 1024px`), toolbar menumpuk vertikal dan tabel dapat digeser horizontal (`overflow-x-auto`).
- **Fokus Keyboard:** Semua input, select, dan tombol menggunakan ring fokus jelas (`focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-[#aaccec]/60 focus-visible:border-[#162d6a]`).
- **Modal:** Tekan `Esc` menutup modal (jika tidak sedang *submitting*); fokus awal diarahkan ke input pertama (`Kode Rekening`) saat modal Tambah/Edit dibuka.
- **Kontras Teks:** Seluruh pasangan warna teks dan latar (`#0e1c42` / `#1f2937` di atas `#ffffff`, `#ffffff` di atas `#162d6a` / `#ae2424`) memiliki rasio kontras tinggi agar nyaman dibaca.
- **Debounce Pencarian:** Terapkan jeda ringan (~250–300 ms) saat mengetik di kotak pencarian sebelum memanggil API agar tampilan tidak berkedip.
