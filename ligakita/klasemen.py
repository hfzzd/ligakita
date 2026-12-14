"""Klasemen LigaKita: poin, selisih gol, dan head-to-head.

Urutan penentuan peringkat (dari yang paling menentukan):
1. Poin (menang 3, seri 1, kalah 0)
2. Selisih gol keseluruhan
3. Gol memasukkan keseluruhan
4. Head-to-head di antara tim yang masih seri persis: poin, selisih gol,
   lalu gol memasukkan pada laga sesama tim yang seri itu saja
5. Nama tim (A-Z) supaya urutan selalu pasti
"""

from __future__ import annotations

from dataclasses import dataclass

from .model import Liga


@dataclass
class BarisKlasemen:
    tim_id: str
    nama: str
    main: int = 0
    menang: int = 0
    seri: int = 0
    kalah: int = 0
    gol_masuk: int = 0
    gol_kebobolan: int = 0

    @property
    def selisih(self) -> int:
        return self.gol_masuk - self.gol_kebobolan

    @property
    def poin(self) -> int:
        return self.menang * 3 + self.seri


def _kunci_utama(b: BarisKlasemen) -> tuple:
    return (-b.poin, -b.selisih, -b.gol_masuk)


def _urut_head_to_head(liga: Liga, grup: list[BarisKlasemen]) -> list[BarisKlasemen]:
    """Urutkan tim yang seri persis memakai hasil laga sesama mereka."""
    if len(grup) < 2:
        return grup
    ids = {b.tim_id for b in grup}
    mini = {i: [0, 0, 0] for i in ids}  # poin, selisih, gol masuk
    for p in liga.pertandingan:
        if not p.selesai or p.kandang not in ids or p.tandang not in ids:
            continue
        for tim, gol, lawan_gol in (
            (p.kandang, p.gol_kandang, p.gol_tandang),
            (p.tandang, p.gol_tandang, p.gol_kandang),
        ):
            mini[tim][1] += gol - lawan_gol
            mini[tim][2] += gol
        if p.gol_kandang > p.gol_tandang:
            mini[p.kandang][0] += 3
        elif p.gol_kandang < p.gol_tandang:
            mini[p.tandang][0] += 3
        else:
            mini[p.kandang][0] += 1
            mini[p.tandang][0] += 1
    return sorted(
        grup,
        key=lambda b: (-mini[b.tim_id][0], -mini[b.tim_id][1],
                       -mini[b.tim_id][2], b.nama.lower()),
    )


def hitung_klasemen(liga: Liga) -> list[BarisKlasemen]:
    """Hitung klasemen dari pertandingan yang sudah selesai saja."""
    baris = {t.id: BarisKlasemen(tim_id=t.id, nama=t.nama) for t in liga.tim}
    for p in liga.pertandingan:
        if not p.selesai or p.kandang not in baris or p.tandang not in baris:
            continue
        kandang, tandang = baris[p.kandang], baris[p.tandang]
        for b, gol, kebobolan in (
            (kandang, p.gol_kandang, p.gol_tandang),
            (tandang, p.gol_tandang, p.gol_kandang),
        ):
            b.main += 1
            b.gol_masuk += gol
            b.gol_kebobolan += kebobolan
        if p.gol_kandang > p.gol_tandang:
            kandang.menang += 1
            tandang.kalah += 1
        elif p.gol_kandang < p.gol_tandang:
            tandang.menang += 1
            kandang.kalah += 1
        else:
            kandang.seri += 1
            tandang.seri += 1
    urut = sorted(baris.values(), key=lambda b: (_kunci_utama(b), b.nama.lower()))
    hasil: list[BarisKlasemen] = []
    i = 0
    while i < len(urut):
        j = i
        while j < len(urut) and _kunci_utama(urut[j]) == _kunci_utama(urut[i]):
            j += 1
        hasil.extend(_urut_head_to_head(liga, urut[i:j]))
        i = j
    return hasil
