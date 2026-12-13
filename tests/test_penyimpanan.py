"""Unit test penyimpanan JSON LigaKita (simpan/muat)."""

import json
import os
import tempfile
import unittest

from ligakita.model import Liga, Pertandingan
from ligakita.penyimpanan import muat, simpan


class TestSimpanMuat(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "liga.liga.json")

    def tearDown(self):
        self.tmp.cleanup()

    def _liga_contoh(self) -> Liga:
        liga = Liga(nama="Liga Futsal Antar-Kelas", olahraga="Futsal", musim="2026/2027")
        liga.tambah_tim("Garuda FC", kota="Jakarta", pelatih="Budi Santoso")
        liga.tambah_tim("Elang Muda", kota="Bandung", pelatih="Siti Rahma")
        liga.pertandingan.append(
            Pertandingan(
                id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda",
                tanggal="2027-01-10", gol_kandang=2, gol_tandang=1,
            )
        )
        return liga

    def test_simpan_muat_bulat_balik(self):
        liga = self._liga_contoh()
        simpan(liga, self.path)
        liga2 = muat(self.path)
        self.assertEqual(liga2.nama, "Liga Futsal Antar-Kelas")
        self.assertEqual(liga2.olahraga, "Futsal")
        self.assertEqual(liga2.musim, "2026/2027")
        self.assertEqual([t.nama for t in liga2.tim], ["Garuda FC", "Elang Muda"])
        self.assertEqual(liga2.tim[0].kota, "Jakarta")
        self.assertEqual(liga2.tim[0].pelatih, "Budi Santoso")
        self.assertEqual(liga2.tim[1].kota, "Bandung")
        self.assertEqual(len(liga2.pertandingan), 1)
        self.assertEqual(liga2.pertandingan[0].gol_kandang, 2)
        self.assertEqual(liga2.pertandingan[0].gol_tandang, 1)
        self.assertTrue(liga2.pertandingan[0].selesai)

    def test_simpan_menulis_json_mudah_dibaca(self):
        liga = self._liga_contoh()
        simpan(liga, self.path)
        with open(self.path, encoding="utf-8") as f:
            teks = f.read()
        data = json.loads(teks)
        self.assertEqual(data["nama"], "Liga Futsal Antar-Kelas")
        self.assertIn("\n  \"tim\"", teks)  # indent 2

    def test_berkas_hilang(self):
        with self.assertRaises(FileNotFoundError):
            muat(os.path.join(self.tmp.name, "tidak-ada.liga.json"))

    def test_json_rusak(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{ini bukan json")
        with self.assertRaises(ValueError):
            muat(self.path)

    def test_json_sah_tapi_bukan_data_liga(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump({"bukan": "liga"}, f)
        with self.assertRaises(ValueError):
            muat(self.path)

    def test_json_bukan_objek(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(["Garuda FC"], f)
        with self.assertRaises(ValueError):
            muat(self.path)


if __name__ == "__main__":
    unittest.main()
