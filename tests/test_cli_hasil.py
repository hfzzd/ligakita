"""Unit test CLI Day-3: catat-hasil, klasemen, top-skor, info, filter jadwal."""

import contextlib
import io
import os
import tempfile
import unittest

from ligakita.cli import main
from ligakita.model import Liga, Pertandingan
from ligakita.penyimpanan import muat, simpan


def _jalankan(argv: list[str]) -> tuple[int, str, str]:
    keluar, galat = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(keluar), contextlib.redirect_stderr(galat):
        kode = main(argv)
    return kode, keluar.getvalue(), galat.getvalue()


class TestCliHasil(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.berkas = os.path.join(self._tmp.name, "liga.liga.json")
        liga = Liga(nama="Liga Futsal Uji", olahraga="Futsal", musim="2026/2027")
        for nama in ("Garuda FC", "Elang Muda", "Singa Timur", "Banteng Muda"):
            liga.tambah_tim(nama)
        liga.pertandingan = [
            Pertandingan(id=1, putaran=1, kandang="garuda-fc",
                         tandang="elang-muda", tanggal="2027-01-04"),
            Pertandingan(id=2, putaran=1, kandang="singa-timur",
                         tandang="banteng-muda", tanggal="2027-01-04"),
            Pertandingan(id=3, putaran=2, kandang="garuda-fc",
                         tandang="singa-timur", tanggal="2027-01-11"),
        ]
        simpan(liga, self.berkas)

    def tearDown(self):
        self._tmp.cleanup()

    def _catat(self, *tambahan: str) -> tuple[int, str, str]:
        return _jalankan(["catat-hasil", self.berkas, *tambahan])

    def test_catat_hasil_dengan_pencetak(self):
        kode, keluar, _ = self._catat(
            "1", "2-1", "--pencetak",
            "Andi=Garuda FC; Budi=Garuda FC; Citra=Elang Muda")
        self.assertEqual(kode, 0)
        self.assertIn("Hasil dicatat: Garuda FC 2-1 Elang Muda", keluar)
        self.assertIn("Pencetak gol: Andi (Garuda FC)", keluar)
        laga = muat(self.berkas).pertandingan[0]
        self.assertTrue(laga.selesai)
        self.assertEqual(len(laga.pencetak), 3)

    def test_catat_hasil_format_skor_salah(self):
        for skor in ("2", "dua-satu", "2-", "2-1-0"):
            kode, _, galat = self._catat("1", skor)
            self.assertEqual(kode, 2, skor)
            self.assertIn("tidak sah", galat)

    def test_catat_hasil_id_tidak_ada(self):
        kode, _, galat = self._catat("99", "1-0")
        self.assertEqual(kode, 2)
        self.assertIn("tidak ditemukan", galat)

    def test_catat_ulang_ditolak_lalu_koreksi(self):
        self.assertEqual(self._catat("1", "2-0")[0], 0)
        kode, _, galat = self._catat("1", "1-0")
        self.assertEqual(kode, 2)
        self.assertIn("--koreksi", galat)
        kode, keluar, _ = self._catat("1", "1-0", "--koreksi")
        self.assertEqual(kode, 0)
        self.assertIn("Garuda FC 1-0 Elang Muda", keluar)

    def test_pencetak_tak_cocok_dan_tim_salah_ditolak(self):
        kode, _, _ = self._catat("1", "2-0", "--pencetak", "Andi=Garuda FC")
        self.assertEqual(kode, 2)
        kode, _, galat = self._catat("1", "1-0", "--pencetak", "Dedi=Singa Timur")
        self.assertEqual(kode, 2)
        self.assertIn("harus dari tim yang bertanding", galat)
        kode, _, galat = self._catat("1", "1-0", "--pencetak", "Andi Garuda FC")
        self.assertEqual(kode, 2)
        self.assertIn("tidak sah", galat)
        self.assertFalse(muat(self.berkas).pertandingan[0].selesai)

    def test_koreksi_tanpa_pencetak_regresi_review_pagi(self):
        self._catat("1", "2-1", "--pencetak",
                    "Andi=Garuda FC; Budi=Garuda FC; Citra=Elang Muda")
        # Skor sama tanpa --pencetak: pencetak lama dipertahankan.
        kode, keluar, _ = self._catat("1", "2-1", "--koreksi")
        self.assertEqual(kode, 0)
        self.assertIn("Andi (Garuda FC)", keluar)
        self.assertEqual(len(muat(self.berkas).pertandingan[0].pencetak), 3)
        # Skor berubah tanpa --pencetak: ditolak, berkas tidak berubah.
        kode, _, galat = self._catat("1", "3-1", "--koreksi")
        self.assertEqual(kode, 2)
        self.assertIn("tidak bisa dipertahankan", galat)
        laga = muat(self.berkas).pertandingan[0]
        self.assertEqual((laga.gol_kandang, laga.gol_tandang), (2, 1))
        self.assertEqual(len(laga.pencetak), 3)
        # --pencetak "" eksplisit memang mengosongkan.
        kode, _, _ = self._catat("1", "3-1", "--koreksi", "--pencetak", "")
        self.assertEqual(kode, 0)
        laga = muat(self.berkas).pertandingan[0]
        self.assertEqual((laga.gol_kandang, laga.pencetak), (3, []))

    def test_klasemen_cli(self):
        self._catat("1", "3-1")
        self._catat("2", "0-0")
        kode, keluar, _ = _jalankan(["klasemen", self.berkas])
        self.assertEqual(kode, 0)
        self.assertIn("Klasemen Liga Futsal Uji (2 dari 3 pertandingan selesai)",
                      keluar)
        baris = [b for b in keluar.splitlines() if "Garuda FC" in b]
        self.assertIn("+2", baris[0])
        # Garuda (3 poin) di atas Elang Muda (0 poin).
        self.assertLess(keluar.index("Garuda FC"), keluar.index("Elang Muda"))
        self.assertIn("head-to-head", keluar)

    def test_top_skor_cli_dan_batas(self):
        kode, keluar, _ = _jalankan(["top-skor", self.berkas])
        self.assertEqual(kode, 0)
        self.assertIn("Belum ada pencetak gol", keluar)
        self._catat("1", "2-1", "--pencetak",
                    "Andi=Garuda FC; andi=Garuda FC; Citra=Elang Muda")
        kode, keluar, _ = _jalankan(["top-skor", self.berkas])
        self.assertEqual(kode, 0)
        self.assertIn("Pencetak gol terbanyak Liga Futsal Uji (2 pemain tercatat)",
                      keluar)
        self.assertLess(keluar.index("Andi"), keluar.index("Citra"))
        kode, keluar, _ = _jalankan(["top-skor", self.berkas, "--batas", "1"])
        self.assertEqual(kode, 0)
        self.assertIn("Andi", keluar)
        self.assertNotIn("Citra", keluar)
        kode, _, galat = _jalankan(["top-skor", self.berkas, "--batas", "0"])
        self.assertEqual(kode, 2)
        self.assertIn("Batas top-skor", galat)

    def test_info_jumlah_selesai(self):
        self._catat("1", "1-0")
        kode, keluar, _ = _jalankan(["info", self.berkas])
        self.assertEqual(kode, 0)
        self.assertIn("Pertandingan: 1 selesai dari 3 (2 belum dimainkan)",
                      keluar)

    def test_jadwal_filter_selesai_belum(self):
        self._catat("1", "2-1")
        kode, keluar, _ = _jalankan(["jadwal", self.berkas, "--selesai"])
        self.assertEqual(kode, 0)
        self.assertIn("#1 Garuda FC vs Elang Muda — 2-1", keluar)
        self.assertNotIn("#2", keluar)
        self.assertNotIn("Putaran 2", keluar)
        kode, keluar, _ = _jalankan(["jadwal", self.berkas, "--belum"])
        self.assertEqual(kode, 0)
        self.assertIn("#2 Singa Timur vs Banteng Muda", keluar)
        self.assertIn("#3 Garuda FC vs Singa Timur", keluar)
        self.assertNotIn("#1", keluar)

    def test_jadwal_filter_gabungan_dan_kosong(self):
        self._catat("1", "2-1")
        kode, keluar, _ = _jalankan(
            ["jadwal", self.berkas, "--belum", "--putaran", "1"])
        self.assertEqual(kode, 0)
        self.assertIn("#2", keluar)
        self.assertNotIn("#3", keluar)
        kode, keluar, _ = _jalankan(
            ["jadwal", self.berkas, "--selesai", "--tim", "Singa Timur"])
        self.assertEqual(kode, 0)
        self.assertIn("Tidak ada pertandingan selesai yang cocok", keluar)

    def test_jadwal_selesai_dan_belum_bersamaan_ditolak(self):
        with self.assertRaises(SystemExit) as ctx:
            _jalankan(["jadwal", self.berkas, "--selesai", "--belum"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
