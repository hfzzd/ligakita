"""Unit test Day-3: catat hasil, klasemen, dan pencetak gol terbanyak."""

import unittest

from ligakita.klasemen import hitung_klasemen
from ligakita.model import Liga, Pertandingan
from ligakita.pencetak import hitung_top_skor


def _liga(nama_tim=("Garuda FC", "Elang Muda", "Singa Timur", "Banteng Muda")):
    liga = Liga(nama="Liga Futsal Uji", olahraga="Futsal", musim="2026/2027")
    for nama in nama_tim:
        liga.tambah_tim(nama)
    return liga


def _laga(liga, id_, kandang, tandang, putaran=1):
    laga = Pertandingan(
        id=id_, putaran=putaran,
        kandang=liga.cari_tim(kandang).id,
        tandang=liga.cari_tim(tandang).id,
    )
    liga.pertandingan.append(laga)
    return laga


class TestCatatHasil(unittest.TestCase):
    def setUp(self):
        self.liga = _liga()
        _laga(self.liga, 1, "Garuda FC", "Elang Muda")
        _laga(self.liga, 2, "Singa Timur", "Banteng Muda")

    def test_berhasil_tanpa_pencetak(self):
        laga = self.liga.catat_hasil(1, 3, 1)
        self.assertTrue(laga.selesai)
        self.assertEqual((laga.gol_kandang, laga.gol_tandang), (3, 1))
        self.assertEqual(laga.pencetak, [])

    def test_berhasil_dengan_pencetak_nama_dan_id_tim(self):
        laga = self.liga.catat_hasil(1, 2, 1, pencetak=[
            {"nama": " Andi ", "tim": "Garuda FC"},
            {"nama": "Budi", "tim": "garuda-fc"},
            {"nama": "Citra", "tim": "elang-muda"},
        ])
        self.assertEqual(laga.pencetak, [
            {"nama": "Andi", "tim": "garuda-fc"},
            {"nama": "Budi", "tim": "garuda-fc"},
            {"nama": "Citra", "tim": "elang-muda"},
        ])

    def test_skor_negatif_ditolak(self):
        for skor in ((-1, 0), (0, -2)):
            with self.assertRaises(ValueError):
                self.liga.catat_hasil(1, *skor)
        self.assertFalse(self.liga.pertandingan[0].selesai)

    def test_skor_bukan_bilangan_bulat_ditolak(self):
        for skor in ((1.5, 0), (True, 0), ("2", 0)):
            with self.assertRaises(ValueError):
                self.liga.catat_hasil(1, *skor)

    def test_id_tidak_ada_ditolak(self):
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(99, 1, 0)

    def test_sudah_tercatat_ditolak_tanpa_koreksi(self):
        self.liga.catat_hasil(1, 2, 0)
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(1, 0, 0)
        laga = self.liga.pertandingan[0]
        self.assertEqual((laga.gol_kandang, laga.gol_tandang), (2, 0))

    def test_koreksi_mengganti_skor_dan_pencetak(self):
        self.liga.catat_hasil(1, 2, 0, pencetak=[
            {"nama": "Andi", "tim": "garuda-fc"},
            {"nama": "Budi", "tim": "garuda-fc"},
        ])
        laga = self.liga.catat_hasil(1, 1, 1, pencetak=[
            {"nama": "Andi", "tim": "garuda-fc"},
            {"nama": "Citra", "tim": "elang-muda"},
        ], koreksi=True)
        self.assertEqual((laga.gol_kandang, laga.gol_tandang), (1, 1))
        self.assertEqual([x["nama"] for x in laga.pencetak], ["Andi", "Citra"])

    def test_pencetak_jumlah_tak_cocok_ditolak(self):
        # Kurang satu untuk kandang.
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(1, 2, 0, pencetak=[
                {"nama": "Andi", "tim": "garuda-fc"},
            ])
        # Kelebihan satu untuk tandang yang tidak mencetak gol.
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(1, 1, 0, pencetak=[
                {"nama": "Andi", "tim": "garuda-fc"},
                {"nama": "Citra", "tim": "elang-muda"},
            ])
        self.assertFalse(self.liga.pertandingan[0].selesai)

    def test_pencetak_tim_salah_ditolak(self):
        # Tim ketiga yang tidak bertanding.
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(1, 1, 0, pencetak=[
                {"nama": "Dedi", "tim": "singa-timur"},
            ])
        # Tim yang tidak dikenal sama sekali.
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(1, 1, 0, pencetak=[
                {"nama": "Dedi", "tim": "Tim Gaib"},
            ])
        self.assertFalse(self.liga.pertandingan[0].selesai)

    def test_pencetak_nama_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(1, 1, 0, pencetak=[
                {"nama": "   ", "tim": "garuda-fc"},
            ])

    def test_data_lama_tanpa_pencetak_terbaca(self):
        # Berkas dari sebelum Day-3: pertandingan tanpa field pencetak.
        data = {
            "nama": "Liga Lama", "olahraga": "Futsal", "musim": "2025/2026",
            "tim": [{"id": "garuda-fc", "nama": "Garuda FC"},
                    {"id": "elang-muda", "nama": "Elang Muda"}],
            "pertandingan": [{
                "id": 1, "putaran": 1, "kandang": "garuda-fc",
                "tandang": "elang-muda", "tanggal": "2026-01-04",
                "gol_kandang": 2, "gol_tandang": 1,
            }],
        }
        liga = Liga.dari_dict(data)
        laga = liga.pertandingan[0]
        self.assertTrue(laga.selesai)
        self.assertEqual(laga.pencetak, [])
        # Dan tetap bisa dikoreksi seperti biasa.
        liga.catat_hasil(1, 3, 1, koreksi=True)
        self.assertEqual(laga.gol_kandang, 3)


