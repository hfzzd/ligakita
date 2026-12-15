"""Pencetak gol terbanyak LigaKita.

Agregasi dari `Pertandingan.pencetak` pada pertandingan yang selesai:

- Nama pemain tidak peka huruf besar/kecil (dan spasi berlebih), jadi
  "Andi", "andi", dan "ANDI" adalah pemain yang sama. Ejaan yang
  ditampilkan adalah ejaan pertama yang tercatat.
- Pemain yang pindah tim: golnya tetap tercatat untuk tim saat ia
  mencetak gol itu. Tim yang ditampilkan adalah tim dengan gol
  terbanyak untuk pemain itu; bila seri, tim tempat gol terakhirnya
  dicetak. Rincian per tim tetap disimpan di `per_tim` supaya CLI bisa
  menampilkannya.
- Urutan: gol terbanyak dulu, seri diurutkan nama pemain (A-Z) supaya
  urutan selalu pasti.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .model import Liga


@dataclass
class BarisPencetak:
    nama: str
    tim_id: str  # tim yang ditampilkan (gol terbanyak / terakhir bila seri)
    tim_nama: str
    gol: int = 0
    per_tim: dict[str, int] = field(default_factory=dict)  # tim_id -> gol


def hitung_top_skor(liga: Liga, batas: int | None = None) -> list[BarisPencetak]:
    """Daftar pencetak gol terbanyak; `batas` membatasi jumlah baris."""
    if batas is not None and batas < 1:
        raise ValueError("Batas top-skor harus 1 atau lebih.")
    nama_tim = {t.id: t.nama for t in liga.tim}
    pemain: dict[str, dict] = {}
    for p in liga.pertandingan:
        if not p.selesai:
            continue
        for x in p.pencetak:
            nama = " ".join(str(x.get("nama", "")).split())
            if not nama:
                continue
            tim_id = str(x.get("tim", ""))
            data = pemain.setdefault(
                nama.lower(),
                {"nama": nama, "gol": 0, "per_tim": {}, "terakhir": {}},
            )
            data["gol"] += 1
            data["per_tim"][tim_id] = data["per_tim"].get(tim_id, 0) + 1
            # Urutan kemunculan gol terakhir per tim, untuk seri gol per tim.
            data["terakhir"][tim_id] = max(data["terakhir"].values(), default=0) + 1
    baris = []
    for data in pemain.values():
        tim_id = max(
            data["per_tim"],
            key=lambda t: (data["per_tim"][t], data["terakhir"].get(t, 0)),
        )
        baris.append(BarisPencetak(
            nama=data["nama"],
            tim_id=tim_id,
            tim_nama=nama_tim.get(tim_id, tim_id),
            gol=data["gol"],
            per_tim=dict(data["per_tim"]),
        ))
    baris.sort(key=lambda b: (-b.gol, b.nama.lower()))
    return baris[:batas] if batas is not None else baris
