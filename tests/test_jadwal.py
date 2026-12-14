"""Unit test mesin jadwal round-robin LigaKita."""

import unittest
from collections import Counter
from datetime import date

from ligakita.jadwal import buat_jadwal, tim_libur
from ligakita.model import Liga


def _liga(n: int) -> Liga:
    liga = Liga(nama="Liga Uji", olahraga="Futsal", musim="2026/2027")
    for i in range(n):
        liga.tambah_tim(f"Tim {i + 1}")
    return liga


def _urutan_kandang_tandang(liga: Liga, jadwal, id_tim: str) -> str:
    """Rangkaian K (kandang) / T (tandang) satu tim menurut urutan putaran."""
    hasil = []
    for p in sorted(jadwal, key=lambda p: p.putaran):
        if p.kandang == id_tim:
            hasil.append("K")
        elif p.tandang == id_tim:
            hasil.append("T")
    return "".join(hasil)


class TestPasanganDanPutaran(unittest.TestCase):
    def test_tiap_pasangan_bertemu_tepat_sekali(self):
        for n in (2, 4, 5, 6, 7):
            with self.subTest(n=n):
                liga = _liga(n)
                jadwal = buat_jadwal(liga)
                pasangan = Counter(
                    frozenset((p.kandang, p.tandang)) for p in jadwal
                )
                self.assertEqual(len(jadwal), n * (n - 1) // 2)
                self.assertEqual(len(pasangan), n * (n - 1) // 2)
                self.assertTrue(all(jumlah == 1 for jumlah in pasangan.values()))

    def test_tidak_ada_tim_main_dua_kali_satu_putaran(self):
        for n in (2, 4, 5, 6, 7):
            for jumlah_putaran in (1, 2):
                with self.subTest(n=n, jumlah_putaran=jumlah_putaran):
                    liga = _liga(n)
                    jadwal = buat_jadwal(liga, jumlah_putaran=jumlah_putaran)
                    per_putaran = {}
                    for p in jadwal:
                        per_putaran.setdefault(p.putaran, []).extend(
                            [p.kandang, p.tandang]
                        )
                    for bermain in per_putaran.values():
                        self.assertEqual(len(bermain), len(set(bermain)))

    def test_jumlah_putaran_genap_dan_ganjil(self):
        # Tim genap: n-1 putaran; tim ganjil: n putaran (ada bye).
        self.assertEqual(max(p.putaran for p in buat_jadwal(_liga(6))), 5)
        self.assertEqual(max(p.putaran for p in buat_jadwal(_liga(5))), 5)
        self.assertEqual(
            max(p.putaran for p in buat_jadwal(_liga(6), jumlah_putaran=2)), 10
        )

    def test_id_pertandingan_berurutan_unik(self):
        jadwal = buat_jadwal(_liga(6), jumlah_putaran=2)
        self.assertEqual([p.id for p in jadwal], list(range(1, len(jadwal) + 1)))


class TestBye(unittest.TestCase):
    def test_bye_tepat_satu_per_putaran_dan_bergilir(self):
        liga = _liga(5)
        liga.pertandingan = buat_jadwal(liga)
        libur = [tim_libur(liga, nomor) for nomor in range(1, 6)]
        for nama in libur:
            self.assertEqual(len(nama), 1)
        # Bergilir ke semua tim tepat sekali dalam satu putaran penuh.
        self.assertEqual(
            sorted(nama[0] for nama in libur),
            sorted(t.nama for t in liga.tim),
        )

    def test_tim_genap_tidak_ada_bye(self):
        liga = _liga(6)
        liga.pertandingan = buat_jadwal(liga)
        for nomor in range(1, 6):
            self.assertEqual(tim_libur(liga, nomor), [])


class TestKandangTandang(unittest.TestCase):
    def test_selisih_kandang_tandang_paling_banyak_satu(self):
        for n in (2, 4, 5, 6, 7):
            with self.subTest(n=n):
                liga = _liga(n)
                jadwal = buat_jadwal(liga)
                for tim in liga.tim:
                    urutan = _urutan_kandang_tandang(liga, jadwal, tim.id)
                    self.assertLessEqual(
                        abs(urutan.count("K") - urutan.count("T")), 1
                    )

    def test_dua_putaran_kandang_tandang_tepat_sama(self):
        for n in (2, 4, 5, 6, 7):
            with self.subTest(n=n):
                liga = _liga(n)
                jadwal = buat_jadwal(liga, jumlah_putaran=2)
                for tim in liga.tim:
                    urutan = _urutan_kandang_tandang(liga, jadwal, tim.id)
                    self.assertEqual(urutan.count("K"), urutan.count("T"))

    def test_tidak_ada_rentetan_tiga_kandang_atau_tandang(self):
        # Regresi temuan review 14 Des 2026: orientasi lama membuat
        # rentetan kandang/tandang sampai 5 kali beruntun (6 tim) dan
        # 11 kali (12 tim). Konstruksi baru menjamin maksimal dua.
        for n in range(4, 13):
            for jumlah_putaran in (1, 2):
                with self.subTest(n=n, jumlah_putaran=jumlah_putaran):
                    liga = _liga(n)
                    jadwal = buat_jadwal(liga, jumlah_putaran=jumlah_putaran)
                    for tim in liga.tim:
                        urutan = _urutan_kandang_tandang(liga, jadwal, tim.id)
                        self.assertNotIn("KKK", urutan)
                        self.assertNotIn("TTT", urutan)

    def test_putaran_kedua_cermin_dengan_urutan_dibalik(self):
        liga = _liga(6)
        jadwal = buat_jadwal(liga, jumlah_putaran=2)
        per_putaran = {}
        for p in jadwal:
            per_putaran.setdefault(p.putaran, set()).add((p.kandang, p.tandang))
        jumlah = max(per_putaran) // 2
        for i in range(1, jumlah + 1):
            cermin = {(tandang, kandang) for kandang, tandang in per_putaran[i]}
            # Putaran pertama i dicerminkan pada putaran 2*jumlah - i + 1.
            self.assertEqual(per_putaran[2 * jumlah - i + 1], cermin)

    def test_dua_putaran_tiap_pasangan_sekali_di_kandang_masing_masing(self):
        liga = _liga(5)
        jadwal = buat_jadwal(liga, jumlah_putaran=2)
        kandang_pasangan = Counter((p.kandang, p.tandang) for p in jadwal)
        self.assertTrue(all(jumlah == 1 for jumlah in kandang_pasangan.values()))
        self.assertEqual(len(jadwal), 5 * 4)


class TestTanggal(unittest.TestCase):
    def test_tanggal_mulai_dan_jeda(self):
        jadwal = buat_jadwal(_liga(6), mulai=date(2027, 1, 4), jeda_hari=7)
        tanggal = {}
        for p in jadwal:
            tanggal.setdefault(p.putaran, set()).add(p.tanggal)
        self.assertEqual(
            [next(iter(tanggal[nomor])) for nomor in range(1, 6)],
            ["2027-01-04", "2027-01-11", "2027-01-18", "2027-01-25", "2027-02-01"],
        )
        for kumpulan in tanggal.values():
            self.assertEqual(len(kumpulan), 1)

    def test_jeda_hari_kustom(self):
        jadwal = buat_jadwal(_liga(4), mulai=date(2027, 1, 4), jeda_hari=3)
        tanggal = sorted({p.tanggal for p in jadwal})
        self.assertEqual(tanggal, ["2027-01-04", "2027-01-07", "2027-01-10"])

    def test_tanpa_tanggal_mulai_tanggal_kosong(self):
        jadwal = buat_jadwal(_liga(4))
        self.assertTrue(all(p.tanggal == "" for p in jadwal))


class TestError(unittest.TestCase):
    def test_kurang_dari_dua_tim_ditolak(self):
        with self.assertRaises(ValueError):
            buat_jadwal(_liga(0))
        with self.assertRaises(ValueError):
            buat_jadwal(_liga(1))

    def test_jumlah_putaran_bukan_satu_dua_ditolak(self):
        for jumlah_putaran in (0, 3, -1):
            with self.subTest(jumlah_putaran=jumlah_putaran):
                with self.assertRaises(ValueError):
                    buat_jadwal(_liga(4), jumlah_putaran=jumlah_putaran)

    def test_jeda_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            buat_jadwal(_liga(4), mulai=date(2027, 1, 4), jeda_hari=-1)

    def test_jadwal_lama_tidak_diubah(self):
        liga = _liga(4)
        liga.pertandingan = buat_jadwal(liga)
        lama = list(liga.pertandingan)
        buat_jadwal(liga, jumlah_putaran=2)
        self.assertEqual(liga.pertandingan, lama)


if __name__ == "__main__":
    unittest.main()
