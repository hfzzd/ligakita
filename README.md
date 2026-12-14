# LigaKita

Manajemen liga olahraga amatir Indonesia: jadwal round-robin, klasemen, dan statistik pemain — lewat CLI offline berbahasa Indonesia.

**Versi: 0.1.0** (Day-2)

## Masalah yang diselesaikan

Pengurus liga amatir — futsal antar-kelas, voli RT, badminton kantor — masih mengatur jadwal dan klasemen dengan cara manual: pengumuman pertandingan lewat grup WhatsApp, skor dicatat di kertas, klasemen dihitung pakai kalkulator atau diingat-ingat. Akibatnya jadwal gampang bentrok, skor hilang, dan klasemen sering diperdebatkan.

LigaKita menyimpan seluruh data liga (nama, olahraga, musim, tim, pertandingan) dalam satu berkas JSON yang bisa dibuka, disalin, dan dicadangkan dengan mudah. Semua perintah berjalan offline, tanpa internet, tanpa akun, dan seluruh pesannya berbahasa Indonesia.

## Instalasi

Butuh Python 3.9 atau lebih baru. Tidak ada dependensi di luar pustaka standar Python.

```bash
# Dari dalam folder repositori:
pip install .

# Setelah terpasang, perintah `ligakita` tersedia:
ligakita --version
```

Tanpa instalasi pun bisa langsung dijalankan dari folder repositori:

```bash
python3 -m ligakita --version
```

## Perintah

| Perintah | Kegunaan |
| --- | --- |
| `ligakita buat --nama NAMA --olahraga OLAHRAGA --musim MUSIM berkas` | Buat berkas liga baru. |
| `ligakita tambah-tim berkas "Nama Tim" [--kota KOTA] [--pelatih PELATIH]` | Tambah tim ke liga. |
| `ligakita hapus-tim berkas "Nama Tim"` | Hapus tim dari liga (ditolak bila tim sudah dijadwalkan bertanding). |
| `ligakita daftar-tim berkas` | Tampilkan daftar tim peserta. |
| `ligakita buat-jadwal berkas [--putaran 1\|2] [--mulai YYYY-MM-DD] [--jeda-hari N] [--timpa]` | Buat jadwal round-robin untuk semua tim. |
| `ligakita jadwal berkas [--putaran N] [--tim "Nama Tim"]` | Tampilkan jadwal, bisa disaring per putaran atau per tim. |
| `ligakita info berkas` | Tampilkan ringkasan liga. |
| `ligakita --version` | Tampilkan versi program. |
| `ligakita --help` / `ligakita <perintah> --help` | Tampilkan bantuan. |

Flag yang tersedia:

| Flag | Perintah | Keterangan |
| --- | --- | --- |
| `--nama NAMA` | `buat` | Nama liga (wajib). |
| `--olahraga OLAHRAGA` | `buat` | Cabang olahraga, contoh: `Futsal` (wajib). |
| `--musim MUSIM` | `buat` | Musim, contoh: `2026/2027` (wajib). |
| `--kota KOTA` | `tambah-tim` | Kota asal tim (opsional). |
| `--pelatih PELATIH` | `tambah-tim` | Nama pelatih (opsional). |
| `--putaran 1\|2` | `buat-jadwal` | 1 = sekali bertemu, 2 = kandang-tandang (bawaan 1). |
| `--mulai YYYY-MM-DD` | `buat-jadwal` | Tanggal putaran pertama (opsional). |
| `--jeda-hari N` | `buat-jadwal` | Jarak hari antarputaran bila `--mulai` diisi (bawaan 7). |
| `--timpa` | `buat-jadwal` | Ganti jadwal lama yang belum ada hasil pertandingannya. |
| `--putaran N` | `jadwal` | Tampilkan satu putaran saja. |
| `--tim "Nama Tim"` | `jadwal` | Tampilkan jadwal satu tim saja (nama atau id). |
| `--version` | — | Tampilkan versi program. |

Kode keluar: `0` bila perintah berhasil, `2` bila ada kesalahan (misalnya berkas liga tidak ditemukan, tim sudah ada, atau nama tim kosong).

## Contoh pemakaian

Repositori ini menyertakan contoh liga siap pakai: `contoh/liga-futsal.liga.json` — "Liga Futsal Antar-Kelas 2026/2027" (Futsal, musim 2026/2027) dengan 6 tim. Semua keluaran di bawah ini adalah keluaran asli dari perintah yang benar-benar dijalankan atas berkas contoh tersebut.

### Melihat ringkasan liga

