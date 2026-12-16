# LigaKita

Manajemen liga olahraga amatir Indonesia: jadwal round-robin, klasemen, dan statistik pemain — lewat CLI offline berbahasa Indonesia.

**Versi: 0.2.0** (Day-4, rilis final)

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
| `ligakita jadwal berkas [--putaran N] [--tim "Nama Tim"] [--selesai \| --belum]` | Tampilkan jadwal (dengan nomor `#id` pertandingan), bisa disaring per putaran, per tim, atau status selesai/belum. |
| `ligakita catat-hasil berkas ID SKOR [--pencetak "Nama=Tim; ..."] [--koreksi]` | Catat skor pertandingan (mis. `3-1`), opsional beserta pencetak golnya. |
| `ligakita klasemen berkas` | Tampilkan klasemen: poin, selisih gol, gol masuk, head-to-head. |
| `ligakita top-skor berkas [--batas N]` | Tampilkan pencetak gol terbanyak (bawaan 10 pemain). |
| `ligakita laporan berkas [--ke berkas.md] [--timpa]` | Buat laporan Markdown siap dibagikan (klasemen, hasil, jadwal berikutnya, pencetak gol terbanyak). |
| `ligakita ekspor berkas --jenis klasemen\|jadwal\|top-skor [--ke berkas.csv] [--timpa]` | Ekspor klasemen, jadwal, atau pencetak gol terbanyak ke CSV. |
| `ligakita info berkas` | Tampilkan ringkasan liga, termasuk jumlah pertandingan selesai. |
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
| `--selesai` | `jadwal` | Tampilkan pertandingan yang sudah selesai saja (bisa digabung `--putaran`/`--tim`, tidak bisa dengan `--belum`). |
| `--belum` | `jadwal` | Tampilkan pertandingan yang belum dimainkan saja (bisa digabung `--putaran`/`--tim`, tidak bisa dengan `--selesai`). |
| `--pencetak "Nama=Tim; ..."` | `catat-hasil` | Pencetak gol, dipisah titik koma (opsional; jumlahnya per tim harus sama persis dengan gol tim itu). |
| `--koreksi` | `catat-hasil` | Ganti hasil yang sudah tercatat sebelumnya. |
| `--batas N` | `top-skor` | Jumlah pemain yang ditampilkan (bawaan 10, minimal 1). |
| `--ke berkas.md` | `laporan` | Tulis laporan ke berkas ini (bawaan: tampilkan di layar). |
| `--jenis klasemen\|jadwal\|top-skor` | `ekspor` | Data yang diekspor ke CSV (wajib). |
| `--ke berkas.csv` | `ekspor` | Tulis CSV ke berkas ini (bawaan: tampilkan di layar). |
| `--timpa` | `laporan`, `ekspor` | Ganti berkas tujuan bila sudah ada (tanpa flag ini, berkas yang sudah ada ditolak). |
| `--version` | — | Tampilkan versi program. |

Kode keluar: `0` bila perintah berhasil, `2` bila ada kesalahan (misalnya berkas liga tidak ditemukan, tim sudah ada, atau nama tim kosong).

## Contoh pemakaian

Repositori ini menyertakan contoh liga siap pakai: `contoh/liga-futsal.liga.json` — "Liga Futsal Antar-Kelas 2026/2027" (Futsal, musim 2026/2027) dengan 6 tim, 15 pertandingan terjadwal, dan hasil putaran 1 yang sudah terisi (skor + pencetak gol), jadi klasemen dan pencetak gol terbanyaknya langsung hidup. Semua keluaran di bawah ini adalah keluaran asli dari perintah yang benar-benar dijalankan atas berkas contoh tersebut (perintah yang mengubah data dijalankan atas salinan sementara, disebutkan di tempatnya).

### Melihat ringkasan liga

