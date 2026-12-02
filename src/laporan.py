"""Laporan dan pemeriksaan kualitas data pengguna Palantir.

Fungsi murni (tanpa Streamlit) supaya mudah diuji: memeriksa kesehatan tabel lembaga dan kontroversi, menyusun
laporan Markdown, dan membuat teks ringkas yang siap dibagikan.
"""
from __future__ import annotations

import pandas as pd

from src import analisis

KEPASTIAN_SAH = {"Resmi", "Laporan media", "Dugaan"}


def cek_kualitas(df: pd.DataFrame, kon: pd.DataFrame) -> pd.DataFrame:
    """Pemeriksaan kualitas lembaga pengguna dan kontroversi: kolom pemeriksaan, nilai, status ("ok" / "perhatian")."""
    baris: list[tuple[str, str, str]] = []

    def catat(nama: str, nilai: int | float | str, bermasalah: bool) -> None:
        baris.append((nama, str(nilai), "perhatian" if bermasalah else "ok"))

    catat("Lembaga pengguna", len(df), len(df) == 0)
    if not df.empty:
        dobel = int(df["id"].duplicated().sum())
        catat("ID lembaga ganda", dobel, dobel > 0)
        mulai = pd.to_numeric(df["tahun_mulai"], errors="coerce")
        akhir = pd.to_numeric(df["tahun_akhir"], errors="coerce")
        mulai_kosong = int(mulai.isna().sum())
        catat("Tahun mulai kosong", mulai_kosong, mulai_kosong > 0)
        terbalik = int((akhir < mulai).sum())
        catat("Tahun akhir sebelum tahun mulai", terbalik, terbalik > 0)
        berakhir_tanpa_tahun = int(((df["status"] == "Berakhir") & akhir.isna()).sum())
        catat("Status Berakhir tanpa tahun akhir", berakhir_tanpa_tahun, berakhir_tanpa_tahun > 0)
        nilai = pd.to_numeric(df["nilai_asli_juta"], errors="coerce")
        mata_uang = df["mata_uang"].fillna("").astype(str).str.strip()
        tanpa_mata_uang = int((nilai.notna() & mata_uang.eq("")).sum())
        catat("Nilai kontrak tanpa mata uang", tanpa_mata_uang, tanpa_mata_uang > 0)
        kepastian_asing = int((~df["kepastian"].isin(KEPASTIAN_SAH)).sum())
        catat("Kepastian di luar daftar", kepastian_asing, kepastian_asing > 0)
        if {"lat", "lon"} <= set(df.columns):
            lat = pd.to_numeric(df["lat"], errors="coerce")
            lon = pd.to_numeric(df["lon"], errors="coerce")
            tanpa_koordinat = int((lat.isna() | lon.isna() | (lat.abs() > 90) | (lon.abs() > 180)).sum())
            catat("Koordinat kosong atau di luar jangkauan", tanpa_koordinat, tanpa_koordinat > 0)
        if not kon.empty and "kontroversi" in df.columns:
            dikenal = set(kon["id"].astype(str))
            rujukan = df["kontroversi"].fillna("").astype(str).str.split(";").explode().str.strip()
            rujukan = rujukan[rujukan != ""]
            menggantung = int((~rujukan.isin(dikenal)).sum())
            catat("Rujukan kontroversi yang tidak ada", menggantung, menggantung > 0)

    catat("Kontroversi", len(kon), False)
    if not kon.empty:
        kon_dobel = int(kon["id"].duplicated().sum())
        catat("ID kontroversi ganda", kon_dobel, kon_dobel > 0)
        if "sumber_url" in kon.columns:
            tanpa_sumber = int(kon["sumber_url"].fillna("").astype(str).str.strip().eq("").sum())
            catat("Kontroversi tanpa URL sumber", tanpa_sumber, tanpa_sumber > 0)

    return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])
