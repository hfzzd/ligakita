"""CLI LigaKita.

Perintah:
  ligakita buat <berkas> --nama ... --olahraga ... --musim ...
  ligakita tambah-tim <berkas> <nama> [--kota ...] [--pelatih ...]
  ligakita hapus-tim <berkas> <nama>
  ligakita daftar-tim <berkas>
  ligakita info <berkas>
  ligakita buat-jadwal <berkas> [--putaran 1|2] [--mulai YYYY-MM-DD]
                                [--jeda-hari N] [--timpa]
  ligakita jadwal <berkas> [--putaran N] [--tim "Nama Tim"]
                           [--selesai | --belum]
  ligakita catat-hasil <berkas> <id> <skor> [--pencetak "Nama=Tim; ..."]
                                            [--koreksi]
  ligakita klasemen <berkas>
  ligakita top-skor <berkas> [--batas N]
  ligakita laporan <berkas> [--ke berkas.md] [--timpa]
  ligakita ekspor <berkas> --jenis klasemen|jadwal|top-skor
                           [--ke berkas.csv] [--timpa]

Kode keluar: 0 berhasil, 2 kesalahan (berkas tidak ada, data tidak sah,
atau perintah tidak valid).
"""

from __future__ import annotations

import argparse
import sys
from datetime import date

from . import __version__
from .ekspor import JENIS_EKSPOR, buat_csv
from .jadwal import buat_jadwal, tim_libur
from .klasemen import hitung_klasemen
from .laporan import buat_laporan
from .model import Liga
from .pencetak import hitung_top_skor
from .penyimpanan import muat, simpan


def _muat_atau_keluar(path: str) -> Liga:
    try:
        return muat(path)
    except FileNotFoundError:
        print(f"Berkas liga '{path}' tidak ditemukan. Buat dulu dengan 'ligakita buat'.",
              file=sys.stderr)
        raise SystemExit(2)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(2)


def _simpan_atau_keluar(liga: Liga, path: str) -> None:
    try:
        simpan(liga, path)
    except OSError as e:
        print(f"Tidak bisa menyimpan ke '{path}': {e}", file=sys.stderr)
        raise SystemExit(2)


def _perintah_buat(args: argparse.Namespace) -> int:
    liga = Liga(nama=args.nama, olahraga=args.olahraga, musim=args.musim)
    _simpan_atau_keluar(liga, args.berkas)
    print(f"Liga '{liga.nama}' ({liga.olahraga}, musim {liga.musim}) dibuat: {args.berkas}")
    return 0


