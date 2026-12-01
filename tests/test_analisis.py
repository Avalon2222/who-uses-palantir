"""Uji fungsi analisis dengan data kecil buatan sendiri (tidak bergantung pada CSV)."""

import numpy as np
import pandas as pd
import pytest

from src import analisis


def contoh() -> pd.DataFrame:
    df = pd.DataFrame({
        "id": ["a", "b", "c", "d", "e"],
        "negara": ["Amerika Serikat", "Amerika Serikat", "Inggris", "Jerman", "Organisasi internasional (NATO)"],
        "iso3": ["USA", "USA", "GBR", "DEU", "BEL"],
        "lembaga": ["Army", "ICE", "NHS", "Polisi Hessen", "NATO"],
        "sektor": ["Militer & pertahanan", "Imigrasi & perbatasan", "Kesehatan", "Kepolisian", "Organisasi internasional"],
        "tahun_mulai": [2010, 2014, 2020, 2017, 2025],
        "tahun_akhir": pd.array([pd.NA, pd.NA, 2023, pd.NA, pd.NA], dtype="Int64"),
        "status": ["Aktif", "Aktif", "Berakhir", "Ditinjau ulang", "Aktif"],
        "kepastian": ["Resmi", "Resmi", "Laporan media", "Laporan media", "Resmi"],
        "nilai_asli_juta": [100.0, None, 10.0, 20.0, None],
        "mata_uang": ["USD", "", "GBP", "EUR", ""],
        "kontroversi": ["k1", "k2;k3", "", "k4", ""],
    })
    return analisis.lengkapi(df)


def test_konversi_kurs():
    assert analisis.nilai_usd_juta(10, "GBP") == pytest.approx(13.0)
    assert analisis.nilai_usd_juta(100, "USD") == 100.0
    assert analisis.nilai_usd_juta(None, "USD") is None
    assert analisis.nilai_usd_juta(5, "") is None
    with pytest.raises(ValueError):
        analisis.nilai_usd_juta(5, "IDR")


def test_lengkapi_menambah_kolom():
    df = contoh()
    assert df.loc[df["id"] == "c", "nilai_usd_juta"].iloc[0] == pytest.approx(13.0)
    assert df.loc[df["id"] == "b", "jumlah_kontroversi"].iloc[0] == 2
    assert df.loc[df["id"] == "e", "kawasan"].iloc[0] == "Organisasi internasional"
    assert df.loc[df["id"] == "a", "kawasan"].iloc[0] == "Amerika Utara"


def test_saring_kombinasi():
    df = contoh()
    assert len(analisis.saring(df)) == 5
    assert len(analisis.saring(df, sektor=["Kesehatan"])) == 1
    assert len(analisis.saring(df, kepastian=["Resmi"], tahun=(2012, 2030))) == 2
    assert analisis.saring(df, status=["Ditolak/diblokir"]).empty


def test_ringkas_per_negara():
    r = analisis.ringkas_per_negara(contoh())
    usa = r[r["iso3"] == "USA"].iloc[0]
    assert usa["jumlah"] == 2
    assert usa["kontroversi"] == 3
    assert usa["nilai_usd_juta"] == pytest.approx(100.0)
    assert r.iloc[0]["iso3"] == "USA"  # diurutkan dari yang terbanyak
    assert r[r["iso3"] == "DEU"].iloc[0]["mundur"] == 1


def test_ringkas_per_negara_nama_tidak_tertimpa_organisasi():
    df = contoh()
    belgia = df[df["id"] == "d"].assign(id="f", negara="Belgia", iso3="BEL", sektor="Kepolisian")
    df = pd.concat([df, belgia], ignore_index=True)
    r = analisis.ringkas_per_negara(df).set_index("iso3")
    assert r.loc["BEL", "negara"] == "Belgia"
    assert r.loc["BEL", "jumlah"] == 2
    # Negara yang hanya berisi organisasi internasional tetap punya nama.
    hanya_org = analisis.ringkas_per_negara(contoh()).set_index("iso3")
    assert hanya_org.loc["BEL", "negara"] == "Organisasi internasional (NATO)"


def test_ringkas_per_negara_kosong():
    kosong = analisis.ringkas_per_negara(contoh().iloc[0:0])
    assert kosong.empty and "jumlah" in kosong.columns


def test_aktif_pada_menghormati_tahun_akhir():
    df = contoh()
    assert set(analisis.aktif_pada(df, 2021)["id"]) == {"a", "b", "c", "d"}
    assert "c" not in set(analisis.aktif_pada(df, 2024)["id"])
    assert set(analisis.aktif_pada(df, 2012)["id"]) == {"a"}


