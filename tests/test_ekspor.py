"""Unit test Day-4: ekspor CSV dan CLI ekspor."""

import contextlib
import csv
import io
import os
import tempfile
import unittest

from ligakita.cli import main
from ligakita.ekspor import buat_csv, csv_jadwal, csv_klasemen, csv_top_skor
from ligakita.model import Liga, Pertandingan
from ligakita.penyimpanan import muat, simpan

CONTOH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "contoh", "liga-futsal.liga.json")

HEADER_KLASEMEN = ("peringkat,tim,main,menang,seri,kalah,gol_masuk,"
                   "gol_kebobolan,selisih_gol,poin")
HEADER_JADWAL = ("id,putaran,tanggal,kandang,tandang,gol_kandang,"
                 "gol_tandang,status,pencetak_gol")
HEADER_TOP_SKOR = "peringkat,pemain,tim,gol,rincian_per_tim"


def _jalankan(argv: list[str]) -> tuple[int, str, str]:
    keluar, galat = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(keluar), contextlib.redirect_stderr(galat):
        kode = main(argv)
    return kode, keluar.getvalue(), galat.getvalue()


def _baris(teks_csv: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(teks_csv)))


class TestCsvContoh(unittest.TestCase):
    """CSV atas contoh liga futsal yang disertakan repositori."""

    @classmethod
    def setUpClass(cls):
        cls.liga = muat(CONTOH)

    def test_klasemen_header_dan_baris(self):
        teks = csv_klasemen(self.liga)
        self.assertEqual(teks.splitlines()[0], HEADER_KLASEMEN)
        baris = _baris(teks)
        self.assertEqual(len(baris), 1 + 6)
        self.assertEqual(baris[1],
                         ["1", "Elang Muda", "1", "1", "0", "0",
                          "3", "1", "2", "3"])
        self.assertEqual(baris[2],
                         ["2", "Singa Timur", "1", "1", "0", "0",
                          "2", "1", "1", "3"])
        self.assertEqual(baris[6][1], "Rajawali FC")

    def test_jadwal_header_dan_baris(self):
        teks = csv_jadwal(self.liga)
        self.assertEqual(teks.splitlines()[0], HEADER_JADWAL)
        baris = _baris(teks)
        self.assertEqual(len(baris), 1 + 15)
        self.assertEqual(baris[1][:8],
                         ["1", "1", "2027-01-04", "Banteng Muda",
                          "Garuda FC", "2", "2", "selesai"])
        self.assertIn("Andi (Garuda FC)", baris[1][8])

    def test_jadwal_belum_dimainkan_skor_kosong(self):
        baris = _baris(csv_jadwal(self.liga))
        belum = baris[4]  # pertandingan #4, putaran 2
        self.assertEqual(belum[:5],
                         ["4", "2", "2027-01-11", "Elang Muda",
                          "Banteng Muda"])
        self.assertEqual(belum[5], "")
        self.assertEqual(belum[6], "")
        self.assertEqual(belum[7], "belum dimainkan")
        self.assertEqual(belum[8], "")
        for baris_belum in baris[4:]:
            self.assertEqual(baris_belum[7], "belum dimainkan")

    def test_top_skor_header_dan_baris(self):
        teks = csv_top_skor(self.liga)
        self.assertEqual(teks.splitlines()[0], HEADER_TOP_SKOR)
        baris = _baris(teks)
        self.assertEqual(baris[1],
                         ["1", "Andi", "Garuda FC", "2", "Garuda FC: 2"])
        self.assertEqual(baris[2],
                         ["2", "Bima", "Elang Muda", "2", "Elang Muda: 2"])
        self.assertEqual(baris[3],
                         ["3", "Rudi", "Singa Timur", "2", "Singa Timur: 2"])

    def test_buat_csv_semua_jenis(self):
        self.assertEqual(buat_csv(self.liga, "klasemen"),
                         csv_klasemen(self.liga))
        self.assertEqual(buat_csv(self.liga, "jadwal"),
                         csv_jadwal(self.liga))
        self.assertEqual(buat_csv(self.liga, "top-skor"),
                         csv_top_skor(self.liga))