```bash
$ python3 -m ligakita info contoh/liga-futsal.liga.json
Liga: Liga Futsal Antar-Kelas 2026/2027
Olahraga: Futsal
Musim: 2026/2027
Tim: 6
Pertandingan: 15
```

### Melihat daftar tim

```bash
$ python3 -m ligakita daftar-tim contoh/liga-futsal.liga.json
Tim peserta Liga Futsal Antar-Kelas 2026/2027 (6 tim):
  1. Garuda FC (Jakarta, pelatih Budi Santoso)
  2. Elang Muda (Bandung, pelatih Siti Rahma)
  3. Singa Timur (Surabaya, pelatih Agus Wijaya)
  4. Harimau Selatan (Medan, pelatih Dewi Lestari)
  5. Rajawali FC (Yogyakarta, pelatih Rudi Hartono)
  6. Banteng Muda (Semarang, pelatih Fitri Handayani)
```

### Melihat jadwal

Contoh liga futsal sudah terjadwal: 15 pertandingan dalam 5 putaran, mulai 2027-01-04 dengan jeda 7 hari antarputaran. Satu putaran saja:

```bash
$ python3 -m ligakita jadwal contoh/liga-futsal.liga.json --putaran 1
Jadwal Liga Futsal Antar-Kelas 2026/2027:
Putaran 1 (2027-01-04):
  Banteng Muda vs Garuda FC
  Elang Muda vs Rajawali FC
  Harimau Selatan vs Singa Timur
```

Jadwal satu tim saja (tim yang disebut pertama adalah tim kandang):

```bash
$ python3 -m ligakita jadwal contoh/liga-futsal.liga.json --tim "Garuda FC"
Jadwal Liga Futsal Antar-Kelas 2026/2027 — Garuda FC:
Putaran 1 (2027-01-04):
  Banteng Muda vs Garuda FC
Putaran 2 (2027-01-11):
  Singa Timur vs Garuda FC
Putaran 3 (2027-01-18):
  Garuda FC vs Rajawali FC
Putaran 4 (2027-01-25):
  Elang Muda vs Garuda FC
Putaran 5 (2027-02-01):
  Garuda FC vs Harimau Selatan
```

### Membuat jadwal

Jadwal yang sudah ada tidak ditimpa begitu saja — harus dinyatakan eksplisit dengan `--timpa`, dan bila sudah ada pertandingan yang selesai (sudah ada skornya), jadwal tidak bisa dibuat ulang sama sekali supaya skor tidak hilang. Berikut ini dijalankan atas salinan sementara berkas contoh:

```bash
$ python3 -m ligakita buat-jadwal salinan.liga.json
Liga 'Liga Futsal Antar-Kelas 2026/2027' sudah punya 15 pertandingan terjadwal. Pakai --timpa untuk menggantinya.

$ python3 -m ligakita buat-jadwal salinan.liga.json --putaran 2 --mulai 2027-01-04 --timpa
Jadwal dibuat untuk liga 'Liga Futsal Antar-Kelas 2026/2027': 30 pertandingan dalam 10 putaran (6 tim). Putaran pertama 2027-01-04, jeda 7 hari.
```

### Cara kerja jadwal round-robin

Jadwal dibuat dengan metode lingkaran: satu peserta tetap di tempat, peserta lain berputar mengelilinginya, sehingga setiap pasangan tim bertemu tepat satu kali dalam satu putaran penuh dan tidak ada tim yang bermain dua kali dalam putaran yang sama.

- **Tim ganjil → bye.** Bila jumlah tim ganjil, satu tim libur (bye) di setiap putaran, bergiliran sampai semua tim kebagian libur tepat satu kali. Tim yang libur ditampilkan pada keluaran `jadwal`.
- **Kandang/tandang seimbang dan bergantian.** Jumlah laga kandang dan tandang tiap tim berselisih paling banyak 1 (tepat seimbang untuk 2 putaran), dan urutannya bergantian: tidak ada tim yang bermain kandang atau tandang lebih dari 2 kali beruntun.
- **Dua putaran = cermin.** Dengan `--putaran 2`, putaran kedua adalah cermin kandang-tandang dari putaran pertama — setiap pasangan bertemu lagi dengan kandang/tandang tertukar — dengan urutan putaran dibalik, supaya pergantian kandang/tandang tetap terjaga di perbatasan kedua putaran.
- **Tanggal opsional.** `--mulai YYYY-MM-DD` memberi tanggal putaran pertama; putaran berikutnya berjarak `--jeda-hari` hari (bawaan 7). Tanpa `--mulai`, pertandingan tidak bertanggal.

### Membuat liga baru dan menambah tim

