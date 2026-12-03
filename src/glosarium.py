"""Glosarium istilah pelanggan Palantir.

APA: daftar istilah yang sering muncul di aplikasi beserta penjelasan singkatnya, plus pencarian yang
tidak peka huruf besar dan aksen. MENGAPA: banyak singkatan teknis di grafik dan tabel; pembaca baru
bisa langsung mencari artinya tanpa meninggalkan aplikasi.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Mapping

GLOSARIUM: dict[str, str] = {
    'Gotham': (
        'Platform Palantir untuk intelijen, pertahanan, dan penegakan hukum.'
    ),
    'Foundry': (
        'Platform Palantir untuk integrasi dan analisis data di perusahaan dan instansi sipil.'
    ),
    'AIP': (
        'Artificial Intelligence Platform, lapisan AI Palantir di atas Foundry dan Gotham.'
    ),
    'Apollo': (
        'Sistem Palantir untuk memasang dan memperbarui perangkat lunak di banyak lingkungan.'
    ),
    'SEC EDGAR': (
        'Basis data laporan resmi perusahaan publik AS, termasuk laporan tahunan Palantir.'
    ),
    '10-K': (
        'Laporan tahunan wajib perusahaan publik AS ke SEC.'
    ),
    'Kepastian sumber': (
        'Resmi berarti dari dokumen pemerintah atau perusahaan; laporan media berarti belum dikonfirmasi pihak terkait.'
    ),
    'Status rintisan': (
        'Kerja sama masih uji coba atau proyek awal.'
    ),
    'Ditinjau ulang': (
        'Kontrak atau kerja sama sedang dievaluasi, misalnya karena kritik publik.'
    ),
    'Sektor': (
        'Bidang pelanggan, misalnya pertahanan, kesehatan, atau kepolisian.'
    ),
    'Nilai kontrak': (
        'Angka yang dilaporkan untuk sebuah kerja sama; tidak selalu tersedia.'
    ),
}


def normalkan(teks: str) -> str:
    """Huruf kecil, tanpa aksen, spasi dirapikan: "  Café " -> "cafe"."""
    teks = unicodedata.normalize("NFKD", str(teks or ""))
    teks = "".join(c for c in teks if not unicodedata.combining(c))
    return " ".join(teks.casefold().split())


def cari_istilah(kueri: str, glosarium: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """Istilah yang cocok dengan kueri, sebagai daftar (istilah, penjelasan).

    Cocok di nama istilah didahulukan, lalu cocok di penjelasan; masing-masing urut abjad.
    Kueri kosong mengembalikan seluruh glosarium dalam urutan abjad.
    """
    glosarium = GLOSARIUM if glosarium is None else glosarium
    urut = sorted(glosarium.items(), key=lambda kv: normalkan(kv[0]))
    k = normalkan(kueri)
    if not k:
        return urut
    di_nama = [kv for kv in urut if k in normalkan(kv[0])]
    di_arti = [kv for kv in urut if k not in normalkan(kv[0]) and k in normalkan(kv[1])]
    return di_nama + di_arti