def test_timeline_kumulatif():
    tl = analisis.timeline_kumulatif(contoh()).set_index("tahun")
    assert tl.index.min() == 2010 and tl.index.max() == 2025
    assert tl.loc[2014, "baru"] == 1
    assert tl.loc[2021, "aktif"] == 4
    assert tl.loc[2024, "aktif"] == 3  # NHS berakhir 2023
    assert tl.loc[2021, "negara_aktif"] == 3


def test_peta_per_tahun():
    m = analisis.peta_per_tahun(contoh(), 2016, 2018)
    assert set(m["tahun"]) == {2016, 2017, 2018}
    th2017 = m[m["tahun"] == 2017].set_index("iso3")["jumlah"]
    assert th2017.to_dict() == {"DEU": 1, "USA": 2}


def test_ringkas_kontroversi():
    kon = pd.DataFrame({"id": ["k1", "k2", "k3"], "jenis": ["A", "A", "B"], "dampak": [1, 3, 2], "tahun": [2020, 2021, 2021]})
    r = analisis.ringkas_kontroversi(kon, "jenis")
    assert r.iloc[0]["jenis"] == "A" and r.iloc[0]["jumlah"] == 2
    assert r.iloc[0]["dampak_rata"] == pytest.approx(2.0)
    per_tahun = analisis.kontroversi_per_tahun(kon)
    assert per_tahun["jumlah"].sum() == 3


def test_kontroversi_untuk():
    kon = pd.DataFrame({"id": ["k2", "k3", "k9"], "judul": ["x", "y", "z"]})
    baris = contoh().iloc[1]
    assert list(analisis.kontroversi_untuk(baris, kon)["id"]) == ["k2", "k3"]


def test_kontroversi_tahan_spasi_kosong_dan_duplikat():
    from src.muat_data import pecah_kontroversi
    assert pecah_kontroversi("k2; k3;;k2 ") == ["k2", "k3"]
    assert pecah_kontroversi("") == []
    assert pecah_kontroversi(float("nan")) == []
    kon = pd.DataFrame({"id": ["k2", "k3", "nan"], "judul": ["x", "y", "z"]})
    assert list(analisis.kontroversi_untuk(pd.Series({"kontroversi": "k2; k3"}), kon)["id"]) == ["k2", "k3"]
    assert analisis.kontroversi_untuk(pd.Series({"kontroversi": float("nan")}), kon).empty


def test_pangsa_pendapatan_menggabung_prancis():
    pend = pd.DataFrame({
        "tahun": [2020, 2020, 2020, 2020],
        "jenis": ["wilayah"] * 4,
        "kategori": ["Amerika Serikat", "Inggris", "Prancis", "Negara lain"],
        "nilai_juta_usd": [50.0, 20.0, 10.0, 20.0],
    })
    p = analisis.pangsa_pendapatan(pend, "wilayah").iloc[0]
    assert "Prancis" not in p.index
    assert p["Negara lain"] == pytest.approx(30.0)
    assert p["Amerika Serikat (%)"] == pytest.approx(50.0)
    assert p["Total"] == pytest.approx(100.0)


def test_cagr():
    assert analisis.cagr(100, 200, 1) == pytest.approx(100.0)
    assert analisis.cagr(100, 121, 2) == pytest.approx(10.0)
    with pytest.raises(ValueError):
        analisis.cagr(0, 10, 2)
    with pytest.raises(ValueError):
        analisis.cagr(100, -10, 2)
    assert analisis.cagr(100, 0, 2) == pytest.approx(-100.0)


def test_rekap():
    kon = pd.DataFrame({"id": ["k1", "k2"]})
    r = analisis.rekap(contoh(), kon)
    assert r["lembaga"] == 5
    assert r["negara"] == 3  # NATO tidak dihitung sebagai negara
    assert r["organisasi_internasional"] == 1
    assert r["mundur"] == 1
    assert r["nilai_publik_usd_juta"] == pytest.approx(100 + 13 + 22)


def test_rekap_tanpa_nilai_publik_jadi_nol_bukan_nan():
    df = contoh()
    tanpa_nilai = df[df["nilai_usd_juta"].isna()]
    r = analisis.rekap(tanpa_nilai, pd.DataFrame({"id": []}))
    assert r["nilai_publik_usd_juta"] == 0.0
    assert r["lembaga"] == 2 and r["organisasi_internasional"] == 1