```bash
$ python3 -m ligakita buat --nama "Liga Voli RT 05" --olahraga Voli --musim 2026 voli.liga.json
Liga 'Liga Voli RT 05' (Voli, musim 2026) dibuat: voli.liga.json

$ python3 -m ligakita tambah-tim voli.liga.json "Tim Merah" --kota Jakarta --pelatih Andi
Tim 'Tim Merah' ditambahkan ke liga 'Liga Voli RT 05'. Kota: Jakarta. Pelatih: Andi.

$ python3 -m ligakita daftar-tim voli.liga.json
Tim peserta Liga Voli RT 05 (1 tim):
  1. Tim Merah (Jakarta, pelatih Andi)

$ python3 -m ligakita hapus-tim voli.liga.json "Tim Merah"
Tim 'Tim Merah' dihapus dari liga 'Liga Voli RT 05'.
```

### Aturan yang dijaga program

Tim duplikat ditolak tanpa memandang besar-kecil huruf:

```bash
$ python3 -m ligakita tambah-tim voli.liga.json "tim merah"
Tim 'tim merah' sudah ada di liga ini.
```

Berkas liga yang tidak ditemukan dijawab dengan pesan ramah, bukan jejak error Python:

```bash
$ python3 -m ligakita info tidak-ada.liga.json
Berkas liga 'tidak-ada.liga.json' tidak ditemukan. Buat dulu dengan 'ligakita buat'.
```

## Format data

Berkas liga adalah JSON biasa (indent 2), jadi bisa dibuka dengan editor teks apa pun:

```json
{
  "nama": "Liga Futsal Antar-Kelas 2026/2027",
  "olahraga": "Futsal",
  "musim": "2026/2027",
  "tim": [
    {
      "id": "garuda-fc",
      "nama": "Garuda FC",
      "kota": "Jakarta",
      "pelatih": "Budi Santoso"
    }
  ],
  "pertandingan": [
    {
      "id": 1,
      "putaran": 1,
      "kandang": "banteng-muda",
      "tandang": "garuda-fc",
      "tanggal": "2027-01-04",
      "gol_kandang": null,
      "gol_tandang": null
    }
  ]
}
```

`kandang` dan `tandang` berisi id tim; `gol_kandang`/`gol_tandang` bernilai `null` selama pertandingan belum dimainkan.

## Menjalankan test

```bash
python3 -m unittest discover -s tests
```

**51 test lolos** (21 test Day-1 + 30 test jadwal). Yang diuji: tambah tim (duplikat tak peka huruf dan nama kosong ditolak), cari tim (tak peka huruf, berdasarkan id), hapus tim (berhasil, tidak ditemukan, dan sudah dijadwalkan ditolak), status pertandingan selesai, konversi liga ke/dari dict, simpan/muat JSON bulat-balik, berkas hilang dan JSON rusak, serta jadwal round-robin: setiap pasangan bertemu tepat sekali, tidak ada tim bermain dua kali dalam satu putaran, bye tepat satu dan bergilir untuk tim ganjil, selisih kandang-tandang paling banyak 1 (tepat 0 untuk 2 putaran), tidak ada rentetan kandang/tandang 3 kali beruntun, putaran kedua cermin dengan urutan dibalik, tanggal dan jeda antarputaran, penolakan jadwal ulang tanpa `--timpa` maupun bila sudah ada laga selesai, dan filter `jadwal` per putaran/tim.

## Checklist Day-1

- [x] Model inti liga, tim, dan pertandingan
- [x] Penyimpanan JSON (simpan/muat, pesan error ramah)
- [x] CLI dasar: buat liga, kelola tim, info
- [x] Unit test model + penyimpanan (21 test lolos)
- [x] Contoh data liga futsal 6 tim
- [x] README lengkap Day-1

## Checklist Day-2

- [x] Mesin jadwal round-robin (metode lingkaran, bye tim ganjil)
- [x] Kandang/tandang seimbang dan bergantian (rentetan maksimal 2)
- [x] Opsi 2 putaran kandang-tandang (cermin, urutan putaran dibalik)
- [x] Tanggal mulai + jeda hari antarputaran
- [x] CLI `buat-jadwal` + `jadwal` (filter putaran/tim)
- [x] Unit test jadwal + CLI jadwal (51 test lolos total)
- [x] Contoh liga futsal terjadwal (15 laga mulai 2027-01-04)
- [x] README lengkap Day-2

## Roadmap (rencana, bukan janji)

- **Day-3:** Catat hasil pertandingan + klasemen (poin, selisih gol, head-to-head) + pencetak gol terbanyak.
- **Day-4:** Laporan + ekspor CSV + dokumentasi final v0.2.0.

## Lisensi

MIT — lihat `LICENSE`.
