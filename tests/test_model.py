"""Unit test model inti LigaKita: Tim, Pertandingan, Liga."""

import unittest

from ligakita.model import Liga, Pertandingan, Tim


def _liga_contoh() -> Liga:
    liga = Liga(nama="Liga Futsal Antar-Kelas", olahraga="Futsal", musim="2026/2027")
    liga.tambah_tim("Garuda FC", kota="Jakarta", pelatih="Budi Santoso")
    liga.tambah_tim("Elang Muda", kota="Bandung", pelatih="Siti Rahma")
    return liga


class TestTambahTim(unittest.TestCase):
    def test_duplikat_ditolak(self):
        liga = _liga_contoh()
        with self.assertRaises(ValueError):
            liga.tambah_tim("Garuda FC")
        self.assertEqual(len(liga.tim), 2)

    def test_duplikat_tak_peka_huruf_ditolak(self):
        liga = _liga_contoh()
        with self.assertRaises(ValueError):
            liga.tambah_tim("garuda fc")
        with self.assertRaises(ValueError):
            liga.tambah_tim("GARUDA FC")
        self.assertEqual(len(liga.tim), 2)

    def test_nama_kosong_ditolak(self):
        liga = _liga_contoh()
        with self.assertRaises(ValueError):
            liga.tambah_tim("")
        with self.assertRaises(ValueError):
            liga.tambah_tim("   ")
        self.assertEqual(len(liga.tim), 2)

    def test_tambah_berhasil_id_slug(self):
        liga = _liga_contoh()
        tim = liga.tambah_tim("  Singa Timur  ", kota="Surabaya", pelatih="Agus Wijaya")
        self.assertEqual(tim.id, "singa-timur")
        self.assertEqual(tim.nama, "Singa Timur")
        self.assertEqual(tim.kota, "Surabaya")
        self.assertEqual(tim.pelatih, "Agus Wijaya")
        self.assertEqual(len(liga.tim), 3)


class TestCariTim(unittest.TestCase):
    def test_tak_peka_huruf(self):
        liga = _liga_contoh()
        self.assertEqual(liga.cari_tim("garuda fc").nama, "Garuda FC")
        self.assertEqual(liga.cari_tim("GARUDA FC").nama, "Garuda FC")
        self.assertEqual(liga.cari_tim("Garuda FC").nama, "Garuda FC")

    def test_cari_berdasarkan_id(self):
        liga = _liga_contoh()
        self.assertEqual(liga.cari_tim("elang-muda").nama, "Elang Muda")

    def test_tidak_ditemukan(self):
        liga = _liga_contoh()
        self.assertIsNone(liga.cari_tim("Harimau FC"))


class TestHapusTim(unittest.TestCase):
    def test_hapus_berhasil(self):
        liga = _liga_contoh()
        hapus = liga.hapus_tim("Elang Muda")
        self.assertEqual(hapus.nama, "Elang Muda")
        self.assertEqual(len(liga.tim), 1)
        self.assertIsNone(liga.cari_tim("Elang Muda"))

    def test_hapus_tidak_ditemukan_ditolak(self):
        liga = _liga_contoh()
        with self.assertRaises(ValueError):
            liga.hapus_tim("Harimau FC")

    def test_hapus_ditolak_bila_sudah_dijadwalkan(self):
        liga = _liga_contoh()
        liga.pertandingan.append(
            Pertandingan(id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda")
        )
        with self.assertRaises(ValueError):
            liga.hapus_tim("Garuda FC")
        with self.assertRaises(ValueError):
            liga.hapus_tim("Elang Muda")
        self.assertEqual(len(liga.tim), 2)


class TestPertandingan(unittest.TestCase):
    def test_belum_selesai_tanpa_skor(self):
        tanding = Pertandingan(id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda")
        self.assertFalse(tanding.selesai)

    def test_selesai_bila_kedua_skor_terisi(self):
        tanding = Pertandingan(
            id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda",
            gol_kandang=3, gol_tandang=1,
        )
        self.assertTrue(tanding.selesai)

    def test_belum_selesai_bila_satu_skor_kosong(self):
        tanding = Pertandingan(
            id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda",
            gol_kandang=2, gol_tandang=None,
        )
        self.assertFalse(tanding.selesai)


class TestKeDictDariDict(unittest.TestCase):
    def test_bulat_balik_liga_lengkap(self):
        liga = _liga_contoh()
        liga.pertandingan.append(
            Pertandingan(
                id=1, putaran=1, kandang="garuda-fc", tandang="elang-muda",
                tanggal="2027-01-10", gol_kandang=2, gol_tandang=2,
            )
        )
        data = liga.ke_dict()
        liga2 = Liga.dari_dict(data)
        self.assertEqual(liga2.nama, liga.nama)
        self.assertEqual(liga2.olahraga, liga.olahraga)
        self.assertEqual(liga2.musim, liga.musim)
        self.assertEqual([t.nama for t in liga2.tim], ["Garuda FC", "Elang Muda"])
        self.assertEqual(liga2.tim[0].pelatih, "Budi Santoso")
        self.assertEqual(len(liga2.pertandingan), 1)
        self.assertTrue(liga2.pertandingan[0].selesai)
        self.assertEqual(liga2.pertandingan[0].tanggal, "2027-01-10")

    def test_tim_ke_dict_dari_dict(self):
        tim = Tim(id="singa-timur", nama="Singa Timur", kota="Surabaya", pelatih="Agus")
        self.assertEqual(Tim.dari_dict(tim.ke_dict()), tim)


if __name__ == "__main__":
    unittest.main()