```bash
$ python3 -m ligakita info contoh/liga-futsal.liga.json
Liga: Liga Futsal Antar-Kelas 2026/2027
Olahraga: Futsal
Musim: 2026/2027
Tim: 6
Pertandingan: 3 selesai dari 15 (12 belum dimainkan)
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

Contoh liga futsal sudah terjadwal: 15 pertandingan dalam 5 putaran, mulai 2027-01-04 dengan jeda 7 hari antarputaran. Setiap pertandingan ditampilkan dengan nomor `#id`-nya — nomor inilah yang dipakai perintah `catat-hasil`. Pertandingan yang sudah selesai menampilkan skornya. Satu putaran saja:

```bash
$ python3 -m ligakita jadwal contoh/liga-futsal.liga.json --putaran 1
Jadwal Liga Futsal Antar-Kelas 2026/2027:
Putaran 1 (2027-01-04):
  #1 Banteng Muda vs Garuda FC — 2-2
  #2 Elang Muda vs Rajawali FC — 3-1
  #3 Harimau Selatan vs Singa Timur — 1-2
```

Jadwal satu tim saja (tim yang disebut pertama adalah tim kandang):

```bash
$ python3 -m ligakita jadwal contoh/liga-futsal.liga.json --tim "Garuda FC"
Jadwal Liga Futsal Antar-Kelas 2026/2027 — Garuda FC:
Putaran 1 (2027-01-04):
  #1 Banteng Muda vs Garuda FC — 2-2
Putaran 2 (2027-01-11):
  #5 Singa Timur vs Garuda FC
Putaran 3 (2027-01-18):
  #9 Garuda FC vs Rajawali FC
Putaran 4 (2027-01-25):
  #12 Elang Muda vs Garuda FC
Putaran 5 (2027-02-01):
  #14 Garuda FC vs Harimau Selatan
```

Saring berdasarkan status dengan `--selesai` atau `--belum` (bisa digabung dengan `--putaran`/`--tim`, tapi keduanya tidak bisa dipakai bersamaan):

```bash
$ python3 -m ligakita jadwal contoh/liga-futsal.liga.json --selesai
Jadwal Liga Futsal Antar-Kelas 2026/2027 — pertandingan selesai:
Putaran 1 (2027-01-04):
  #1 Banteng Muda vs Garuda FC — 2-2
  #2 Elang Muda vs Rajawali FC — 3-1
  #3 Harimau Selatan vs Singa Timur — 1-2

$ python3 -m ligakita jadwal contoh/liga-futsal.liga.json --belum --putaran 2
Jadwal Liga Futsal Antar-Kelas 2026/2027 — pertandingan belum dimainkan:
Putaran 2 (2027-01-11):
  #4 Elang Muda vs Banteng Muda
  #5 Singa Timur vs Garuda FC
  #6 Rajawali FC vs Harimau Selatan
```

### Mencatat hasil pertandingan

Catat skor dengan nomor `#id` dari keluaran `jadwal`, format `kandang-tandang`. Pencetak gol opsional, ditulis `Nama=Nama Tim` dipisah titik koma — pemain yang mencetak dua gol ditulis dua kali. Berikut ini dijalankan atas salinan sementara berkas contoh:

```bash
$ python3 -m ligakita catat-hasil salinan.liga.json 4 2-1 --pencetak "Bima=Elang Muda; Galih=Elang Muda; Raka=Banteng Muda"
Hasil dicatat: Elang Muda 2-1 Banteng Muda (pertandingan #4, putaran 2).
Pencetak gol: Bima (Elang Muda), Galih (Elang Muda), Raka (Banteng Muda).
```

Hasil yang sudah tercatat tidak bisa ditimpa begitu saja — harus dinyatakan eksplisit dengan `--koreksi`:

```bash
$ python3 -m ligakita catat-hasil salinan.liga.json 4 2-1
Pertandingan #4 sudah tercatat 2-1. Pakai --koreksi bila memang mau mengubahnya.
```

Bila pencetak gol diisi, jumlahnya per tim harus sama persis dengan gol tim itu, dan pencetaknya harus dari tim yang bertanding — supaya statistik pencetak gol tidak pernah bohong:

