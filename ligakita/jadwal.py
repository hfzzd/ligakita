"""Mesin jadwal round-robin LigaKita.

Metode lingkaran (circle method): satu tim dipasang tetap, tim lain
berputar satu langkah tiap putaran. Hasilnya setiap pasangan tim bertemu
tepat sekali dalam satu putaran penuh, dan tidak ada tim yang bermain
dua kali dalam putaran yang sama.

- Jumlah tim genap ``n``: ``n - 1`` putaran, ``n / 2`` pertandingan
  per putaran.
- Jumlah tim ganjil ``n``: ditambah satu tim semu, jadi ``n`` putaran
  dan tiap putaran ada satu tim yang libur (bye). Tim yang libur tidak
  disimpan sebagai pertandingan — ia bisa diturunkan dari daftar tim
  yang tidak bermain pada putaran itu.
- Dua putaran (kandang-tandang): putaran kedua adalah cermin putaran
  pertama dengan kandang/tandang ditukar, sehingga tiap pasangan bertemu
  sekali di kandang masing-masing.

Penentuan kandang/tandang memakai orientasi sirkuit Euler atas graf
lengkap antar-tim: tiap tim jadi tuan rumah pada separuh laganya
(selisih kandang-tandang paling banyak satu; tepat sama bila jumlah
tim ganjil).
"""

from __future__ import annotations

from datetime import date, timedelta

from .model import Liga, Pertandingan


def _tuan_rumah(id_tim: list[str]) -> dict[frozenset, str]:
    """Tentukan tuan rumah tiap pasangan secara seimbang.

    Semua pasangan tim membentuk graf lengkap. Mengarahkan tiap sisi
    mengikuti sirkuit Euler membuat jumlah sisi masuk dan keluar tiap
    simpul sama; bila jumlah tim genap ditambah satu simpul semu supaya
    semua simpul berderajat genap, dan sisi ke simpul semu dibuang —
    selisih kandang-tandang tiap tim lalu paling banyak satu.
    """
    sisi: list[tuple[str | None, str | None]] = [
        (a, b) for i, a in enumerate(id_tim) for b in id_tim[i + 1 :]
    ]
    if len(id_tim) % 2 == 0:
        sisi += [(a, None) for a in id_tim]
    tetangga: dict[str | None, list[tuple[str | None, int]]] = {}
    for idx, (a, b) in enumerate(sisi):
        tetangga.setdefault(a, []).append((b, idx))
        tetangga.setdefault(b, []).append((a, idx))

    terpakai = [False] * len(sisi)
    tumpukan: list[str | None] = [id_tim[0]]
    jejak: list[tuple[str | None, str | None, int]] = []
    sirkuit: list[tuple[str | None, str | None, int]] = []
    while tumpukan:
        simpul = tumpukan[-1]
        daftar = tetangga[simpul]
        while daftar and terpakai[daftar[-1][1]]:
            daftar.pop()
        if daftar:
            tujuan, idx = daftar.pop()
            terpakai[idx] = True
            tumpukan.append(tujuan)
            jejak.append((simpul, tujuan, idx))
        else:
            tumpukan.pop()
            if jejak:
                sirkuit.append(jejak.pop())

    hasil: dict[frozenset, str] = {}
    for dari, _ke, idx in sirkuit:
        a, b = sisi[idx]
        if a is None or b is None or dari is None:
            continue
        hasil[frozenset((a, b))] = dari
    return hasil


def _satu_putaran_penuh(id_tim: list[str]) -> list[list[tuple[str, str]]]:
    """Susun satu putaran penuh round-robin dari daftar id tim.

    Mengembalikan daftar putaran; tiap putaran adalah daftar pasangan
    ``(kandang, tandang)``. Tim yang libur (bye) tidak muncul.
    """
    peserta: list[str | None] = list(id_tim)
    if len(peserta) % 2 == 1:
        peserta.append(None)  # tim semu: lawannya libur pada putaran itu
    jumlah = len(peserta)
    tuan_rumah = _tuan_rumah(id_tim)
    putaran_semua: list[list[tuple[str, str]]] = []
    susunan = list(peserta)
    for _ in range(jumlah - 1):
        pertandingan: list[tuple[str, str]] = []
        for i in range(jumlah // 2):
            a = susunan[i]
            b = susunan[jumlah - 1 - i]
            if a is None or b is None:
                continue  # satu tim libur (bye)
            kandang = tuan_rumah[frozenset((a, b))]
            tandang = b if kandang == a else a
            pertandingan.append((kandang, tandang))
        putaran_semua.append(pertandingan)
        # Tim pertama tetap, sisanya berputar satu langkah.
        susunan = [susunan[0], susunan[-1]] + susunan[1:-1]
    return putaran_semua


def buat_jadwal(
    liga: Liga,
    jumlah_putaran: int = 1,
    mulai: date | None = None,
    jeda_hari: int = 7,
) -> list[Pertandingan]:
    """Buat jadwal round-robin untuk semua tim di ``liga``.

    ``jumlah_putaran`` 1 untuk sekali bertemu, 2 untuk kandang-tandang.
    Bila ``mulai`` diisi, tiap putaran diberi tanggal mulai dari tanggal
    itu dengan jarak ``jeda_hari`` hari antarputaran. Jadwal lama di
    ``liga.pertandingan`` TIDAK diubah fungsi ini — pemanggil yang
    memutuskan mau menimpanya atau tidak.

    ValueError bila tim kurang dari dua, jumlah putaran bukan 1/2,
    atau jeda hari negatif.
    """
    if len(liga.tim) < 2:
        raise ValueError(
            "Jadwal butuh minimal 2 tim. "
            f"Liga '{liga.nama}' baru punya {len(liga.tim)} tim."
        )
    if jumlah_putaran not in (1, 2):
        raise ValueError("Jumlah putaran harus 1 atau 2.")
    if jeda_hari < 0:
        raise ValueError("Jeda hari tidak boleh negatif.")

    putaran_semua = _satu_putaran_penuh([t.id for t in liga.tim])
    if jumlah_putaran == 2:
        cermin = [
            [(tandang, kandang) for kandang, tandang in putaran]
            for putaran in putaran_semua
        ]
        putaran_semua = putaran_semua + cermin

    hasil: list[Pertandingan] = []
    id_berikut = 1
    for nomor, putaran in enumerate(putaran_semua, start=1):
        tanggal = ""
        if mulai is not None:
            tanggal = (mulai + timedelta(days=jeda_hari * (nomor - 1))).isoformat()
        for kandang, tandang in putaran:
            hasil.append(
                Pertandingan(
                    id=id_berikut,
                    putaran=nomor,
                    kandang=kandang,
                    tandang=tandang,
                    tanggal=tanggal,
                )
            )
            id_berikut += 1
    return hasil


def tim_libur(liga: Liga, nomor_putaran: int) -> list[str]:
    """Nama tim yang tidak bermain pada putaran tertentu (bye)."""
    bermain = set()
    for p in liga.pertandingan:
        if p.putaran == nomor_putaran:
            bermain.add(p.kandang)
            bermain.add(p.tandang)
    return [t.nama for t in liga.tim if t.id not in bermain]
