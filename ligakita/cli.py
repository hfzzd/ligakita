"""CLI LigaKita.

Perintah:
  ligakita buat <berkas> --nama ... --olahraga ... --musim ...
  ligakita tambah-tim <berkas> <nama> [--kota ...] [--pelatih ...]
  ligakita hapus-tim <berkas> <nama>
  ligakita daftar-tim <berkas>
  ligakita info <berkas>

Kode keluar: 0 berhasil, 2 kesalahan (berkas tidak ada, data tidak sah,
atau perintah tidak valid).
"""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .model import Liga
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
    print(f"Pertandingan: {len(liga.pertandingan)}")
    return 0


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

    return parser


def main(argv: list[str] | None = None) -> int:
    args = buat_parser().parse_args(argv)
    return args.fungsi(args)


if __name__ == "__main__":
    raise SystemExit(main())