```bash
$ python3 -m ligakita catat-hasil salinan.liga.json 5 2-0 --pencetak "Rudi=Singa Timur"
Pencetak gol Singa Timur ada 1, padahal golnya 2. Lengkapi atau kosongkan sekalian.
```

**Koreksi dan pencetak gol.** Saat `--koreksi` tanpa `--pencetak`, daftar pencetak gol lama dipertahankan bila jumlahnya per tim masih cocok dengan skor baru. Bila skor berubah sehingga pencetak lama tidak lagi cocok, koreksi **ditolak** dan data lama tidak diubah — sertakan `--pencetak` lengkap untuk skor baru itu (atau `--pencetak ""` bila memang mau mengosongkan pencetak golnya):

```bash
$ python3 -m ligakita catat-hasil salinan.liga.json 1 3-2 --koreksi
Koreksi ditolak: pencetak gol lama pertandingan #1 tidak cocok dengan skor baru 3-2, jadi tidak bisa dipertahankan. Sertakan --pencetak lengkap untuk skor baru itu. Data lama tidak diubah.

$ python3 -m ligakita catat-hasil salinan.liga.json 1 2-2 --koreksi
Hasil dicatat: Banteng Muda 2-2 Garuda FC (pertandingan #1, putaran 1).
Pencetak gol: Raka (Banteng Muda), Dimas (Banteng Muda), Andi (Garuda FC), Andi (Garuda FC).
```

### Melihat klasemen

Klasemen dihitung dari pertandingan yang sudah selesai saja:

```bash
$ python3 -m ligakita klasemen contoh/liga-futsal.liga.json
Klasemen Liga Futsal Antar-Kelas 2026/2027 (3 dari 15 pertandingan selesai):
   #  Tim               M Mn  S  K  GM  GK   SG Poin
   1  Elang Muda        1  1  0  0   3   1   +2    3
   2  Singa Timur       1  1  0  0   2   1   +1    3
   3  Banteng Muda      1  0  1  0   2   2   +0    1
   4  Garuda FC         1  0  1  0   2   2   +0    1
   5  Harimau Selatan   1  0  0  1   1   2   -1    0
   6  Rajawali FC       1  0  0  1   1   3   -2    0
M=main Mn=menang S=seri K=kalah GM=gol masuk GK=gol kebobolan SG=selisih gol. Seri poin diurutkan selisih gol, gol masuk, lalu head-to-head.
```

Aturan urutan klasemen, dari yang paling menentukan:

1. **Poin** — menang 3, seri 1, kalah 0.
2. **Selisih gol** keseluruhan.
3. **Gol memasukkan** keseluruhan.
4. **Head-to-head** di antara tim yang masih seri persis: poin, selisih gol, lalu gol memasukkan pada laga sesama tim yang seri itu saja.
5. **Nama tim** (A-Z), supaya urutan selalu pasti.

### Melihat pencetak gol terbanyak

```bash
$ python3 -m ligakita top-skor contoh/liga-futsal.liga.json --batas 3
Pencetak gol terbanyak Liga Futsal Antar-Kelas 2026/2027 (8 pemain tercatat):
   #  Pemain  Tim          Gol
   1  Andi  Garuda FC      2
   2  Bima  Elang Muda     2
   3  Rudi  Singa Timur    2
Nama pemain tidak peka huruf besar/kecil. Pemain pindah tim ditampilkan dengan tim bergol terbanyak (seri: tim gol terakhirnya).
```

Tanpa `--batas`, ditampilkan 10 pemain teratas. Nama pemain tidak peka huruf besar/kecil dan spasi berlebih ("Andi", "andi", dan "ANDI" adalah pemain yang sama; ejaan pertama yang ditampilkan). Pemain yang pindah tim golnya tetap tercatat untuk tim saat ia mencetak gol itu; tim yang ditampilkan adalah tim dengan gol terbanyak untuk pemain itu (seri: tim tempat gol terakhirnya dicetak), dengan rincian gol untuk tim lain ditampilkan di sampingnya. Urutan: gol terbanyak dulu, seri diurutkan nama pemain (A-Z).

