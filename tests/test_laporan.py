"""Tes src/laporan.py: cek kualitas, laporan Markdown, teks bagikan."""
import pandas as pd

from src import analisis, laporan
from tests.test_analisis import contoh


def _idx(hasil: pd.DataFrame) -> pd.DataFrame:
    return hasil.set_index("pemeriksaan")


def _kon():
    return pd.DataFrame({
        "id": ["k1", "k2", "k3", "k4"],
        "judul": ["Gugatan Army", "Protes ICE", "Kebocoran data", "Audit Hessen"],
        "negara": ["Amerika Serikat", "Amerika Serikat", "Inggris", "Jerman"],
        "tahun": [2016, 2019, 2021, 2023],
        "jenis": ["Pengadaan & tender", "Hak sipil", "Privasi", "Hukum"],
        "hasil": ["Putusan pengadilan", "Berlanjut", "Investigasi", "Pembatasan"],
        "dampak": [3, 2, 2, 3],
        "ringkasan": [""] * 4,
        "sumber_nama": ["a", "b", "c", "d"],
        "sumber_url": ["https://a", "https://b", "https://c", "https://d"],
    })


def test_cek_kualitas_contoh_bersih():
    hasil = _idx(laporan.cek_kualitas(contoh(), _kon()))
    assert hasil.loc["Lembaga pengguna", "nilai"] == "5" and hasil.loc["Kontroversi", "nilai"] == "4"
    assert hasil.loc["ID lembaga ganda", "status"] == "ok"
    assert hasil.loc["Tahun akhir sebelum tahun mulai", "status"] == "ok"
    assert hasil.loc["Rujukan kontroversi yang tidak ada", "status"] == "ok"
    assert hasil.loc["Kontroversi tanpa URL sumber", "status"] == "ok"


def test_cek_kualitas_menangkap_masalah():
    df, kon = contoh(), _kon()
    df.loc[1, "id"] = "a"
    df.loc[2, "tahun_akhir"] = 2015  # sebelum mulai 2020
    df.loc[3, "status"] = "Berakhir"  # tanpa tahun akhir
    df.loc[0, "mata_uang"] = ""  # nilai 100 tanpa mata uang
    df.loc[4, "kepastian"] = "Rumor"
    df.loc[0, "kontroversi"] = "k1;k9"
    kon.loc[1, "id"] = "k1"
    kon.loc[2, "sumber_url"] = ""
    hasil = _idx(laporan.cek_kualitas(df, kon))
    assert hasil.loc["ID lembaga ganda", "nilai"] == "1"
    assert hasil.loc["Tahun akhir sebelum tahun mulai", "nilai"] == "1"
    assert hasil.loc["Status Berakhir tanpa tahun akhir", "nilai"] == "1"
    assert hasil.loc["Nilai kontrak tanpa mata uang", "nilai"] == "1"
    assert hasil.loc["Kepastian di luar daftar", "nilai"] == "1"
    assert hasil.loc["Rujukan kontroversi yang tidak ada", "nilai"] == "2"  # k9 dan k2 (id k2 diganti k1)
    assert hasil.loc["ID kontroversi ganda", "nilai"] == "1"
    assert hasil.loc["Kontroversi tanpa URL sumber", "status"] == "perhatian"


def test_cek_kualitas_kosong():
    hasil = _idx(laporan.cek_kualitas(contoh().iloc[0:0], _kon().iloc[0:0]))
    assert list(hasil.index) == ["Lembaga pengguna", "Kontroversi"]
    assert hasil.loc["Lembaga pengguna", "status"] == "perhatian"


def test_laporan_markdown_lengkap():
    teks = laporan.laporan_markdown(contoh(), _kon())
    assert teks.startswith("# Who Uses Palantir: peta pengguna Palantir")
    assert "Lembaga pengguna: **5** di **3** negara (+ 1 organisasi internasional)" in teks
    assert "Kontroversi terkait: **4**" in teks
    assert "| Amerika Serikat | 2 | Imigrasi & perbatasan, Militer & pertahanan |" in teks
    assert "## Per sektor" in teks and "| 2023 | Audit Hessen | Jerman | Pembatasan |" in teks


def test_laporan_markdown_kosong():
    assert "Tidak ada lembaga" in laporan.laporan_markdown(contoh().iloc[0:0], _kon())


def test_teks_bagikan_lengkap_dan_dipotong():
    teks = laporan.teks_bagikan(contoh(), _kon())
    assert teks.startswith("Who Uses Palantir: 5 lembaga di 3 negara memakai Palantir, terbanyak sektor Imigrasi & perbatasan (1).")
    assert "4 kontroversi tercatat." in teks and teks.endswith("#Palantir #surveillance") and len(teks) <= 280
    pendek = laporan.teks_bagikan(contoh(), _kon(), batas=40)
    assert len(pendek) <= 40 and pendek.endswith("…")


def test_teks_bagikan_kosong():
    assert "tidak ada lembaga" in laporan.teks_bagikan(contoh().iloc[0:0], _kon())