def test_rekap_jumlahkan_nilai_dan_hitung_mundur():
    r = analisis.rekap(contoh(), pd.DataFrame({"id": ["k1", "k2"]}))
    assert r["nilai_publik_usd_juta"] == pytest.approx(100 + 13.0 + df_eur(20))
    assert r["mundur"] == 1 and r["kontroversi"] == 2
    assert r["negara"] == 3          # NATO tidak dihitung sebagai negara


def df_eur(nilai):
    return analisis.nilai_usd_juta(nilai, "EUR")


def test_peta_per_tahun_hitung_lembaga_aktif_per_negara():
    p = analisis.peta_per_tahun(contoh(), 2019, 2021)
    usa_2020 = p[(p["tahun"] == 2020) & (p["iso3"] == "USA")]["jumlah"].iloc[0]
    assert usa_2020 == 2
    # NHS (GBR) mulai 2020, jadi belum ada di 2019.
    assert p[(p["tahun"] == 2019) & (p["iso3"] == "GBR")].empty
    assert analisis.peta_per_tahun(contoh(), 1990, 1991).empty


def test_timeline_kumulatif_baru_dan_aktif():
    t = analisis.timeline_kumulatif(contoh()).set_index("tahun")
    assert t.index.min() == 2010 and t.index.max() == 2025
    assert t["baru"].sum() == len(contoh())
    assert t.loc[2024, "aktif"] == 3            # NHS berakhir 2023
    assert analisis.timeline_kumulatif(contoh().iloc[0:0]).empty


def _kon():
    return pd.DataFrame({
        "id": ["k1", "k2", "k3", "k4"],
        "tahun": [2020, 2020, 2021, 2021],
        "jenis": ["Privasi", "Privasi", "Imigrasi", "Privasi"],
        "dampak": [3, 1, 5, 2],
    })


def test_ringkas_kontroversi_urut_jumlah_lalu_dampak():
    r = analisis.ringkas_kontroversi(_kon(), "jenis")
    assert r["jenis"].tolist() == ["Privasi", "Imigrasi"]
    assert r.loc[0, "jumlah"] == 3 and r.loc[0, "dampak_rata"] == 2.0


def test_kontroversi_per_tahun_tabel_panjang():
    t = analisis.kontroversi_per_tahun(_kon())
    assert t["jumlah"].sum() == 4
    assert t[(t["tahun"] == 2020) & (t["jenis"] == "Privasi")]["jumlah"].iloc[0] == 2


def test_pangsa_pendapatan_tahun_total_nol():
    pend = pd.DataFrame({
        "tahun": [2020, 2020, 2021, 2021],
        "jenis": ["segmen"] * 4,
        "kategori": ["Pemerintah", "Komersial"] * 2,
        "nilai_juta_usd": [0.0, 0.0, 60.0, 40.0],
    })
    p = analisis.pangsa_pendapatan(pend, "segmen").set_index("tahun")
    assert p.loc[2020, "Total"] == 0
    assert pd.isna(p.loc[2020, "Pemerintah (%)"])
    assert p.loc[2021, "Pemerintah (%)"] == pytest.approx(60.0)


def test_nilai_usd_juta_mata_uang_kosong_dan_huruf_kecil():
    assert analisis.nilai_usd_juta(10, " usd ") == 10.0
    assert analisis.nilai_usd_juta(10, "gbp") == 13.0
    assert analisis.nilai_usd_juta(10, float("nan")) is None
    assert analisis.nilai_usd_juta(10, "  ") is None


def test_peta_per_tahun_satu_baris_per_negara():
    df = contoh()
    belgia = df[df["id"] == "d"].assign(id="f", negara="Belgia", iso3="BEL", sektor="Kepolisian")
    df = pd.concat([df, belgia], ignore_index=True)
    peta = analisis.peta_per_tahun(df, 2025, 2025)
    assert not peta["iso3"].duplicated().any()
    bel = peta.set_index("iso3").loc["BEL"]
    assert bel["negara"] == "Belgia" and bel["jumlah"] == 2
    # Negara yang hanya berisi organisasi internasional tetap tampil dengan namanya.
    assert analisis.peta_per_tahun(contoh(), 2025, 2025).set_index("iso3").loc["BEL", "negara"] == \
        "Organisasi internasional (NATO)"


def test_timeline_negara_aktif_tidak_menghitung_organisasi_internasional():
    t = analisis.timeline_kumulatif(contoh()).set_index("tahun")
    # 2025: USA dan DEU aktif; NATO (BEL) tidak dihitung sebagai negara, GBR sudah berakhir.
    assert t.loc[2025, "negara_aktif"] == 2
    assert t.loc[2025, "aktif"] == 4