class TestKoreksiPencetakRegresi(unittest.TestCase):
    """Regresi review pagi Day-3: koreksi tanpa pencetak tidak boleh
    menghapus pencetak gol lama diam-diam."""

    def setUp(self):
        self.liga = _liga()
        _laga(self.liga, 1, "Garuda FC", "Elang Muda")
        self.liga.catat_hasil(1, 2, 1, pencetak=[
            {"nama": "Andi", "tim": "garuda-fc"},
            {"nama": "Budi", "tim": "garuda-fc"},
            {"nama": "Citra", "tim": "elang-muda"},
        ])

    def test_koreksi_tanpa_pencetak_jumlah_cocok_mempertahankan(self):
        laga = self.liga.catat_hasil(1, 2, 1, koreksi=True)
        self.assertEqual([x["nama"] for x in laga.pencetak],
                         ["Andi", "Budi", "Citra"])

    def test_koreksi_tanpa_pencetak_skor_berubah_ditolak_data_utuh(self):
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(1, 3, 1, koreksi=True)
        laga = self.liga.pertandingan[0]
        self.assertEqual((laga.gol_kandang, laga.gol_tandang), (2, 1))
        self.assertEqual([x["nama"] for x in laga.pencetak],
                         ["Andi", "Budi", "Citra"])
        # Skor berubah ke arah lain juga ditolak.
        with self.assertRaises(ValueError):
            self.liga.catat_hasil(1, 2, 0, koreksi=True)
        self.assertEqual((laga.gol_kandang, laga.gol_tandang), (2, 1))
        self.assertEqual(len(laga.pencetak), 3)

    def test_koreksi_pencetak_eksplisit_kosong_mengosongkan(self):
        laga = self.liga.catat_hasil(1, 3, 1, pencetak=[], koreksi=True)
        self.assertEqual((laga.gol_kandang, laga.gol_tandang), (3, 1))
        self.assertEqual(laga.pencetak, [])

    def test_koreksi_pencetak_eksplisit_baru_mengganti(self):
        laga = self.liga.catat_hasil(1, 1, 0, pencetak=[
            {"nama": "Andi", "tim": "garuda-fc"},
        ], koreksi=True)
        self.assertEqual(laga.pencetak, [{"nama": "Andi", "tim": "garuda-fc"}])