class TestCsvKeadaanKhusus(unittest.TestCase):
    def test_liga_kosong_hanya_header(self):
        liga = Liga(nama="Liga Kosong", olahraga="Futsal", musim="2026/2027")
        self.assertEqual(csv_klasemen(liga), HEADER_KLASEMEN + "\n")
        self.assertEqual(csv_jadwal(liga), HEADER_JADWAL + "\n")
        self.assertEqual(csv_top_skor(liga), HEADER_TOP_SKOR + "\n")

    def test_nama_berkoma_dan_berkutip_terbaca_balik(self):
        liga = Liga(nama="Liga Uji", olahraga="Futsal", musim="2026/2027")
        liga.tambah_tim('Tim, "Hebat"')
        liga.tambah_tim("Lawan")
        liga.pertandingan = [Pertandingan(
            id=1, putaran=1, kandang='tim,-"hebat"', tandang="lawan",
            gol_kandang=1, gol_tandang=0,
            pencetak=[{"nama": 'Andi, "Bintang"', "tim": 'tim,-"hebat"'}])]
        # Di berkas mentah, nama berkoma/kutip harus dikutip (kutip digandakan).
        self.assertIn('"Tim, ""Hebat"""', csv_klasemen(liga))
        # Dan terbaca balik persis oleh modul csv.
        self.assertEqual(_baris(csv_klasemen(liga))[1][1], 'Tim, "Hebat"')
        self.assertEqual(_baris(csv_jadwal(liga))[1][3], 'Tim, "Hebat"')
        self.assertIn('Andi, "Bintang"', _baris(csv_jadwal(liga))[1][8])
        baris_top = _baris(csv_top_skor(liga))[1]
        self.assertEqual(baris_top[1], 'Andi, "Bintang"')
        self.assertEqual(baris_top[2], 'Tim, "Hebat"')

    def test_jenis_tidak_dikenal_value_error(self):
        liga = Liga(nama="Liga Uji", olahraga="Futsal", musim="2026/2027")
        for jenis in ("pemain", "", "KLASEMEN"):
            with self.assertRaises(ValueError, msg=jenis):
                buat_csv(liga, jenis)


class TestCliEkspor(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.berkas = os.path.join(self._tmp.name, "liga.liga.json")
        liga = Liga(nama="Liga Futsal Uji", olahraga="Futsal",
                    musim="2026/2027")
        liga.tambah_tim("Garuda FC")
        liga.tambah_tim("Elang Muda")
        liga.pertandingan = [Pertandingan(
            id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda",
            gol_kandang=2, gol_tandang=1,
            pencetak=[{"nama": "Andi", "tim": "garuda-fc"},
                      {"nama": "Budi", "tim": "garuda-fc"},
                      {"nama": "Citra", "tim": "elang-muda"}])]
        simpan(liga, self.berkas)

    def tearDown(self):
        self._tmp.cleanup()

    def test_stdout_semua_jenis(self):
        for jenis, header in (("klasemen", HEADER_KLASEMEN),
                              ("jadwal", HEADER_JADWAL),
                              ("top-skor", HEADER_TOP_SKOR)):
            kode, keluar, _ = _jalankan(
                ["ekspor", self.berkas, "--jenis", jenis])
            self.assertEqual(kode, 0, jenis)
            self.assertEqual(keluar.splitlines()[0], header, jenis)
            self.assertEqual(keluar, buat_csv(muat(self.berkas), jenis))

    def test_ke_menulis_berkas(self):
        tujuan = os.path.join(self._tmp.name, "klasemen.csv")
        kode, keluar, _ = _jalankan(
            ["ekspor", self.berkas, "--jenis", "klasemen",
             "--ke", tujuan])
        self.assertEqual(kode, 0)
        self.assertIn(f"Ekspor klasemen ditulis ke {tujuan}.", keluar)
        with open(tujuan, encoding="utf-8") as f:
            self.assertEqual(f.read(), csv_klasemen(muat(self.berkas)))

    def test_berkas_tujuan_sudah_ada_tanpa_timpa_ditolak(self):
        tujuan = os.path.join(self._tmp.name, "jadwal.csv")
        with open(tujuan, "w", encoding="utf-8") as f:
            f.write("isi lama\n")
        kode, _, galat = _jalankan(
            ["ekspor", self.berkas, "--jenis", "jadwal", "--ke", tujuan])
        self.assertEqual(kode, 2)
        self.assertIn("sudah ada", galat)
        self.assertIn("--timpa", galat)
        with open(tujuan, encoding="utf-8") as f:
            self.assertEqual(f.read(), "isi lama\n")

    def test_timpa_mengganti(self):
        tujuan = os.path.join(self._tmp.name, "top-skor.csv")
        with open(tujuan, "w", encoding="utf-8") as f:
            f.write("isi lama\n")
        kode, _, _ = _jalankan(
            ["ekspor", self.berkas, "--jenis", "top-skor",
             "--ke", tujuan, "--timpa"])
        self.assertEqual(kode, 0)
        with open(tujuan, encoding="utf-8") as f:
            isi = f.read()
        self.assertNotIn("isi lama", isi)
        self.assertTrue(isi.startswith(HEADER_TOP_SKOR + "\n"))

    def test_direktori_tujuan_tidak_ada(self):
        tujuan = os.path.join(self._tmp.name, "tidak-ada", "klasemen.csv")
        kode, _, galat = _jalankan(
            ["ekspor", self.berkas, "--jenis", "klasemen",
             "--ke", tujuan])
        self.assertEqual(kode, 2)
        self.assertIn("Tidak bisa menulis ekspor klasemen", galat)
        self.assertFalse(os.path.exists(tujuan))

    def test_jenis_salah_exit_2(self):
        keluar, galat = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(keluar), \
                contextlib.redirect_stderr(galat):
            with self.assertRaises(SystemExit) as ctx:
                main(["ekspor", self.berkas, "--jenis", "pemain"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