def _perintah_tambah_tim(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    try:
        tim = liga.tambah_tim(args.nama, kota=args.kota, pelatih=args.pelatih)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    _simpan_atau_keluar(liga, args.berkas)
    info = f"Tim '{tim.nama}' ditambahkan ke liga '{liga.nama}'."
    if tim.kota:
        info += f" Kota: {tim.kota}."
    if tim.pelatih:
        info += f" Pelatih: {tim.pelatih}."
    print(info)
    return 0


def _perintah_hapus_tim(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    try:
        tim = liga.hapus_tim(args.nama)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    _simpan_atau_keluar(liga, args.berkas)
    print(f"Tim '{tim.nama}' dihapus dari liga '{liga.nama}'.")
    return 0


def _perintah_daftar_tim(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    if not liga.tim:
        print(f"Liga '{liga.nama}' belum punya tim. Tambah dengan 'ligakita tambah-tim'.")
        return 0
    print(f"Tim peserta {liga.nama} ({len(liga.tim)} tim):")
    for i, tim in enumerate(liga.tim, start=1):
        tambahan = []
        if tim.kota:
            tambahan.append(tim.kota)
        if tim.pelatih:
            tambahan.append(f"pelatih {tim.pelatih}")
        ekor = f" ({', '.join(tambahan)})" if tambahan else ""
        print(f"  {i}. {tim.nama}{ekor}")
    return 0


def _perintah_info(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    print(f"Liga: {liga.nama}")
    print(f"Olahraga: {liga.olahraga}")
    print(f"Musim: {liga.musim}")
    print(f"Tim: {len(liga.tim)}")
    selesai = sum(1 for p in liga.pertandingan if p.selesai)
    print(f"Pertandingan: {selesai} selesai dari {len(liga.pertandingan)} "
          f"({len(liga.pertandingan) - selesai} belum dimainkan)")
    return 0


def _perintah_buat_jadwal(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    if liga.pertandingan:
        if any(p.selesai for p in liga.pertandingan):
            print(
                "Jadwal tidak bisa dibuat ulang: sudah ada pertandingan "
                "yang selesai dan skornya tercatat.",
                file=sys.stderr,
            )
            return 2
        if not args.timpa:
            print(
                f"Liga '{liga.nama}' sudah punya {len(liga.pertandingan)} "
                "pertandingan terjadwal. Pakai --timpa untuk menggantinya.",
                file=sys.stderr,
            )
            return 2
    mulai = None
    if args.mulai:
        try:
            mulai = date.fromisoformat(args.mulai)
        except ValueError:
            print(
                f"Tanggal mulai '{args.mulai}' tidak sah, pakai format "
                "YYYY-MM-DD, contoh: 2027-01-04.",
                file=sys.stderr,
            )
            return 2
    try:
        jadwal = buat_jadwal(
            liga,
            jumlah_putaran=args.putaran,
            mulai=mulai,
            jeda_hari=args.jeda_hari,
        )
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    liga.pertandingan = jadwal
    _simpan_atau_keluar(liga, args.berkas)
    jumlah_putaran = max(p.putaran for p in jadwal)
    pesan = (
        f"Jadwal dibuat untuk liga '{liga.nama}': {len(jadwal)} pertandingan "
        f"dalam {jumlah_putaran} putaran ({len(liga.tim)} tim)."
    )
    if mulai is not None:
        pesan += f" Putaran pertama {jadwal[0].tanggal}, jeda {args.jeda_hari} hari."
    print(pesan)
    return 0


def _perintah_jadwal(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    if not liga.pertandingan:
        print(
            f"Liga '{liga.nama}' belum punya jadwal. "
            "Buat dengan 'ligakita buat-jadwal'."
        )
        return 0
    tim = None
    if args.tim:
        tim = liga.cari_tim(args.tim)
        if tim is None:
            print(f"Tim '{args.tim}' tidak ditemukan.", file=sys.stderr)
            return 2
    nama = {t.id: t.nama for t in liga.tim}
    putaran_ada = sorted({p.putaran for p in liga.pertandingan})
    if args.putaran is not None and args.putaran not in putaran_ada:
        print(
            f"Putaran {args.putaran} tidak ada; jadwal punya putaran "
            f"1-{putaran_ada[-1]}.",
            file=sys.stderr,
        )
        return 2
    # Filter status: None = semua, True = selesai saja, False = belum saja.
    status = True if args.selesai else False if args.belum else None
    judul = f"Jadwal {liga.nama}"
    if tim is not None:
        judul += f" — {tim.nama}"
    if status is True:
        judul += " — pertandingan selesai"
    elif status is False:
        judul += " — pertandingan belum dimainkan"
    bagian: list[str] = []
    for nomor in putaran_ada:
        if args.putaran is not None and nomor != args.putaran:
            continue
        laga = [p for p in liga.pertandingan if p.putaran == nomor]
        tanggal = next((p.tanggal for p in laga if p.tanggal), "")
        if tim is not None:
            laga = [p for p in laga if tim.id in (p.kandang, p.tandang)]
        kepala = f"Putaran {nomor}"
        if tanggal:
            kepala += f" ({tanggal})"
        if status is None and tim is not None and not laga:
            bagian.append(f"{kepala}: {tim.nama} libur (bye)")
            continue
        if status is not None:
            laga = [p for p in laga if p.selesai is status]
            if not laga:
                continue  # putaran tanpa laga yang cocok tidak ditampilkan
        baris_bagian = [kepala + ":"]
        for p in laga:
            baris = (f"  #{p.id} {nama.get(p.kandang, p.kandang)} vs "
                     f"{nama.get(p.tandang, p.tandang)}")
            if p.selesai:
                baris += f" — {p.gol_kandang}-{p.gol_tandang}"
            baris_bagian.append(baris)
        if status is None and tim is None:
            for libur in tim_libur(liga, nomor):
                baris_bagian.append(f"  {libur} libur (bye)")
        bagian.append("\n".join(baris_bagian))
    if not bagian:
        sebutan = "selesai" if status else "yang belum dimainkan"
        print(f"Tidak ada pertandingan {sebutan} yang cocok di jadwal "
              f"{liga.nama}.")
        return 0
    print(judul + ":")
    print("\n".join(bagian))
    return 0


def _urai_pencetak(teks: str) -> list[dict]:
    hasil = []
    for bagian in teks.split(";"):
        bagian = bagian.strip()
        if not bagian:
            continue
        if "=" not in bagian:
            raise ValueError(
                f"Format pencetak gol '{bagian}' tidak sah, "
                "pakai Nama=Nama Tim, dipisah titik koma.")
        nama, tim = bagian.split("=", 1)
        hasil.append({"nama": nama.strip(), "tim": tim.strip()})
    return hasil


def _perintah_catat_hasil(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    bagian = args.skor.replace(":", "-").split("-")
    if len(bagian) != 2 or not all(b.strip().isdigit() for b in bagian):
        print(f"Skor '{args.skor}' tidak sah, pakai format seperti 3-1.",
              file=sys.stderr)
        return 2
    try:
        # None = --pencetak tidak diisi (koreksi mempertahankan pencetak
        # lama); "" = diisi kosong, memang mau dikosongkan.
        pencetak = _urai_pencetak(args.pencetak) if args.pencetak is not None else None
        laga = liga.catat_hasil(args.id, int(bagian[0]), int(bagian[1]),
                                pencetak=pencetak, koreksi=args.koreksi)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    _simpan_atau_keluar(liga, args.berkas)
    nama = {t.id: t.nama for t in liga.tim}
    print(f"Hasil dicatat: {nama.get(laga.kandang, laga.kandang)} "
          f"{laga.gol_kandang}-{laga.gol_tandang} "
          f"{nama.get(laga.tandang, laga.tandang)} "
          f"(pertandingan #{laga.id}, putaran {laga.putaran}).")
    if laga.pencetak:
        daftar = ", ".join(
            f"{x['nama']} ({nama.get(x['tim'], x['tim'])})" for x in laga.pencetak)
        print(f"Pencetak gol: {daftar}.")
    return 0


def _perintah_klasemen(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    if not liga.tim:
        print(f"Liga '{liga.nama}' belum punya tim. Tambah dengan 'ligakita tambah-tim'.")
        return 0
    selesai = sum(1 for p in liga.pertandingan if p.selesai)
    print(f"Klasemen {liga.nama} ({selesai} dari {len(liga.pertandingan)} "
          "pertandingan selesai):")
    lebar = max(len(b.nama) for b in hitung_klasemen(liga))
    print(f"  {'#':>2}  {'Tim':<{lebar}}  {'M':>2} {'Mn':>2} {'S':>2} {'K':>2} "
          f"{'GM':>3} {'GK':>3} {'SG':>4} {'Poin':>4}")
    for i, b in enumerate(hitung_klasemen(liga), start=1):
        print(f"  {i:>2}  {b.nama:<{lebar}}  {b.main:>2} {b.menang:>2} "
              f"{b.seri:>2} {b.kalah:>2} {b.gol_masuk:>3} {b.gol_kebobolan:>3} "
              f"{b.selisih:>+4} {b.poin:>4}")
    print("M=main Mn=menang S=seri K=kalah GM=gol masuk GK=gol kebobolan "
          "SG=selisih gol. Seri poin diurutkan selisih gol, gol masuk, "
          "lalu head-to-head.")
    return 0


def _perintah_top_skor(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    try:
        semua = hitung_top_skor(liga)
        baris = hitung_top_skor(liga, batas=args.batas)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    if not semua:
        print(f"Belum ada pencetak gol tercatat di liga '{liga.nama}'. "
              "Catat hasil dengan 'ligakita catat-hasil ... --pencetak "
              "\"Nama=Nama Tim\"'.")
        return 0
    nama_tim = {t.id: t.nama for t in liga.tim}
    print(f"Pencetak gol terbanyak {liga.nama} "
          f"({len(semua)} pemain tercatat):")
    lebar_nama = max(len(b.nama) for b in baris)
    lebar_tim = max(len(b.tim_nama) for b in baris)
    print(f"  {'#':>2}  {'Pemain':<{lebar_nama}}  {'Tim':<{lebar_tim}}  {'Gol':>3}")
    for i, b in enumerate(baris, start=1):
        teks = (f"  {i:>2}  {b.nama:<{lebar_nama}}  "
                f"{b.tim_nama:<{lebar_tim}}  {b.gol:>3}")
        lain = [(nama_tim.get(t, t), g) for t, g in b.per_tim.items()
                if t != b.tim_id]
        if lain:
            rincian = ", ".join(f"{g} gol untuk {t}" for t, g in lain)
            teks += f"  (juga {rincian})"
        print(teks)
    print("Nama pemain tidak peka huruf besar/kecil. Pemain pindah tim "
          "ditampilkan dengan tim bergol terbanyak (seri: tim gol "
          "terakhirnya).")
    return 0


def _tulis_atau_cetak(teks: str, tujuan: str, timpa: bool, sebutan: str) -> int:
    """Cetak ke layar, atau tulis ke berkas tujuan (tanpa menimpa diam-diam)."""
    if not tujuan:
        print(teks, end="" if teks.endswith("\n") else "\n")
        return 0
    import os
    if os.path.exists(tujuan) and not timpa:
        print(f"Berkas '{tujuan}' sudah ada. Pakai --timpa untuk menggantinya.",
              file=sys.stderr)
        return 2
    try:
        with open(tujuan, "w", encoding="utf-8", newline="\n") as f:
            f.write(teks)
    except OSError as e:
        print(f"Tidak bisa menulis {sebutan} ke '{tujuan}': {e}", file=sys.stderr)
        return 2
    print(f"{sebutan.capitalize()} ditulis ke {tujuan}.")
    return 0


def _perintah_laporan(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    return _tulis_atau_cetak(buat_laporan(liga), args.ke, args.timpa, "laporan")


def _perintah_ekspor(args: argparse.Namespace) -> int:
    liga = _muat_atau_keluar(args.berkas)
    return _tulis_atau_cetak(
        buat_csv(liga, args.jenis), args.ke, args.timpa,
        f"ekspor {args.jenis}")


def buat_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ligakita",
        description="Manajemen liga olahraga amatir Indonesia (offline, berbahasa Indonesia).",
    )
    parser.add_argument("--version", action="version", version=f"LigaKita {__version__}")
    sub = parser.add_subparsers(dest="perintah", required=True)

    p_buat = sub.add_parser("buat", help="Buat berkas liga baru.")
    p_buat.add_argument("berkas", help="Berkas liga, contoh: liga-futsal.liga.json")
    p_buat.add_argument("--nama", required=True, help="Nama liga.")
    p_buat.add_argument("--olahraga", required=True, help="Cabang olahraga, contoh: Futsal.")
    p_buat.add_argument("--musim", required=True, help="Musim, contoh: 2026/2027.")
    p_buat.set_defaults(fungsi=_perintah_buat)

    p_tambah = sub.add_parser("tambah-tim", help="Tambah tim ke liga.")
    p_tambah.add_argument("berkas", help="Berkas liga.")
    p_tambah.add_argument("nama", help="Nama tim.")
    p_tambah.add_argument("--kota", default="", help="Kota asal tim.")
    p_tambah.add_argument("--pelatih", default="", help="Nama pelatih.")
    p_tambah.set_defaults(fungsi=_perintah_tambah_tim)

    p_hapus = sub.add_parser("hapus-tim", help="Hapus tim dari liga.")
    p_hapus.add_argument("berkas", help="Berkas liga.")
    p_hapus.add_argument("nama", help="Nama atau id tim.")
    p_hapus.set_defaults(fungsi=_perintah_hapus_tim)

    p_daftar = sub.add_parser("daftar-tim", help="Tampilkan daftar tim peserta.")
    p_daftar.add_argument("berkas", help="Berkas liga.")
    p_daftar.set_defaults(fungsi=_perintah_daftar_tim)

    p_info = sub.add_parser("info", help="Tampilkan ringkasan liga.")
    p_info.add_argument("berkas", help="Berkas liga.")
    p_info.set_defaults(fungsi=_perintah_info)

    p_buat_jadwal = sub.add_parser(
        "buat-jadwal", help="Buat jadwal round-robin untuk semua tim."
    )
    p_buat_jadwal.add_argument("berkas", help="Berkas liga.")
    p_buat_jadwal.add_argument(
        "--putaran", type=int, choices=[1, 2], default=1,
        help="1 = sekali bertemu, 2 = kandang-tandang (bawaan 1).",
    )
    p_buat_jadwal.add_argument(
        "--mulai", default="",
        help="Tanggal putaran pertama, format YYYY-MM-DD (opsional).",
    )
    p_buat_jadwal.add_argument(
        "--jeda-hari", type=int, default=7,
        help="Jarak hari antarputaran bila --mulai diisi (bawaan 7).",
    )
    p_buat_jadwal.add_argument(
        "--timpa", action="store_true",
        help="Ganti jadwal lama yang belum ada hasil pertandingannya.",
    )
    p_buat_jadwal.set_defaults(fungsi=_perintah_buat_jadwal)

    p_jadwal = sub.add_parser("jadwal", help="Tampilkan jadwal pertandingan.")
    p_jadwal.add_argument("berkas", help="Berkas liga.")
    p_jadwal.add_argument(
        "--putaran", type=int, default=None,
        help="Tampilkan satu putaran saja.",
    )
    p_jadwal.add_argument(
        "--tim", default="",
        help="Tampilkan jadwal satu tim saja (nama atau id).",
    )
    grup_status = p_jadwal.add_mutually_exclusive_group()
    grup_status.add_argument(
        "--selesai", action="store_true",
        help="Tampilkan pertandingan yang sudah selesai saja "
             "(bisa digabung --putaran/--tim, tidak bisa dengan --belum).")
    grup_status.add_argument(
        "--belum", action="store_true",
        help="Tampilkan pertandingan yang belum dimainkan saja "
             "(bisa digabung --putaran/--tim, tidak bisa dengan --selesai).")
    p_jadwal.set_defaults(fungsi=_perintah_jadwal)

    p_hasil = sub.add_parser("catat-hasil", help="Catat skor pertandingan.")
    p_hasil.add_argument("berkas", help="Berkas liga.")
    p_hasil.add_argument("id", type=int, help="Nomor pertandingan (lihat jadwal).")
    p_hasil.add_argument("skor", help="Skor kandang-tandang, contoh: 3-1.")
    p_hasil.add_argument(
        "--pencetak", default=None,
        help='Pencetak gol: "Andi=Garuda FC; Budi=Elang Muda" (opsional, '
             "jumlahnya harus sama dengan gol tiap tim). Saat --koreksi "
             "tanpa --pencetak, pencetak lama dipertahankan bila masih "
             "cocok dengan skor baru.")
    p_hasil.add_argument(
        "--koreksi", action="store_true",
        help="Ganti hasil yang sudah tercatat sebelumnya.")
    p_hasil.set_defaults(fungsi=_perintah_catat_hasil)

    p_klasemen = sub.add_parser("klasemen", help="Tampilkan klasemen liga.")
    p_klasemen.add_argument("berkas", help="Berkas liga.")
    p_klasemen.set_defaults(fungsi=_perintah_klasemen)

    p_top = sub.add_parser("top-skor", help="Tampilkan pencetak gol terbanyak.")
    p_top.add_argument("berkas", help="Berkas liga.")
    p_top.add_argument(
        "--batas", type=int, default=10,
        help="Jumlah pemain yang ditampilkan (bawaan 10).")
    p_top.set_defaults(fungsi=_perintah_top_skor)

    p_laporan = sub.add_parser(
        "laporan", help="Buat laporan Markdown (klasemen, hasil, jadwal, top-skor).")
    p_laporan.add_argument("berkas", help="Berkas liga.")
    p_laporan.add_argument(
        "--ke", default="",
        help="Tulis laporan ke berkas ini (bawaan: tampilkan di layar).")
    p_laporan.add_argument(
        "--timpa", action="store_true",
        help="Ganti berkas tujuan bila sudah ada.")
    p_laporan.set_defaults(fungsi=_perintah_laporan)

    p_ekspor = sub.add_parser(
        "ekspor", help="Ekspor CSV klasemen, jadwal, atau top-skor.")
    p_ekspor.add_argument("berkas", help="Berkas liga.")
    p_ekspor.add_argument(
        "--jenis", required=True, choices=list(JENIS_EKSPOR),
        help="Data yang diekspor: klasemen, jadwal, atau top-skor.")
    p_ekspor.add_argument(
        "--ke", default="",
        help="Tulis CSV ke berkas ini (bawaan: tampilkan di layar).")
    p_ekspor.add_argument(
        "--timpa", action="store_true",
        help="Ganti berkas tujuan bila sudah ada.")
    p_ekspor.set_defaults(fungsi=_perintah_ekspor)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = buat_parser().parse_args(argv)
    return args.fungsi(args)


if __name__ == "__main__":
    raise SystemExit(main())