class TestKlasemen(unittest.TestCase):
    def test_poin_selisih_dan_gol_masuk(self):
        liga = _liga(("Alfa", "Bravo", "Charlie", "Delta"))
        _laga(liga, 1, "Alfa", "Delta")
        _laga(liga, 2, "Bravo", "Delta")
        _laga(liga, 3, "Charlie", "Delta")
        liga.catat_hasil(1, 3, 0)   # Alfa: 3 poin, selisih +3
        liga.catat_hasil(2, 2, 0)   # Bravo: 3 poin, selisih +2, gol masuk 2
        liga.catat_hasil(3, 4, 2)   # Charlie: 3 poin, selisih +2, gol masuk 4
        baris = hitung_klasemen(liga)
        self.assertEqual([b.nama for b in baris],
                         ["Alfa", "Charlie", "Bravo", "Delta"])
        alfa = baris[0]
        self.assertEqual((alfa.main, alfa.menang, alfa.seri, alfa.kalah),
                         (1, 1, 0, 0))
        self.assertEqual((alfa.gol_masuk, alfa.gol_kebobolan, alfa.selisih),
                         (3, 0, 3))
        self.assertEqual(alfa.poin, 3)
        delta = baris[-1]
        self.assertEqual((delta.main, delta.kalah, delta.poin), (3, 3, 0))

    def test_seri_satu_poin(self):
        liga = _liga(("Alfa", "Bravo"))
        _laga(liga, 1, "Alfa", "Bravo")
        liga.catat_hasil(1, 2, 2)
        baris = hitung_klasemen(liga)
        self.assertEqual([b.poin for b in baris], [1, 1])
        self.assertEqual([b.seri for b in baris], [1, 1])

    def test_laga_belum_selesai_diabaikan(self):
        liga = _liga(("Alfa", "Bravo", "Charlie"))
        _laga(liga, 1, "Alfa", "Bravo")
        _laga(liga, 2, "Alfa", "Charlie")  # belum dimainkan
        liga.catat_hasil(1, 1, 0)
        baris = {b.nama: b for b in hitung_klasemen(liga)}
        self.assertEqual(baris["Alfa"].main, 1)
        self.assertEqual(baris["Charlie"].main, 0)
        self.assertEqual(baris["Charlie"].poin, 0)

    def test_head_to_head_memecah_seri_persis(self):
        # Zebra dan Angsa seri persis (poin/selisih/gol masuk sama);
        # Zebra menang head-to-head, jadi Zebra di atas walau namanya
        # kalah urutan alfabet.
        liga = _liga(("Zebra", "Angsa", "Cakra", "Damar"))
        _laga(liga, 1, "Zebra", "Angsa")
        _laga(liga, 2, "Cakra", "Zebra")
        _laga(liga, 3, "Angsa", "Damar")
        liga.catat_hasil(1, 1, 0)  # Zebra menang atas Angsa
        liga.catat_hasil(2, 1, 0)  # Zebra kalah dari Cakra
        liga.catat_hasil(3, 1, 0)  # Angsa menang atas Damar
        baris = hitung_klasemen(liga)
        self.assertEqual([b.nama for b in baris],
                         ["Cakra", "Zebra", "Angsa", "Damar"])
        zebra, angsa = baris[1], baris[2]
        self.assertEqual((zebra.poin, zebra.selisih, zebra.gol_masuk),
                         (angsa.poin, angsa.selisih, angsa.gol_masuk))

    def test_seri_tanpa_head_to_head_urut_nama(self):
        liga = _liga(("Zebra", "Angsa"))
        baris = hitung_klasemen(liga)
        self.assertEqual([b.nama for b in baris], ["Angsa", "Zebra"])
        self.assertTrue(all(b.main == 0 and b.poin == 0 for b in baris))


