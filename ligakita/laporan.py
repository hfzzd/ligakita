"""Laporan Markdown LigaKita: ringkasan siap dibagikan.

Satu berkas Markdown berisi identitas liga, klasemen, hasil
pertandingan per putaran, jadwal yang belum dimainkan, dan pencetak
gol terbanyak — cocok ditempel ke grup WhatsApp (lewat berkas), blog,
atau dicetak untuk papan pengumuman.

Nama tim/pemain yang mengandung karakter khusus Markdown (`|`, baris
baru) di-escape supaya tabel tidak rusak.
"""

from __future__ import annotations

from .klasemen import hitung_klasemen
from .model import Liga
from .pencetak import hitung_top_skor


def _aman(teks: object) -> str:
    """Escape teks untuk sel tabel / baris Markdown."""
    return " ".join(str(teks).split()).replace("|", "\\|")


def buat_laporan(liga: Liga) -> str:
    """Susun laporan Markdown lengkap untuk satu liga."""
    nama = {t.id: t.nama for t in liga.tim}
    selesai = [p for p in liga.pertandingan if p.selesai]
    belum = [p for p in liga.pertandingan if not p.selesai]

    baris: list[str] = [
        f"# {_aman(liga.nama)}",
        "",
        f"- Olahraga: {_aman(liga.olahraga)}",
        f"- Musim: {_aman(liga.musim)}",
        f"- Tim peserta: {len(liga.tim)}",
        f"- Pertandingan: {len(selesai)} selesai dari "
        f"{len(liga.pertandingan)} ({len(belum)} belum dimainkan)",
        "",
        "## Klasemen",
        "",
    ]

    if not liga.tim:
        baris += ["Belum ada tim peserta.", ""]
    else:
        baris += [
            "| # | Tim | M | Mn | S | K | GM | GK | SG | Poin |",
            "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for i, b in enumerate(hitung_klasemen(liga), start=1):
            baris.append(
                f"| {i} | {_aman(b.nama)} | {b.main} | {b.menang} | "
                f"{b.seri} | {b.kalah} | {b.gol_masuk} | {b.gol_kebobolan} "
                f"| {b.selisih:+d} | {b.poin} |"
            )
        baris += [
            "",
            "_M=main, Mn=menang, S=seri, K=kalah, GM=gol masuk, "
            "GK=gol kebobolan, SG=selisih gol. Seri poin diurutkan "
            "selisih gol, gol masuk, lalu head-to-head._",
            "",
        ]

    baris += ["## Hasil pertandingan", ""]
    if not selesai:
        baris += ["Belum ada pertandingan yang selesai.", ""]
    else:
        for nomor in sorted({p.putaran for p in selesai}):
            laga = [p for p in selesai if p.putaran == nomor]
            tanggal = next((p.tanggal for p in laga if p.tanggal), "")
            kepala = f"### Putaran {nomor}"
            if tanggal:
                kepala += f" ({tanggal})"
            baris += [kepala, ""]
            for p in laga:
                teks = (
                    f"- {_aman(nama.get(p.kandang, p.kandang))} "
                    f"**{p.gol_kandang}-{p.gol_tandang}** "
                    f"{_aman(nama.get(p.tandang, p.tandang))}"
                )
                if p.pencetak:
                    daftar = ", ".join(
                        f"{_aman(x.get('nama', ''))} "
                        f"({_aman(nama.get(x.get('tim', ''), x.get('tim', '')))})"
                        for x in p.pencetak
                    )
                    teks += f" — pencetak gol: {daftar}"
                baris.append(teks)
            baris.append("")

    baris += ["## Jadwal berikutnya", ""]
    if not liga.pertandingan:
        baris += ["Belum ada jadwal pertandingan.", ""]
    elif not belum:
        baris += ["Semua pertandingan sudah selesai. Musim tuntas!", ""]
    else:
        for nomor in sorted({p.putaran for p in belum}):
            laga = [p for p in belum if p.putaran == nomor]
            tanggal = next((p.tanggal for p in laga if p.tanggal), "")
            kepala = f"### Putaran {nomor}"
            if tanggal:
                kepala += f" ({tanggal})"
            baris += [kepala, ""]
            for p in laga:
                baris.append(
                    f"- {_aman(nama.get(p.kandang, p.kandang))} vs "
                    f"{_aman(nama.get(p.tandang, p.tandang))}"
                )
            baris.append("")

    baris += ["## Pencetak gol terbanyak", ""]
    top = hitung_top_skor(liga)
    if not top:
        baris += ["Belum ada pencetak gol tercatat.", ""]
    else:
        baris += [
            "| # | Pemain | Tim | Gol |",
            "|---:|---|---|---:|",
        ]
        for i, b in enumerate(top, start=1):
            tim_teks = _aman(b.tim_nama)
            lain = [(nama.get(t, t), g) for t, g in b.per_tim.items()
                    if t != b.tim_id]
            if lain:
                rincian = ", ".join(
                    f"{g} gol untuk {_aman(t)}" for t, g in lain)
                tim_teks += f" (juga {rincian})"
            baris.append(f"| {i} | {_aman(b.nama)} | {tim_teks} | {b.gol} |")
        baris.append("")

    baris += ["---", "", "_Dibuat dengan LigaKita._", ""]
    return "\n".join(baris)
