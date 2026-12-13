# LigaKita

Manajemen liga olahraga amatir Indonesia: jadwal round-robin, klasemen, dan statistik pemain — lewat CLI offline berbahasa Indonesia.

**Versi: 0.1.0** (Day-1)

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
Pertandingan: 0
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
  "musim": "2026/2027",
  "nama": "Liga Futsal Antar-Kelas 2026/2027",
  "olahraga": "Futsal",
  "pertandingan": [],
  "tim": [
    {
      "id": "garuda-fc",
      "kota": "Jakarta",
      "nama": "Garuda FC",
      "pelatih": "Budi Santoso"
    }
  ]
}
```

## Menjalankan test

```bash
python3 -m unittest discover -s tests
```

**21 test lolos** (15 test model + 6 test penyimpanan). Yang diuji: tambah tim (duplikat tak peka huruf dan nama kosong ditolak), cari tim (tak peka huruf, berdasarkan id), hapus tim (berhasil, tidak ditemukan, dan sudah dijadwalkan ditolak), status pertandingan selesai, konversi liga ke/dari dict, simpan/muat JSON bulat-balik, serta berkas hilang dan JSON rusak.

## Checklist Day-1

- [x] Model inti liga, tim, dan pertandingan
- [x] Penyimpanan JSON (simpan/muat, pesan error ramah)
- [x] CLI dasar: buat liga, kelola tim, info
- [x] Unit test model + penyimpanan (21 test lolos)
- [x] Contoh data liga futsal 6 tim
- [x] README lengkap Day-1

## Roadmap (rencana, bukan janji)

- **Day-2:** Mesin jadwal round-robin (putaran, kandang/tandang, tim ganjil → bye) + CLI jadwal.
- **Day-3:** Catat hasil pertandingan + klasemen (poin, selisih gol, head-to-head) + pencetak gol terbanyak.
- **Day-4:** Laporan + ekspor CSV + dokumentasi final v0.2.0.

## Lisensi

MIT — lihat `LICENSE`.
