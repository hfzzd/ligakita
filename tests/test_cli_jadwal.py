"""Unit test CLI buat-jadwal + jadwal LigaKita."""

import contextlib
import io
import os
import tempfile
import unittest

from ligakita.cli import main
from ligakita.model import Liga
from ligakita.penyimpanan import muat, simpan

NAMA_TIM = [
    "Garuda FC",
    "Elang Muda",
    "Singa Timur",
    "Harimau Selatan",
    "Rajawali FC",
    "Banteng Muda",
]


def _jalankan(argv: list[str]) -> tuple[int, str, str]:
    keluar, galat = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(keluar), contextlib.redirect_stderr(galat):
        kode = main(argv)
    return kode, keluar.getvalue(), galat.getvalue()


class TestCliJadwal(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.berkas = os.path.join(self._tmp.name, "liga.liga.json")
        liga = Liga(nama="Liga Futsal Uji", olahraga="Futsal", musim="2026/2027")
        for nama in NAMA_TIM:
            liga.tambah_tim(nama)
        simpan(liga, self.berkas)

    def tearDown(self):
        self._tmp.cleanup()

    def _buat_jadwal(self, *tambahan: str) -> tuple[int, str, str]:
        return _jalankan(["buat-jadwal", self.berkas, *tambahan])

    def test_buat_jadwal_berhasil(self):
        kode, keluar, _ = self._buat_jadwal("--mulai", "2027-01-04")
        self.assertEqual(kode, 0)
        self.assertIn("15 pertandingan", keluar)
        self.assertIn("5 putaran", keluar)
        liga = muat(self.berkas)
        self.assertEqual(len(liga.pertandingan), 15)
        self.assertTrue(all(p.tanggal for p in liga.pertandingan))

    def test_buat_jadwal_dua_putaran(self):
        kode, keluar, _ = self._buat_jadwal("--putaran", "2")
        self.assertEqual(kode, 0)
        self.assertIn("30 pertandingan", keluar)
        self.assertEqual(len(muat(self.berkas).pertandingan), 30)

    def test_buat_jadwal_tanpa_timpa_ditolak(self):
        self.assertEqual(self._buat_jadwal()[0], 0)
        kode, _, galat = self._buat_jadwal()
        self.assertEqual(kode, 2)
        self.assertIn("--timpa", galat)
        self.assertEqual(len(muat(self.berkas).pertandingan), 15)

    def test_buat_jadwal_timpa_berhasil(self):
        self.assertEqual(self._buat_jadwal()[0], 0)
        kode, keluar, _ = self._buat_jadwal("--putaran", "2", "--timpa")
        self.assertEqual(kode, 0)
        self.assertIn("30 pertandingan", keluar)
        self.assertEqual(len(muat(self.berkas).pertandingan), 30)

    def test_buat_jadwal_ditolak_bila_ada_laga_selesai(self):
        self.assertEqual(self._buat_jadwal()[0], 0)
        liga = muat(self.berkas)
        liga.pertandingan[0].gol_kandang = 2
        liga.pertandingan[0].gol_tandang = 1
        simpan(liga, self.berkas)
        kode, _, galat = self._buat_jadwal("--timpa")
        self.assertEqual(kode, 2)
        self.assertIn("selesai", galat)
        # Skor lama tidak hilang.
        liga = muat(self.berkas)
        self.assertEqual(liga.pertandingan[0].gol_kandang, 2)

    def test_tanggal_salah_exit_dua(self):
        kode, _, galat = self._buat_jadwal("--mulai", "04-01-2027")
        self.assertEqual(kode, 2)
        self.assertIn("YYYY-MM-DD", galat)
        self.assertEqual(len(muat(self.berkas).pertandingan), 0)

    def test_jadwal_filter_putaran(self):
        self.assertEqual(self._buat_jadwal("--mulai", "2027-01-04")[0], 0)
        kode, keluar, _ = _jalankan(["jadwal", self.berkas, "--putaran", "1"])
        self.assertEqual(kode, 0)
        self.assertIn("Putaran 1 (2027-01-04):", keluar)
        self.assertNotIn("Putaran 2", keluar)
        self.assertEqual(keluar.count(" vs "), 3)

    def test_jadwal_filter_tim(self):
        self.assertEqual(self._buat_jadwal()[0], 0)
        kode, keluar, _ = _jalankan(["jadwal", self.berkas, "--tim", "Garuda FC"])
        self.assertEqual(kode, 0)
        self.assertIn("Garuda FC", keluar)
        # Garuda FC main sekali per putaran, lima putaran.
        self.assertEqual(keluar.count(" vs "), 5)
        for baris in keluar.splitlines():
            if " vs " in baris:
                self.assertIn("Garuda FC", baris)

    def test_jadwal_putaran_tidak_ada_exit_dua(self):
        self.assertEqual(self._buat_jadwal()[0], 0)
        kode, _, galat = _jalankan(["jadwal", self.berkas, "--putaran", "99"])
        self.assertEqual(kode, 2)
        self.assertIn("tidak ada", galat)

    def test_jadwal_tim_asing_exit_dua(self):
        self.assertEqual(self._buat_jadwal()[0], 0)
        kode, _, galat = _jalankan(["jadwal", self.berkas, "--tim", "Tim Asing"])
        self.assertEqual(kode, 2)
        self.assertIn("tidak ditemukan", galat)

    def test_jadwal_belum_ada(self):
        kode, keluar, _ = _jalankan(["jadwal", self.berkas])
        self.assertEqual(kode, 0)
        self.assertIn("belum punya jadwal", keluar)

    def test_jadwal_bye_tim_ganjil(self):
        berkas = os.path.join(self._tmp.name, "voli.liga.json")
        liga = Liga(nama="Liga Voli Uji", olahraga="Voli", musim="2026/2027")
        for nama in NAMA_TIM[:5]:
            liga.tambah_tim(nama)
        simpan(liga, berkas)
        kode, _, _ = _jalankan(["buat-jadwal", berkas, "--mulai", "2027-01-04"])
        self.assertEqual(kode, 0)
        kode, keluar, _ = _jalankan(["jadwal", berkas])
        self.assertEqual(kode, 0)
        self.assertEqual(keluar.count("libur (bye)"), 5)


if __name__ == "__main__":
    unittest.main()