def test_pecah_kontroversi_menerima_koma():
    from src.muat_data import pecah_kontroversi
    assert pecah_kontroversi("dcgs-a, ai-targeting;dcgs-a") == ["dcgs-a", "ai-targeting"]


def test_kontroversi_jenis_kosong_tetap_terhitung():
    kon = _kon()
    kon.loc[3, "jenis"] = None
    r = analisis.ringkas_kontroversi(kon, "jenis")
    assert r["jumlah"].sum() == 4
    assert "Tidak diketahui" in set(r["jenis"])
    assert analisis.kontroversi_per_tahun(kon)["jumlah"].sum() == 4


def test_ringkas_per_negara_sektor_kosong_tidak_crash():
    df = contoh()
    df.loc[1, "sektor"] = None
    r = analisis.ringkas_per_negara(df).set_index("iso3")
    assert r.loc["USA", "sektor"] == "Militer & pertahanan"
    assert r.loc["USA", "jumlah"] == 2


def test_timeline_sampai_sebelum_tahun_pertama_tetap_punya_kolom():
    t = analisis.timeline_kumulatif(contoh(), sampai=2000)
    assert t.empty and list(t.columns) == ["tahun", "baru", "aktif", "negara_aktif"]


def test_saring_rentang_tahun_terbalik():
    df = contoh()
    assert len(analisis.saring(df, tahun=(2030, 2012))) == len(analisis.saring(df, tahun=(2012, 2030)))


def test_cagr_tolak_nilai_kosong():
    with pytest.raises(ValueError, match="kosong"):
        analisis.cagr(float("nan"), 10, 2)
    with pytest.raises(ValueError, match="kosong"):
        analisis.cagr(100, float("nan"), 2)


def test_ringkas_per_negara_seri_diurutkan_menurut_nama():
    n = 60
    negara = [f"Negara {i:02d}" for i in range(n)][::-1]
    df = pd.DataFrame({
        "id": [f"x{i}" for i in range(n)], "negara": negara, "iso3": [f"N{i:02d}" for i in range(n)],
        "lembaga": "Lembaga", "sektor": "Kepolisian", "tahun_mulai": 2020,
        "tahun_akhir": pd.array([pd.NA] * n, dtype="Int64"), "status": "Aktif", "kepastian": "Resmi",
        "nilai_asli_juta": [None] * n, "mata_uang": "", "kontroversi": "",
    })
    r = analisis.ringkas_per_negara(analisis.lengkapi(df))
    assert r["negara"].tolist() == sorted(negara)


def test_saring_terima_satu_teks():
    df = contoh()
    assert len(analisis.saring(df, sektor="Kesehatan")) == 1
    assert len(analisis.saring(df, status="Aktif")) == 3
    assert len(analisis.saring(df, kepastian="Laporan media")) == 2


def test_saring_satu_tahun():
    df = contoh()
    assert analisis.saring(df, tahun=2017)["lembaga"].tolist() == ["Polisi Hessen"]
    assert len(analisis.saring(df, tahun=np.int64(2020))) == 1


def test_cagr_tolak_tahun_kosong():
    # NaN lolos dari "tahun <= 0" dan dulu diam-diam menghasilkan NaN.
    with pytest.raises(ValueError, match="kosong"):
        analisis.cagr(100, 200, float("nan"))


@pytest.mark.parametrize("simbol, harapan", [("€", 11.0), ("£", 13.0), ("US$", 10.0), ("$", 10.0), (" a$ ", 6.6)])
def test_nilai_usd_juta_terima_simbol_mata_uang(simbol, harapan):
    assert analisis.nilai_usd_juta(10, simbol) == harapan
    with pytest.raises(ValueError):
        analisis.nilai_usd_juta(10, "Rp")


def test_peta_per_tahun_rentang_terbalik_ditukar():
    df = analisis.lengkapi(pd.DataFrame({
        "id": ["p1"], "negara": ["Inggris"], "iso3": ["GBR"], "sektor": ["Kesehatan"], "status": ["Aktif"],
        "tahun_mulai": [2020], "tahun_akhir": pd.array([None], dtype="Int64"), "nilai_asli_juta": [1.0],
        "mata_uang": ["GBP"], "kontroversi": [""],
    }))
    maju = analisis.peta_per_tahun(df, 2019, 2022)
    mundur = analisis.peta_per_tahun(df, 2022, 2019)
    assert maju["tahun"].tolist() == [2020, 2021, 2022]
    assert mundur.equals(maju)


