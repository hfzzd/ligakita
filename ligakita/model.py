"""Model inti LigaKita: liga, tim, dan pertandingan.

Semua model bisa diubah ke/dari dict JSON supaya data liga tersimpan
sebagai satu berkas `.liga.json` yang mudah dibaca manusia.
"""

from __future__ import annotations

from dataclasses import dataclass, field


def _slug(nama: str) -> str:
    """Ubah nama tim menjadi id yang stabil: huruf kecil, spasi jadi '-'."""
    return "-".join(nama.strip().lower().split())


@dataclass
class Tim:
    """Satu tim peserta liga."""

    id: str
    nama: str
    kota: str = ""
    pelatih: str = ""

    def ke_dict(self) -> dict:
        return {
            "id": self.id,
            "nama": self.nama,
            "kota": self.kota,
            "pelatih": self.pelatih,
        }

    @classmethod
    def dari_dict(cls, data: dict) -> "Tim":
        return cls(
            id=data["id"],
            nama=data["nama"],
            kota=data.get("kota", ""),
            pelatih=data.get("pelatih", ""),
        )


@dataclass
class Pertandingan:
    """Satu pertandingan: kandang vs tandang pada satu putaran."""

    id: int
    putaran: int
    kandang: str  # id tim kandang
    tandang: str  # id tim tandang
    tanggal: str = ""  # YYYY-MM-DD, boleh kosong
    gol_kandang: int | None = None
    gol_tandang: int | None = None
    # Pencetak gol: [{"nama": "Andi", "tim": "garuda-fc"}, ...]
    pencetak: list[dict] = field(default_factory=list)

    @property
    def selesai(self) -> bool:
        """Sudah dimainkan bila kedua skor terisi."""
        return self.gol_kandang is not None and self.gol_tandang is not None

    def ke_dict(self) -> dict:
        return {
            "id": self.id,
            "putaran": self.putaran,
            "kandang": self.kandang,
            "tandang": self.tandang,
            "tanggal": self.tanggal,
            "gol_kandang": self.gol_kandang,
            "gol_tandang": self.gol_tandang,
            "pencetak": [dict(x) for x in self.pencetak],
        }

    @classmethod
    def dari_dict(cls, data: dict) -> "Pertandingan":
        return cls(
            id=data["id"],
            putaran=data["putaran"],
            kandang=data["kandang"],
            tandang=data["tandang"],
            tanggal=data.get("tanggal", ""),
            gol_kandang=data.get("gol_kandang"),
            gol_tandang=data.get("gol_tandang"),
            pencetak=[dict(x) for x in data.get("pencetak", [])],
        )