class TestTopSkor(unittest.TestCase):
    def setUp(self):
        self.liga = _liga()
        _laga(self.liga, 1, "Garuda FC", "Elang Muda")
        _laga(self.liga, 2, "Singa Timur", "Banteng Muda")
        _laga(self.liga, 3, "Garuda FC", "Singa Timur")

    def test_agregasi_tak_peka_huruf_dan_spasi(self):
        self.liga.catat_hasil(1, 2, 1, pencetak=[
            {"nama": "Andi", "tim": "garuda-fc"},
            {"nama": "andi", "tim": "garuda-fc"},
            {"nama": "Citra", "tim": "elang-muda"},
        ])
        self.liga.catat_hasil(3, 1, 0, pencetak=[
            {"nama": " ANDI  ", "tim": "garuda-fc"},
        ])
        baris = hitung_top_skor(self.liga)
        self.assertEqual([(b.nama, b.gol) for b in baris],
                         [("Andi", 3), ("Citra", 1)])
        self.assertEqual(baris[0].tim_nama, "Garuda FC")

    def test_urutan_gol_lalu_nama(self):
        self.liga.catat_hasil(1, 1, 1, pencetak=[
            {"nama": "Zaki", "tim": "garuda-fc"},
            {"nama": "Bima", "tim": "elang-muda"},
        ])
        self.liga.catat_hasil(2, 2, 0, pencetak=[
            {"nama": "Rudi", "tim": "singa-timur"},
            {"nama": "Rudi", "tim": "singa-timur"},
        ])
        baris = hitung_top_skor(self.liga)
        self.assertEqual([b.nama for b in baris], ["Rudi", "Bima", "Zaki"])

    def test_batas(self):
        self.liga.catat_hasil(1, 2, 1, pencetak=[
            {"nama": "Andi", "tim": "garuda-fc"},
            {"nama": "Budi", "tim": "garuda-fc"},
            {"nama": "Citra", "tim": "elang-muda"},
        ])
        self.assertEqual(len(hitung_top_skor(self.liga, batas=2)), 2)
        self.assertEqual(len(hitung_top_skor(self.liga, batas=99)), 3)
        with self.assertRaises(ValueError):
            hitung_top_skor(self.liga, batas=0)
        with self.assertRaises(ValueError):
            hitung_top_skor(self.liga, batas=-1)

    def test_laga_belum_selesai_diabaikan(self):
        # Pencetak tercatat di laga yang belum selesai tidak dihitung.
        laga = self.liga.pertandingan[0]
        laga.pencetak = [{"nama": "Andi", "tim": "garuda-fc"}]
        self.assertEqual(hitung_top_skor(self.liga), [])

    def test_pemain_pindah_tim(self):
        # Andi mencetak 2 gol untuk Garuda, lalu 1 gol untuk Singa:
        # tim tampil = gol terbanyak, rincian per tim tetap ada.
        self.liga.catat_hasil(1, 2, 0, pencetak=[
            {"nama": "Andi", "tim": "garuda-fc"},
            {"nama": "Andi", "tim": "garuda-fc"},
        ])
        self.liga.catat_hasil(2, 1, 0, pencetak=[
            {"nama": "Andi", "tim": "singa-timur"},
        ])
        (andi,) = hitung_top_skor(self.liga)
        self.assertEqual(andi.gol, 3)
        self.assertEqual(andi.tim_nama, "Garuda FC")
        self.assertEqual(andi.per_tim, {"garuda-fc": 2, "singa-timur": 1})

    def test_pindah_tim_seri_tampil_tim_terakhir(self):
        self.liga.catat_hasil(1, 1, 0, pencetak=[
            {"nama": "Andi", "tim": "garuda-fc"},
        ])
        self.liga.catat_hasil(2, 1, 0, pencetak=[
            {"nama": "Andi", "tim": "singa-timur"},
        ])
        (andi,) = hitung_top_skor(self.liga)
        self.assertEqual(andi.tim_nama, "Singa Timur")

    def test_kosong_bila_belum_ada_pencetak(self):
        self.liga.catat_hasil(1, 2, 0)
        self.assertEqual(hitung_top_skor(self.liga), [])


if __name__ == "__main__":
    unittest.main()