### Laporan Markdown siap dibagikan

Perintah `laporan` merangkum seluruh liga dalam satu dokumen Markdown: identitas liga, tabel klasemen, hasil pertandingan per putaran beserta pencetak golnya, jadwal berikutnya, dan pencetak gol terbanyak. Cocok ditempel ke grup WhatsApp, ditempel di papan pengumuman, atau disimpan sebagai arsip musim. Berikut potongan awal laporan atas berkas contoh (laporan lengkapnya tersimpan di `contoh/laporan.md`):

```bash
$ python3 -m ligakita laporan contoh/liga-futsal.liga.json
# Liga Futsal Antar-Kelas 2026/2027

- Olahraga: Futsal
- Musim: 2026/2027
- Tim peserta: 6
- Pertandingan: 3 selesai dari 15 (12 belum dimainkan)

## Klasemen

| # | Tim | M | Mn | S | K | GM | GK | SG | Poin |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Elang Muda | 1 | 1 | 0 | 0 | 3 | 1 | +2 | 3 |
| 2 | Singa Timur | 1 | 1 | 0 | 0 | 2 | 1 | +1 | 3 |
| 3 | Banteng Muda | 1 | 0 | 1 | 0 | 2 | 2 | +0 | 1 |
| 4 | Garuda FC | 1 | 0 | 1 | 0 | 2 | 2 | +0 | 1 |
| 5 | Harimau Selatan | 1 | 0 | 0 | 1 | 1 | 2 | -1 | 0 |
| 6 | Rajawali FC | 1 | 0 | 0 | 1 | 1 | 3 | -2 | 0 |

_M=main, Mn=menang, S=seri, K=kalah, GM=gol masuk, GK=gol kebobolan, SG=selisih gol. Seri poin diurutkan selisih gol, gol masuk, lalu head-to-head._

## Hasil pertandingan

```

Di bawah potongan itu laporan berlanjut dengan bagian Hasil pertandingan (putaran 1 beserta pencetak golnya), Jadwal berikutnya (putaran 2-5), dan Pencetak gol terbanyak (8 pemain), ditutup baris _Dibuat dengan LigaKita._

Tanpa `--ke`, laporan tampil di layar. Dengan `--ke`, laporan ditulis ke berkas; berkas tujuan yang sudah ada tidak ditimpa begitu saja — harus dinyatakan eksplisit dengan `--timpa`:

```bash
$ python3 -m ligakita laporan contoh/liga-futsal.liga.json --ke laporan.md
Laporan ditulis ke laporan.md.

$ python3 -m ligakita laporan contoh/liga-futsal.liga.json --ke laporan.md
Berkas 'laporan.md' sudah ada. Pakai --timpa untuk menggantinya.
```

### Ekspor CSV

Perintah `ekspor` mengeluarkan data liga sebagai CSV (header berbahasa Indonesia) yang bisa dibuka di spreadsheet, dengan `--jenis klasemen`, `--jenis jadwal`, atau `--jenis top-skor`. Seperti `laporan`, tanpa `--ke` hasilnya tampil di layar, dan berkas tujuan yang sudah ada hanya diganti bila `--timpa` dinyatakan. Hasil ekspor atas berkas contoh tersimpan di `contoh/klasemen.csv`, `contoh/jadwal.csv`, dan `contoh/top-skor.csv`.

Klasemen:

```bash
$ python3 -m ligakita ekspor contoh/liga-futsal.liga.json --jenis klasemen
peringkat,tim,main,menang,seri,kalah,gol_masuk,gol_kebobolan,selisih_gol,poin
1,Elang Muda,1,1,0,0,3,1,2,3
2,Singa Timur,1,1,0,0,2,1,1,3
3,Banteng Muda,1,0,1,0,2,2,0,1
4,Garuda FC,1,0,1,0,2,2,0,1
5,Harimau Selatan,1,0,0,1,1,2,-1,0
6,Rajawali FC,1,0,0,1,1,3,-2,0
```

