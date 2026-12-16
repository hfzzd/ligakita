"""Unit test Day-4: laporan Markdown dan CLI laporan."""

import contextlib
import io
import os
import tempfile
import unittest

from ligakita.cli import main
from ligakita.laporan import buat_laporan
from ligakita.model import Liga, Pertandingan
from ligakita.penyimpanan import muat, simpan

CONTOH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "contoh", "liga-futsal.liga.json")


def _jalankan(argv: list[str]) -> tuple[int, str, str]:
    keluar, galat = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(keluar), contextlib.redirect_stderr(galat):
        kode = main(argv)
    return kode, keluar.getvalue(), galat.getvalue()


def _liga_kosong() -> Liga:
    return Liga(nama="Liga Kosong", olahraga="Futsal", musim="2026/2027")


class TestLaporanContoh(unittest.TestCase):
    """Laporan atas contoh liga futsal yang disertakan repositori."""

    @classmethod
    def setUpClass(cls):
        cls.laporan = buat_laporan(muat(CONTOH))

    def test_judul_dan_identitas(self):
        self.assertTrue(
            self.laporan.startswith("# Liga Futsal Antar-Kelas 2026/2027\n"))
        self.assertIn("- Olahraga: Futsal", self.laporan)
        self.assertIn("- Musim: 2026/2027", self.laporan)
        self.assertIn("- Tim peserta: 6", self.laporan)
        self.assertIn(
            "- Pertandingan: 3 selesai dari 15 (12 belum dimainkan)",
            self.laporan)

    def test_klasemen_urutan_dan_baris(self):
        self.assertIn("## Klasemen", self.laporan)
        self.assertIn("| # | Tim | M | Mn | S | K | GM | GK | SG | Poin |",
                      self.laporan)
        # Elang (3 poin, SG +2) di atas Singa (3 poin, SG +1).
        self.assertIn("| 1 | Elang Muda | 1 | 1 | 0 | 0 | 3 | 1 | +2 | 3 |",
                      self.laporan)
        self.assertIn("| 2 | Singa Timur | 1 | 1 | 0 | 0 | 2 | 1 | +1 | 3 |",
                      self.laporan)
        self.assertLess(self.laporan.index("Elang Muda"),
                        self.laporan.index("Singa Timur"))

    def test_hasil_putaran_1_dan_pencetak_gol(self):
        self.assertIn("## Hasil pertandingan", self.laporan)
        self.assertIn("### Putaran 1 (2027-01-04)", self.laporan)
        self.assertIn("- Banteng Muda **2-2** Garuda FC", self.laporan)
        self.assertIn("- Elang Muda **3-1** Rajawali FC", self.laporan)
        self.assertIn("- Harimau Selatan **1-2** Singa Timur", self.laporan)
        self.assertIn("pencetak gol: Raka (Banteng Muda)", self.laporan)
        self.assertIn("Andi (Garuda FC), Andi (Garuda FC)", self.laporan)
        self.assertIn("Rudi (Singa Timur), Rudi (Singa Timur)", self.laporan)

    def test_jadwal_berikutnya_putaran_2_sampai_5(self):
        self.assertIn("## Jadwal berikutnya", self.laporan)
        for nomor, tanggal in ((2, "2027-01-11"), (3, "2027-01-18"),
                               (4, "2027-01-25"), (5, "2027-02-01")):
            self.assertIn(f"### Putaran {nomor} ({tanggal})", self.laporan)
        self.assertIn("- Elang Muda vs Banteng Muda", self.laporan)
        self.assertIn("- Singa Timur vs Elang Muda", self.laporan)
        # Putaran 1 sudah selesai, tidak muncul lagi sebagai jadwal.
        bagian_jadwal = self.laporan.split("## Jadwal berikutnya", 1)[1]
        self.assertNotIn("### Putaran 1", bagian_jadwal)

    def test_top_skor(self):
        self.assertIn("## Pencetak gol terbanyak", self.laporan)
        self.assertIn("| 1 | Andi | Garuda FC | 2 |", self.laporan)
        self.assertIn("| 2 | Bima | Elang Muda | 2 |", self.laporan)
        self.assertIn("| 3 | Rudi | Singa Timur | 2 |", self.laporan)


