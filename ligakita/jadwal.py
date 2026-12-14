"""Mesin jadwal round-robin LigaKita.

Konstruksi lingkaran aljabar: tim-tim diindeks ``0..m-1`` dengan ``m``
ganjil, ditambah satu peserta tetap (sebut saja ``inf``). Pada putaran
``r`` (0 sampai ``m-1``), ``inf`` melawan tim ``r``, dan untuk
``k = 1..m//2`` tim ``(r+k) mod m`` berpasangan dengan ``(r-k) mod m``.
Hasilnya setiap pasangan tim bertemu tepat sekali dalam satu putaran
penuh, dan tidak ada tim yang bermain dua kali dalam putaran yang sama.

- Jumlah tim genap ``n``: ``m = n - 1`` dan tim terakhir menjadi
  peserta tetap ``inf``; ada ``n - 1`` putaran dengan ``n / 2``
  pertandingan per putaran.
- Jumlah tim ganjil ``n``: ``m = n`` dan ``inf`` adalah tim semu;
  ada ``n`` putaran dan tiap putaran satu tim libur (bye), bergilir
  ke semua tim. Tim yang libur tidak disimpan sebagai pertandingan —
  ia bisa diturunkan dari daftar tim yang tidak bermain pada putaran
  itu.
- Dua putaran (kandang-tandang): putaran kedua adalah cermin putaran
  pertama dengan kandang/tandang ditukar DAN urutan putaran dibalik,
  sehingga tiap pasangan bertemu sekali di kandang masing-masing.

Penentuan kandang/tandang mengikuti pola konstruksi di atas: ``inf``
jadi tuan rumah bila ``r`` genap; untuk pasangan ``k``, tim
``(r+k) mod m`` jadi tuan rumah bila ``k`` ganjil, sebaliknya bila
``k`` genap. Pola ini membuat kandang dan tandang bergantian secara
merata: selisih kandang-tandang tiap tim paling banyak satu (tepat
sama untuk dua putaran), dan tidak ada tim yang kandang atau tandang
tiga kali beruntun — rentetan terpanjang dua, termasuk melewati batas
antara putaran pertama dan kedua.
"""

from __future__ import annotations

from datetime import date, timedelta

from .model import Liga, Pertandingan


def _satu_putaran_penuh(id_tim: list[str]) -> list[list[tuple[str, str]]]:
    """Susun satu putaran penuh round-robin dari daftar id tim.

    Mengembalikan daftar putaran; tiap putaran adalah daftar pasangan
    ``(kandang, tandang)``. Tim yang libur (bye) tidak muncul.
    """
    if len(id_tim) % 2 == 0:
        lingkaran = id_tim[:-1]
        tetap: str | None = id_tim[-1]
    else:
        lingkaran = list(id_tim)
        tetap = None  # tim semu: lawannya libur pada putaran itu
    m = len(lingkaran)
    putaran_semua: list[list[tuple[str, str]]] = []
    for r in range(m):
        pertandingan: list[tuple[str, str]] = []
        if tetap is not None:
            if r % 2 == 0:
                pertandingan.append((tetap, lingkaran[r]))
            else:
                pertandingan.append((lingkaran[r], tetap))
        for k in range(1, m // 2 + 1):
            a = lingkaran[(r + k) % m]
            b = lingkaran[(r - k) % m]
            if k % 2 == 1:
                pertandingan.append((a, b))
            else:
                pertandingan.append((b, a))
        putaran_semua.append(pertandingan)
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
        # Cermin kandang/tandang dengan urutan putaran dibalik, supaya
        # rentetan kandang/tandang tetap paling panjang dua melewati
        # batas antarputaran.
        cermin = [
            [(tandang, kandang) for kandang, tandang in putaran]
            for putaran in reversed(putaran_semua)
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