Jadwal (potongan: 3 pertandingan selesai putaran 1 dan pertandingan pertama yang belum dimainkan; berkas lengkapnya 15 baris di `contoh/jadwal.csv`):

```bash
$ python3 -m ligakita ekspor contoh/liga-futsal.liga.json --jenis jadwal
id,putaran,tanggal,kandang,tandang,gol_kandang,gol_tandang,status,pencetak_gol
1,1,2027-01-04,Banteng Muda,Garuda FC,2,2,selesai,Raka (Banteng Muda); Dimas (Banteng Muda); Andi (Garuda FC); Andi (Garuda FC)
2,1,2027-01-04,Elang Muda,Rajawali FC,3,1,selesai,Bima (Elang Muda); Bima (Elang Muda); Galih (Elang Muda); Yoga (Rajawali FC)
3,1,2027-01-04,Harimau Selatan,Singa Timur,1,2,selesai,Rizky (Harimau Selatan); Rudi (Singa Timur); Rudi (Singa Timur)
4,2,2027-01-11,Elang Muda,Banteng Muda,,,belum dimainkan,
```

Pencetak gol terbanyak:

```bash
$ python3 -m ligakita ekspor contoh/liga-futsal.liga.json --jenis top-skor
peringkat,pemain,tim,gol,rincian_per_tim
1,Andi,Garuda FC,2,Garuda FC: 2
2,Bima,Elang Muda,2,Elang Muda: 2
3,Rudi,Singa Timur,2,Singa Timur: 2
4,Dimas,Banteng Muda,1,Banteng Muda: 1
5,Galih,Elang Muda,1,Elang Muda: 1
6,Raka,Banteng Muda,1,Banteng Muda: 1
7,Rizky,Harimau Selatan,1,Harimau Selatan: 1
8,Yoga,Rajawali FC,1,Rajawali FC: 1
```

Nama tim atau pemain yang mengandung koma/tanda kutip dikutip dengan benar mengikuti aturan CSV, jadi berkasnya selalu terbaca utuh oleh spreadsheet. Pertandingan yang belum dimainkan tampil dengan kolom gol kosong dan status `belum dimainkan`.

### Membuat jadwal

Jadwal yang sudah ada tidak ditimpa begitu saja — harus dinyatakan eksplisit dengan `--timpa`, dan bila sudah ada pertandingan yang selesai (sudah ada skornya), jadwal tidak bisa dibuat ulang sama sekali supaya skor tidak hilang. Contoh liga futsal putaran 1-nya sudah terisi hasil, jadi atas salinannya pun ditolak:

```bash
$ python3 -m ligakita buat-jadwal salinan.liga.json --timpa
Jadwal tidak bisa dibuat ulang: sudah ada pertandingan yang selesai dan skornya tercatat.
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
      "gol_kandang": 2,
      "gol_tandang": 2,
      "pencetak": [
        {
          "nama": "Raka",
          "tim": "banteng-muda"
        }
      ]
    }
  ]
}
```