@dataclass
class Liga:
    """Satu liga: identitas + daftar tim + daftar pertandingan."""

    nama: str
    olahraga: str
    musim: str
    tim: list[Tim] = field(default_factory=list)
    pertandingan: list[Pertandingan] = field(default_factory=list)

    def cari_tim(self, pengenal: str) -> Tim | None:
        """Cari tim berdasarkan id atau nama (tidak peka huruf besar)."""
        kunci = pengenal.strip().lower()
        for t in self.tim:
            if t.id == _slug(pengenal) or t.nama.lower() == kunci:
                return t
        return None

    def tambah_tim(self, nama: str, kota: str = "", pelatih: str = "") -> Tim:
        """Tambah tim baru. Tolak nama kosong dan nama yang sudah ada."""
        nama = nama.strip()
        if not nama:
            raise ValueError("Nama tim tidak boleh kosong.")
        if self.cari_tim(nama) is not None:
            raise ValueError(f"Tim '{nama}' sudah ada di liga ini.")
        tim = Tim(id=_slug(nama), nama=nama, kota=kota.strip(), pelatih=pelatih.strip())
        self.tim.append(tim)
        return tim

    def hapus_tim(self, pengenal: str) -> Tim:
        """Hapus tim yang belum pernah dijadwalkan bertanding."""
        tim = self.cari_tim(pengenal)
        if tim is None:
            raise ValueError(f"Tim '{pengenal}' tidak ditemukan.")
        if any(p.kandang == tim.id or p.tandang == tim.id for p in self.pertandingan):
            raise ValueError(
                f"Tim '{tim.nama}' sudah punya jadwal pertandingan, tidak bisa dihapus."
            )
        self.tim.remove(tim)
        return tim

    def cari_pertandingan(self, id_pertandingan: int) -> Pertandingan | None:
        for p in self.pertandingan:
            if p.id == id_pertandingan:
                return p
        return None

    def catat_hasil(self, id_pertandingan: int, gol_kandang: int,
                    gol_tandang: int, pencetak: list[dict] | None = None,
                    koreksi: bool = False) -> Pertandingan:
        """Catat skor pertandingan. Hasil lama hanya diganti bila koreksi=True.

        Bila pencetak gol diisi, jumlahnya per tim harus sama persis dengan
        gol tim itu, supaya statistik pencetak gol tidak pernah bohong.

        `pencetak=None` berarti "tidak diisi" (beda dari daftar kosong yang
        berarti memang dikosongkan). Saat koreksi tanpa pencetak, daftar
        pencetak lama dipertahankan bila jumlahnya per tim masih cocok
        dengan skor baru; bila tidak cocok, koreksi ditolak supaya data
        pencetak yang sudah dicatat tidak hilang diam-diam.
        """
        laga = self.cari_pertandingan(id_pertandingan)
        if laga is None:
            raise ValueError(f"Pertandingan #{id_pertandingan} tidak ditemukan.")
        for gol in (gol_kandang, gol_tandang):
            if not isinstance(gol, int) or isinstance(gol, bool) or gol < 0:
                raise ValueError("Skor harus bilangan bulat 0 atau lebih.")
        if laga.selesai and not koreksi:
            raise ValueError(
                f"Pertandingan #{laga.id} sudah tercatat "
                f"{laga.gol_kandang}-{laga.gol_tandang}. "
                "Pakai --koreksi bila memang mau mengubahnya.")
        if pencetak is None and koreksi and laga.pencetak:
            cocok = all(
                sum(1 for x in laga.pencetak if x.get("tim") == tim_id) == gol
                for tim_id, gol in ((laga.kandang, gol_kandang),
                                    (laga.tandang, gol_tandang))
            )
            if not cocok:
                raise ValueError(
                    f"Koreksi ditolak: pencetak gol lama pertandingan "
                    f"#{laga.id} tidak cocok dengan skor baru "
                    f"{gol_kandang}-{gol_tandang}, jadi tidak bisa "
                    "dipertahankan. Sertakan --pencetak lengkap untuk "
                    "skor baru itu. Data lama tidak diubah.")
            pencetak = [dict(x) for x in laga.pencetak]
        pencetak = pencetak or []
        bersih = []
        for x in pencetak:
            nama = str(x.get("nama", "")).strip()
            tim = self.cari_tim(str(x.get("tim", "")))
            if not nama:
                raise ValueError("Nama pencetak gol tidak boleh kosong.")
            if tim is None or tim.id not in (laga.kandang, laga.tandang):
                raise ValueError(
                    f"Pencetak gol '{nama}' harus dari tim yang bertanding.")
            bersih.append({"nama": nama, "tim": tim.id})
        if bersih:
            for tim_id, gol in ((laga.kandang, gol_kandang),
                                (laga.tandang, gol_tandang)):
                jumlah = sum(1 for x in bersih if x["tim"] == tim_id)
                if jumlah != gol:
                    nama_tim = self.cari_tim(tim_id).nama
                    raise ValueError(
                        f"Pencetak gol {nama_tim} ada {jumlah}, "
                        f"padahal golnya {gol}. Lengkapi atau kosongkan sekalian.")
        laga.gol_kandang, laga.gol_tandang = gol_kandang, gol_tandang
        laga.pencetak = bersih
        return laga

    def ke_dict(self) -> dict:
        return {
            "nama": self.nama,
            "olahraga": self.olahraga,
            "musim": self.musim,
            "tim": [t.ke_dict() for t in self.tim],
            "pertandingan": [p.ke_dict() for p in self.pertandingan],
        }

    @classmethod
    def dari_dict(cls, data: dict) -> "Liga":
        return cls(
            nama=data["nama"],
            olahraga=data["olahraga"],
            musim=data["musim"],
            tim=[Tim.dari_dict(t) for t in data.get("tim", [])],
            pertandingan=[
                Pertandingan.dari_dict(p) for p in data.get("pertandingan", [])
            ],
        )