class TestLaporanKeadaanKhusus(unittest.TestCase):
    def test_liga_kosong_pesan_ramah_tiap_bagian(self):
        laporan = buat_laporan(_liga_kosong())
        self.assertIn("# Liga Kosong", laporan)
        self.assertIn("Belum ada tim peserta.", laporan)
        self.assertIn("Belum ada pertandingan yang selesai.", laporan)
        self.assertIn("Belum ada jadwal pertandingan.", laporan)
        self.assertIn("Belum ada pencetak gol tercatat.", laporan)

    def test_musim_tuntas(self):
        liga = _liga_kosong()
        liga.tambah_tim("Garuda FC")
        liga.tambah_tim("Elang Muda")
        liga.pertandingan = [Pertandingan(
            id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda",
            gol_kandang=1, gol_tandang=0,
            pencetak=[{"nama": "Andi", "tim": "garuda-fc"}])]
        laporan = buat_laporan(liga)
        self.assertIn("Semua pertandingan sudah selesai. Musim tuntas!",
                      laporan)
        self.assertIn("Musim tuntas", laporan)

    def test_escape_pipa_pada_nama_tim(self):
        liga = _liga_kosong()
        liga.tambah_tim("Tim | Hebat")
        liga.tambah_tim("Lawan")
        liga.pertandingan = [Pertandingan(
            id=1, putaran=1, kandang="tim-|-hebat", tandang="lawan",
            gol_kandang=1, gol_tandang=0,
            pencetak=[{"nama": "Andi | Bintang", "tim": "tim-|-hebat"}])]
        laporan = buat_laporan(liga)
        self.assertIn("Tim \\| Hebat", laporan)
        self.assertIn("Andi \\| Bintang", laporan)
        # Pipa mentah tidak boleh merusak sel tabel klasemen.
        baris_klasemen = [b for b in laporan.splitlines()
                          if "Tim" in b and "Hebat" in b and b.startswith("|")]
        self.assertTrue(baris_klasemen)
        for baris in baris_klasemen:
            self.assertNotIn("| Hebat", baris.replace("\\|", ""))

    def test_pemain_pindah_tim_rincian_juga(self):
        liga = _liga_kosong()
        for nama in ("Garuda FC", "Elang Muda", "Singa Timur"):
            liga.tambah_tim(nama)
        liga.pertandingan = [
            Pertandingan(id=1, putaran=1, kandang="garuda-fc",
                         tandang="elang-muda", gol_kandang=2, gol_tandang=0,
                         pencetak=[{"nama": "Andi", "tim": "garuda-fc"},
                                   {"nama": "Andi", "tim": "garuda-fc"}]),
            Pertandingan(id=2, putaran=2, kandang="singa-timur",
                         tandang="elang-muda", gol_kandang=1, gol_tandang=0,
                         pencetak=[{"nama": "Andi", "tim": "singa-timur"}]),
        ]
        laporan = buat_laporan(liga)
        self.assertIn(
            "| 1 | Andi | Garuda FC (juga 1 gol untuk Singa Timur) | 3 |",
            laporan)


class TestCliLaporan(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.berkas = os.path.join(self._tmp.name, "liga.liga.json")
        liga = Liga(nama="Liga Futsal Uji", olahraga="Futsal",
                    musim="2026/2027")
        liga.tambah_tim("Garuda FC")
        liga.tambah_tim("Elang Muda")
        liga.pertandingan = [Pertandingan(
            id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda")]
        simpan(liga, self.berkas)

    def tearDown(self):
        self._tmp.cleanup()

    def test_stdout(self):
        kode, keluar, _ = _jalankan(["laporan", self.berkas])
        self.assertEqual(kode, 0)
        self.assertTrue(keluar.startswith("# Liga Futsal Uji\n"))
        self.assertIn("## Klasemen", keluar)

    def test_ke_menulis_berkas(self):
        tujuan = os.path.join(self._tmp.name, "laporan.md")
        kode, keluar, _ = _jalankan(
            ["laporan", self.berkas, "--ke", tujuan])
        self.assertEqual(kode, 0)
        self.assertIn(f"Laporan ditulis ke {tujuan}.", keluar)
        with open(tujuan, encoding="utf-8") as f:
            isi = f.read()
        self.assertEqual(isi, buat_laporan(muat(self.berkas)))

    def test_berkas_tujuan_sudah_ada_tanpa_timpa_ditolak(self):
        tujuan = os.path.join(self._tmp.name, "laporan.md")
        with open(tujuan, "w", encoding="utf-8") as f:
            f.write("isi lama\n")
        kode, _, galat = _jalankan(
            ["laporan", self.berkas, "--ke", tujuan])
        self.assertEqual(kode, 2)
        self.assertIn("sudah ada", galat)
        self.assertIn("--timpa", galat)
        with open(tujuan, encoding="utf-8") as f:
            self.assertEqual(f.read(), "isi lama\n")

    def test_timpa_mengganti(self):
        tujuan = os.path.join(self._tmp.name, "laporan.md")
        with open(tujuan, "w", encoding="utf-8") as f:
            f.write("isi lama\n")
        kode, _, _ = _jalankan(
            ["laporan", self.berkas, "--ke", tujuan, "--timpa"])
        self.assertEqual(kode, 0)
        with open(tujuan, encoding="utf-8") as f:
            isi = f.read()
        self.assertNotIn("isi lama", isi)
        self.assertTrue(isi.startswith("# Liga Futsal Uji\n"))

    def test_direktori_tujuan_tidak_ada(self):
        tujuan = os.path.join(self._tmp.name, "tidak-ada", "laporan.md")
        kode, _, galat = _jalankan(
            ["laporan", self.berkas, "--ke", tujuan])
        self.assertEqual(kode, 2)
        self.assertIn("Tidak bisa menulis laporan", galat)
        self.assertFalse(os.path.exists(tujuan))


if __name__ == "__main__":
    unittest.main()