def test_lembaga_serupa_sektor_dan_produk():
    df = pd.DataFrame({
        "id": ["a", "b", "c", "d"],
        "lembaga": ["Army", "Navy", "NHS", "Polisi"],
        "negara": ["AS", "AS", "Inggris", "Jerman"],
        "sektor": ["Militer", "Militer", "Kesehatan", "Kepolisian"],
        "produk": ["Gotham, AIP", "Foundry", "Foundry, AIP", "Gotham"],
        "tahun_mulai": [2010, 2015, 2020, 2017],
    })
    hasil = analisis.lembaga_serupa(df, df.iloc[0])
    assert hasil["id"].tolist() == ["b", "d", "c"]        # Navy sektor sama (2); Polisi & NHS satu produk sama, Polisi lebih dulu
    assert hasil["skor"].tolist() == [2, 1, 1]
    assert analisis.lembaga_serupa(df, df.iloc[1], n=1)["id"].tolist() == ["a"]


def test_durasi_hubungan_pakai_tahun_kini_untuk_yang_berjalan():
    hasil = analisis.durasi_hubungan(contoh(), 2026, n=3)
    assert hasil["lembaga"].tolist() == ["Army", "ICE", "Polisi Hessen"]
    assert hasil["lama_tahun"].tolist() == [16, 12, 9]
    semua = analisis.durasi_hubungan(contoh(), 2026, n=None).set_index("lembaga")
    assert semua.loc["NHS", "lama_tahun"] == 3      # berakhir 2023


def test_produk_per_sektor_satukan_ejaan_dan_urut_terbanyak():
    df = pd.DataFrame({
        "sektor": ["Militer", "Militer", "Kesehatan", "Kepolisian"],
        "produk": ["Gotham, AIP", "gotham", "Foundry, AIP", None],
    })
    p = analisis.produk_per_sektor(df)
    assert p["produk"].tolist() == ["AIP", "AIP", "Gotham", "Foundry"]
    assert p.loc[p["produk"] == "Gotham", "lembaga"].tolist() == [2]      # "gotham" ikut dihitung
    assert p.loc[0, "sektor"] == "Kesehatan"                               # seri 1-1, sektor diurut abjad
    assert analisis.produk_per_sektor(df.iloc[3:]).empty


def test_pertumbuhan_tahunan_per_segmen_dan_prancis_digabung():
    pend = pd.DataFrame({
        "tahun": [2020, 2020, 2021, 2021, 2020, 2020, 2021],
        "jenis": ["segmen", "segmen", "segmen", "segmen", "wilayah", "wilayah", "wilayah"],
        "kategori": ["Komersial", "Pemerintah", "Komersial", "Pemerintah", "Negara lain", "Prancis", "Negara lain"],
        "nilai_juta_usd": [100.0, 0.0, 150.0, 50.0, 30.0, 10.0, 60.0],
    })
    s = analisis.pertumbuhan_tahunan(pend, "segmen")
    kom = s[s["kategori"] == "Komersial"]
    assert kom["tumbuh_persen"].isna().tolist() == [True, False]
    assert kom["tumbuh_persen"].iloc[1] == pytest.approx(50.0)
    assert np.isnan(s.loc[(s["kategori"] == "Pemerintah") & (s["tahun"] == 2021), "tumbuh_persen"].item())   # dari 0
    w = analisis.pertumbuhan_tahunan(pend, "wilayah")
    assert w["kategori"].unique().tolist() == ["Negara lain"]
    assert w["tumbuh_persen"].iloc[1] == pytest.approx(50.0)        # 30 + 10 (Prancis) -> 60
    assert analisis.pertumbuhan_tahunan(pend, "produk").empty


def test_sektor_per_kawasan_urut_total_lalu_abjad():
    df = pd.DataFrame({
        "kawasan": ["Eropa", "Eropa", "Eropa", "Amerika Utara", "Asia-Pasifik", None],
        "sektor": ["Kesehatan", "Kepolisian", "Kesehatan", "Militer & pertahanan", "Militer & pertahanan", "Korporasi"],
    })
    t = analisis.sektor_per_kawasan(df)
    assert list(t.index) == ["Eropa", "Amerika Utara", "Asia-Pasifik", "Lainnya"]
    assert list(t.columns) == ["Kesehatan", "Militer & pertahanan", "Kepolisian", "Korporasi"]
    assert t.loc["Eropa", "Kesehatan"] == 2 and t.loc["Lainnya", "Korporasi"] == 1
    assert t.to_numpy().sum() == len(df)
    assert analisis.sektor_per_kawasan(df.iloc[0:0]).empty