`kandang` dan `tandang` berisi id tim; `gol_kandang`/`gol_tandang` bernilai `null` selama pertandingan belum dimainkan. `pencetak` adalah daftar pencetak gol (`nama` pemain + id `tim`-nya; contoh di atas dipotong — pertandingan #1 contoh sebenarnya punya 4 pencetak). Berkas lama dari sebelum ada pencetak gol (tanpa field `pencetak`) tetap terbaca.

## Menjalankan test

```bash
python3 -m unittest discover -s tests
```

**118 test lolos** (21 test Day-1 + 30 test jadwal + 39 test Day-3 + 28 test Day-4). Yang diuji: tambah tim (duplikat tak peka huruf dan nama kosong ditolak), cari tim (tak peka huruf, berdasarkan id), hapus tim (berhasil, tidak ditemukan, dan sudah dijadwalkan ditolak), status pertandingan selesai, konversi liga ke/dari dict, simpan/muat JSON bulat-balik, berkas hilang dan JSON rusak, jadwal round-robin (setiap pasangan bertemu tepat sekali, tidak ada tim bermain dua kali dalam satu putaran, bye tepat satu dan bergilir untuk tim ganjil, selisih kandang-tandang paling banyak 1 — tepat 0 untuk 2 putaran, tidak ada rentetan kandang/tandang 3 kali beruntun, putaran kedua cermin dengan urutan dibalik, tanggal dan jeda antarputaran, penolakan jadwal ulang tanpa `--timpa` maupun bila sudah ada laga selesai, filter `jadwal` per putaran/tim), serta fitur Day-3: catat hasil (skor negatif/bukan bilangan bulat, id tidak ada, dan hasil yang sudah tercatat ditolak; `--koreksi` mengganti; pencetak gol jumlah tak cocok dan tim salah ditolak; data lama tanpa pencetak tetap terbaca), regresi koreksi tanpa `--pencetak` (pencetak lama dipertahankan bila jumlahnya cocok, koreksi ditolak tanpa menghapus apa pun bila skor berubah, `--pencetak ""` eksplisit memang mengosongkan), klasemen (poin/selisih gol/gol masuk, head-to-head memecah seri persis, laga belum selesai diabaikan), pencetak gol terbanyak (agregasi tak peka huruf/spasi, urutan, batas, pemain pindah tim), dan CLI terkait (`catat-hasil`, `klasemen`, `top-skor`, `info`, filter `jadwal --selesai`/`--belum`), serta fitur Day-4: laporan Markdown (identitas, klasemen, hasil per putaran + pencetak gol, jadwal berikutnya, pencetak gol terbanyak, liga kosong, musim tuntas, nama berisi tanda pipa, pemain pindah tim) dan ekspor CSV klasemen/jadwal/top-skor (header persis, pertandingan belum dimainkan, nama berkoma/kutip terbaca balik, liga kosong hanya header), termasuk CLI `laporan`/`ekspor` (`--ke`, penolakan berkas tujuan yang sudah ada tanpa `--timpa` dengan isi lama utuh, `--timpa`, direktori tujuan hilang, `--jenis` salah).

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

## Checklist Day-3

- [x] Catat hasil pertandingan + pencetak gol (CLI `catat-hasil`, `--pencetak`, `--koreksi`)
- [x] Koreksi tanpa `--pencetak` tidak menghapus pencetak gol lama (ditolak bila skor berubah)
- [x] Klasemen (poin, selisih gol, gol masuk, head-to-head) + CLI `klasemen`
- [x] Pencetak gol terbanyak + CLI `top-skor` (`--batas`)
- [x] Info jumlah pertandingan selesai + filter `jadwal --selesai`/`--belum`
- [x] Unit test Day-3 (90 test lolos total)
- [x] Contoh liga futsal putaran 1 terisi hasil + pencetak gol
- [x] README lengkap Day-3

## Checklist Day-4

- [x] Laporan Markdown siap dibagikan (CLI `laporan`, `--ke`, `--timpa`)
- [x] Ekspor CSV klasemen, jadwal, dan top-skor (CLI `ekspor`, `--jenis`, `--ke`, `--timpa`)
- [x] Unit test Day-4 (118 test lolos total)
- [x] Contoh hasil di `contoh/` (`laporan.md`, `klasemen.csv`, `jadwal.csv`, `top-skor.csv`)
- [x] README lengkap final Day-4

## Roadmap

Roadmap Day-1 sampai Day-4 **tuntas**: model inti + penyimpanan JSON + CLI dasar (Day-1), mesin jadwal round-robin + CLI jadwal (Day-2), catat hasil + klasemen + pencetak gol terbanyak (Day-3), dan laporan Markdown + ekspor CSV + dokumentasi final (Day-4). Tidak ada rencana lanjutan yang dijanjikan.

## Lisensi

MIT — lihat `LICENSE`.
