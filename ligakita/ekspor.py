"""Ekspor CSV LigaKita: klasemen, jadwal/hasil, dan top-skor.

CSV memakai modul `csv` bawaan Python, jadi nama tim/pemain yang
mengandung koma, tanda kutip, atau baris baru dikutip dengan benar
dan aman dibuka di spreadsheet (Excel, LibreOffice, Google Sheets).
"""

from __future__ import annotations

import csv
import io

from .klasemen import hitung_klasemen
from .model import Liga
from .pencetak import hitung_top_skor

JENIS_EKSPOR = ("klasemen", "jadwal", "top-skor")


def _ke_csv(baris: list[list[object]]) -> str:
    keluaran = io.StringIO(newline="")
    penulis = csv.writer(keluaran, lineterminator="\n")
    penulis.writerows(baris)
    return keluaran.getvalue()


def csv_klasemen(liga: Liga) -> str:
    """Klasemen sebagai CSV: peringkat, tim, main, menang, ... poin."""
    baris: list[list[object]] = [[
        "peringkat", "tim", "main", "menang", "seri", "kalah",
        "gol_masuk", "gol_kebobolan", "selisih_gol", "poin",
    ]]
    for i, b in enumerate(hitung_klasemen(liga), start=1):
        baris.append([
            i, b.nama, b.main, b.menang, b.seri, b.kalah,
            b.gol_masuk, b.gol_kebobolan, b.selisih, b.poin,
        ])
    return _ke_csv(baris)


def csv_jadwal(liga: Liga) -> str:
    """Jadwal + hasil sebagai CSV (skor kosong bila belum dimainkan)."""
    nama = {t.id: t.nama for t in liga.tim}
    baris: list[list[object]] = [[
        "id", "putaran", "tanggal", "kandang", "tandang",
        "gol_kandang", "gol_tandang", "status", "pencetak_gol",
    ]]
    for p in sorted(liga.pertandingan, key=lambda x: (x.putaran, x.id)):
        pencetak = "; ".join(
            f"{x.get('nama', '')} ({nama.get(x.get('tim', ''), x.get('tim', ''))})"
            for x in p.pencetak
        )
        baris.append([
            p.id, p.putaran, p.tanggal,
            nama.get(p.kandang, p.kandang),
            nama.get(p.tandang, p.tandang),
            p.gol_kandang if p.gol_kandang is not None else "",
            p.gol_tandang if p.gol_tandang is not None else "",
            "selesai" if p.selesai else "belum dimainkan",
            pencetak,
        ])
    return _ke_csv(baris)


def csv_top_skor(liga: Liga) -> str:
    """Pencetak gol terbanyak sebagai CSV, termasuk rincian per tim."""
    nama = {t.id: t.nama for t in liga.tim}
    baris: list[list[object]] = [[
        "peringkat", "pemain", "tim", "gol", "rincian_per_tim",
    ]]
    for i, b in enumerate(hitung_top_skor(liga), start=1):
        rincian = "; ".join(
            f"{nama.get(t, t)}: {g}" for t, g in b.per_tim.items())
        baris.append([i, b.nama, b.tim_nama, b.gol, rincian])
    return _ke_csv(baris)


def buat_csv(liga: Liga, jenis: str) -> str:
    """Ekspor CSV sesuai jenis; jenis tak dikenal -> ValueError."""
    if jenis == "klasemen":
        return csv_klasemen(liga)
    if jenis == "jadwal":
        return csv_jadwal(liga)
    if jenis == "top-skor":
        return csv_top_skor(liga)
    raise ValueError(
        f"Jenis ekspor '{jenis}' tidak dikenal, pilih: "
        + ", ".join(JENIS_EKSPOR) + ".")
