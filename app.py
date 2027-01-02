"""
app.py - Who Uses Palantir
==========================
Jalankan dengan:   streamlit run app.py

Alur besar file ini (baca dari atas ke bawah):
  1. Import library + konfigurasi halaman
  2. Muat tiga dataset (src/muat_data.py) dan tambah kolom turunan (src/analisis.py)
  3. Sidebar: filter sektor, status, kepastian sumber, rentang tahun, learning mode
  4. Angka ringkasan -> tab World map / Who's who / Timeline / Controversies /
     Follow the revenue / Data & sources / How it works

Setiap bagian diberi komentar "APA" dan "MENGAPA". Penjelasan istilah ada di docs/BELAJAR.md.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import (
    aksesibel, analisis, cuplikan, dua_periode, ekspor_excel, glosarium, halaman_cetak, kamus_data, kesegaran,
    klasemen, konsentrasi, laporan, muat_data, mulai_cepat, paket_data, panduan, pencarian, penyaring,
    sebaran, sitasi, tabel_silang, tautan, tren_periode,
)

# ----------------------------------------------------------------------------
# 0. KONFIGURASI HALAMAN
# ----------------------------------------------------------------------------
st.set_page_config(page_title="Who Uses Palantir", page_icon="🔮", layout="wide")

TEMPLATE = "plotly_dark"
WARNA_UTAMA = "#fb923c"
# Delapan warna kategori dengan urutan tetap (lolos uji buta warna di latar gelap).
# Warna mengikuti sektor, bukan peringkat, jadi filter tidak mengubah warna sektor lain.
WARNA_SEKTOR = dict(zip(muat_data.SEKTOR, [
    "#3987e5", "#d95926", "#199e70", "#c98500", "#d55181", "#008300", "#9085e9", "#e66767",
]))
WARNA_STATUS = {
    "Aktif": "#199e70", "Rintisan": "#3987e5", "Ditinjau ulang": "#c98500",
    "Ditolak/diblokir": "#e66767", "Berakhir": "#6b7280", "Status tidak jelas": "#9ca3af",
}
# Skala satu warna (oranye) dari gelap ke terang. Langkahnya rapat di ujung bawah karena sebagian besar
# negara hanya punya 1-3 lembaga, sementara Amerika Serikat belasan.
SKALA_ORANYE = [[0, "#4a2a12"], [0.1, "#8a3f10"], [0.3, "#d4691c"], [1, "#fed7aa"]]
SIMBOL_KEPASTIAN = {"Resmi": "circle", "Laporan media": "diamond"}
DISCLAIMER = (
    "ℹ️ Seluruh data dirangkum dari **sumber publik**: pengumuman resmi, dokumen pengadaan, laporan tahunan SEC, "
    "dan liputan media yang ditautkan di setiap baris. Daftar ini tidak lengkap, karena banyak kontrak intelijen dan "
    "militer bersifat rahasia. Kolom *kepastian* membedakan yang diumumkan resmi dari yang hanya dilaporkan media. "
    "Proyek edukatif dan portofolio pribadi, tidak berafiliasi dengan Palantir atau instansi mana pun."
)


def rapikan(fig: go.Figure, tinggi: int = 420) -> go.Figure:
    """Gaya seragam untuk semua grafik Plotly: latar transparan, grid tipis, legenda di atas."""
    fig.update_layout(
        template=TEMPLATE, height=tinggi,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=20, t=95, b=10),
        title=dict(y=0.99, yanchor="top", x=0, xanchor="left", font=dict(size=15)),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, title=None),
        font=dict(family="system-ui, -apple-system, Segoe UI, sans-serif"),
        hoverlabel=dict(bgcolor="#161c28", font_size=13),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#2a3242", zeroline=False)
    return fig


def gaya_peta(fig: go.Figure, tinggi: int = 560) -> go.Figure:
    fig.update_geos(
        projection_type="natural earth", showframe=False, showcoastlines=False,
        showcountries=True, countrycolor="#2a3242", showland=True, landcolor="#1a2130",
        showocean=True, oceancolor="#0b0f17", bgcolor="rgba(0,0,0,0)", lataxis_range=[-58, 85],
    )
    fig.update_layout(height=tinggi, margin=dict(l=0, r=0, t=40, b=0),
                      paper_bgcolor="rgba(0,0,0,0)", template=TEMPLATE,
                      legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, title=None))
    return fig


def format_usd(juta: float | None) -> str:
    if juta is None or pd.isna(juta):
        return "tidak diumumkan"
    if juta >= 1000:
        return f"${juta / 1000:,.1f} miliar"
    return f"${juta:,.1f} juta"


def pilih_rincian(berkas: str, df: pd.DataFrame, key: str) -> pd.DataFrame:
    """Untuk berkas yang mencatat angka yang sama dengan beberapa rincian, pilih satu supaya tidak terhitung ganda."""
    if berkas not in dua_periode.KELOMPOK_BAWAAN:
        return df
    kolom, awal = dua_periode.KELOMPOK_BAWAAN[berkas]
    opsi = dua_periode.nilai_kelompok(df, kolom)
    nilai = st.selectbox(f"Rincian menurut {kolom}", opsi, index=opsi.index(awal), key=key,
                         help="Angka yang sama dicatat dengan beberapa rincian, jadi hanya satu yang dihitung.")
    return dua_periode.pilih_kelompok(df, kolom, nilai)


KONFIG_PLOTLY = {"displayModeBar": False}
KONFIG_TABEL = {
    "Sumber": st.column_config.LinkColumn("Sumber", display_text="buka ↗"),
    "Nilai (juta USD)": st.column_config.NumberColumn(format="%.1f"),
}


# ----------------------------------------------------------------------------
# 1. MUAT DATA
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Memuat semua berkas data…")
def muat_tabel_pencarian():
    """Semua berkas tabel di data/ sebagai teks, dimuat sekali untuk kotak 🔍 Cari di semua data."""
    return pencarian.muat_semua()


@st.cache_data(show_spinner="Memuat berkas data berwaktu…")
def muat_tabel_periode():
    """Berkas data yang punya kolom waktu, dimuat sekali untuk 📆 Bandingkan dua periode dan 📈 Tren per periode."""
    return dua_periode.muat_berkas_waktu()

@st.cache_data(show_spinner="Memuat berkas data berkategori…")
def muat_tabel_klasemen():
    """Berkas data yang punya kolom kategori, dimuat sekali untuk 🏆 Klasemen."""
    return klasemen.muat_berkas_kategori()


@st.cache_data(show_spinner="Memuat berkas data untuk disaring…")
def muat_tabel_penyaring():
    """Berkas data yang punya kolom yang bisa disaring, dimuat sekali untuk 🎛️ Saring tabel per kolom."""
    return penyaring.muat_berkas_tabel()

@st.cache_data(show_spinner="Memuat berkas data untuk tabel silang…")
def muat_tabel_silang():
    """Berkas data yang punya minimal dua sumbu kategori, dimuat sekali untuk 🧮 Tabel silang."""
    return tabel_silang.muat_berkas_silang()


@st.cache_data(show_spinner="Memuat berkas data untuk sebaran…")
def muat_tabel_sebaran():
    """Berkas data yang punya kolom angka, dimuat sekali untuk 📐 Sebaran & pencilan."""
    return sebaran.muat_berkas_sebaran()


@st.cache_data(show_spinner="Menyiapkan paket data…")
def muat_paket_data(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + ZIP paket data; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    isi = paket_data.daftar_isi()
    return isi, paket_data.buat_zip(isi)


@st.cache_data(show_spinner="Memuat berkas data untuk dicetak…")
def muat_tabel_cetak(tanda: tuple) -> dict[str, pd.DataFrame]:
    """Semua berkas tabel di data/ untuk 🖨️ Halaman cetak; ``tanda`` berubah begitu isi foldernya berubah."""
    return ekspor_excel.muat_tabel_semua()


@st.cache_data(show_spinner="Menyusun halaman cetak…", max_entries=20)
def susun_halaman_cetak(tanda: tuple, berkas: str, kolom: tuple[str, ...], baris: int, tanggal) -> str:
    """HTML halaman cetak; disimpan supaya ringkasan kolomnya tidak dihitung ulang di setiap klik."""
    return halaman_cetak.buat_html(berkas, muat_tabel_cetak(tanda)[berkas], list(kolom), baris, tanggal)


@st.cache_data(show_spinner="Menyusun buku kerja Excel…")
def muat_ekspor_excel(tanda: tuple) -> tuple[list, bytes]:
    """Daftar isi + buku kerja Excel semua tabel; dihitung ulang hanya kalau ``paket_data.tanda_isi()`` berubah."""
    tabel = ekspor_excel.muat_tabel_semua()
    return ekspor_excel.daftar_isi(tabel), ekspor_excel.buat_excel(tabel)


@st.cache_data(show_spinner="Menyusun kamus data…")
def muat_kamus_data():
    """Ringkasan setiap kolom di semua berkas data, dibuat sekali untuk 📒 Kamus data."""
    return kamus_data.buat_kamus()


@st.cache_data(show_spinner="Membaca dataset...")
def muat_semua():
    """
    APA: tiga CSV di folder data/. MENGAPA di-cache: file kecil, tetapi Streamlit menjalankan
    ulang seluruh skrip setiap kali pengguna menggeser filter.
    """
    pengguna = analisis.lengkapi(muat_data.muat_pengguna())
    kontroversi = muat_data.muat_kontroversi()
    pendapatan = muat_data.muat_pendapatan()
    return pengguna, kontroversi, pendapatan


df_semua, kon_semua, pend = muat_semua()

# ----------------------------------------------------------------------------
# 2. SIDEBAR
# ----------------------------------------------------------------------------
with st.sidebar:
    # APA: nilai awal filter bisa datang dari URL, dibaca sekali per sesi. MENGAPA: tautan yang dibagikan
    # membuka tampilan yang sama, dan URL rusak cukup diabaikan.
    if "params_awal" not in st.session_state:
        st.session_state.params_awal = st.query_params.to_dict()
    params_url = st.session_state.params_awal

    st.title("🔮 Who Uses Palantir")
    st.caption("Peta lembaga yang memakai Palantir di seluruh dunia, lengkap dengan kontroversi dan sumbernya.")

    st.subheader("Filter")
    sektor_pilih = st.multiselect("Sektor", muat_data.SEKTOR,
                                 default=tautan.baca_daftar(params_url, "sektor", muat_data.SEKTOR, muat_data.SEKTOR))
    status_pilih = st.multiselect("Status", muat_data.STATUS,
                                 default=tautan.baca_daftar(params_url, "status", muat_data.STATUS, muat_data.STATUS),
                                  help="Ditinjau ulang = kontrak masih berjalan tetapi sedang dievaluasi atau dijadwalkan diganti.")
    kepastian_pilih = st.multiselect("Kepastian sumber", muat_data.KEPASTIAN,
                                    default=tautan.baca_daftar(params_url, "kepastian", muat_data.KEPASTIAN, muat_data.KEPASTIAN),
                                     help="Resmi = diumumkan pemerintah/Palantir atau ada dokumen pengadaan. "
                                          "Laporan media = berasal dari investigasi jurnalis.")
    th_min, th_maks = int(df_semua["tahun_mulai"].min()), int(df_semua["tahun_mulai"].max())
    rentang = st.slider("Tahun mulai", th_min, th_maks,
                        tautan.baca_rentang(params_url, "tahun", th_min, th_maks, (th_min, th_maks)))
    warnai = st.radio("Warnai titik di peta menurut", ["Sektor", "Status"], horizontal=True,
                      index=["Sektor", "Status"].index(tautan.baca_pilihan(params_url, "warna", ["Sektor", "Status"], "Sektor")))

    # APA: filter aktif ditulis ke URL. MENGAPA: alamat halaman bisa disalin untuk membagikan tampilan ini;
    # nilai bawaan tidak ditulis supaya tautan tetap pendek.
    nilai_url = {"sektor": sektor_pilih, "status": status_pilih, "kepastian": kepastian_pilih, "tahun": rentang, "warna": warnai}
    bawaan_url = {"sektor": muat_data.SEKTOR, "status": muat_data.STATUS, "kepastian": muat_data.KEPASTIAN,
                  "tahun": (th_min, th_maks), "warna": "Sektor"}
    tautan.terapkan(st.query_params, tautan.buat_params(nilai_url, bawaan_url), list(bawaan_url))
    st.caption("🔗 Filter tersimpan di alamat halaman. Salin URL untuk membagikan tampilan ini.")

    mode_belajar = st.toggle("🎓 Learning mode", value=False, help="Tampilkan rumus dan potongan kode di setiap bagian.")
    st.caption(f"Dataset: {len(df_semua)} lembaga, {len(kon_semua)} kontroversi, pendapatan 10-K "
               f"{int(pend['tahun'].min())}–{int(pend['tahun'].max())}. Kurasi terakhir: November 2026.")

df = analisis.saring(df_semua, sektor_pilih, status_pilih, kepastian_pilih, rentang).reset_index(drop=True)
# Kontroversi yang relevan: yang ditautkan ke lembaga terpilih, plus kontroversi tingkat kawasan
# (misalnya gelombang Eropa) yang negaranya masih ada di pilihan.
id_terkait = {k for s in df["kontroversi"] for k in s.split(";") if k}
kon = kon_semua[kon_semua["id"].isin(id_terkait) | kon_semua["negara"].isin(["Eropa", "PBB", "Uni Eropa"])]

if df.empty:
    st.warning("Tidak ada lembaga yang cocok dengan filter. Longgarkan filter di sidebar.")
    st.stop()

# ----------------------------------------------------------------------------
# 3. HEADER + ANGKA RINGKASAN
# ----------------------------------------------------------------------------
st.title("🔮 Who Uses Palantir")
st.markdown(
    "**The seeing stone has customers.** Palantir menjual perangkat lunak yang menyatukan data menjadi satu "
    "'peta operasi': untuk militer, intelijen, polisi, imigrasi, sampai rumah sakit. Aplikasi ini memetakan "
    "siapa saja pembelinya, berapa nilainya bila diumumkan, dan kontroversi apa yang mengikutinya."
)

r = analisis.rekap(df, kon)
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Lembaga & kontrak", r["lembaga"])
k2.metric("Negara", r["negara"], help=f"Ditambah {r['organisasi_internasional']} organisasi internasional (NATO, Europol, WFP).")
k3.metric("Nilai kontrak publik", format_usd(r["nilai_publik_usd_juta"]),
          help="Jumlah nilai/plafon kontrak yang diumumkan, dikonversi dengan kurs perkiraan. "
               "Plafon US Army $10 miliar mendominasi angka ini.")
k4.metric("Kontroversi tercatat", r["kontroversi"])
k5.metric("Sedang mundur", r["mundur"], help="Lembaga dengan status Ditinjau ulang atau Ditolak/diblokir.")

# APA: tanggal terakhir tiap dataset + umurnya, ringkasannya tampil di sidebar.
# MENGAPA: pembaca langsung tahu seberapa baru data yang dilihat, dan pipeline pembaruan
# yang macet cepat terlihat.
KESEGARAN = [
    kesegaran.ringkas_dataset("Pendapatan Palantir (10-K)", pend["tahun"], "tahunan", jenis="tahun"),
    kesegaran.ringkas_dataset("Pengguna Palantir", df_semua["tahun_mulai"], "tahunan", jenis="tahun"),
    kesegaran.ringkas_dataset("Kontroversi", kon_semua["tahun"], "tahunan", jenis="tahun"),
]
st.sidebar.caption(kesegaran.teks_lencana(KESEGARAN[0]))
tampil_tips = st.sidebar.toggle("💡 Tips per tab", value=True,
                                 help="Satu tips singkat di atas setiap tab, berganti setiap hari.")


def tampilkan_tip(label: str) -> None:
    """Satu tips singkat di atas tab, berganti setiap hari (lihat src/panduan.py)."""
    tip = panduan.tip_hari_ini(label) if tampil_tips else None
    if tip:
        st.caption(panduan.teks_tip(tip))


LABEL_TAB = ["🌍 World map", "🏛️ Who's who", "⏳ Timeline", "⚠️ Controversies", "💰 Follow the revenue",
             "📋 Data & sources", "🧭 How it works"]
# APA: tiga langkah pertama untuk pengunjung baru (lihat src/mulai_cepat.py). MENGAPA: aplikasi ini punya
# banyak tab; pengunjung yang baru datang langsung tahu harus mulai dari mana.
with st.expander(mulai_cepat.JUDUL, expanded=False):
    st.markdown(mulai_cepat.teks_mulai(LABEL_TAB))
tab_peta, tab_siapa, tab_waktu, tab_kon, tab_uang, tab_data, tab_cara = st.tabs(LABEL_TAB)

# ----------------------------------------------------------------------------
# 4a. WORLD MAP
# ----------------------------------------------------------------------------
with tab_peta:
    tampilkan_tip(LABEL_TAB[0])
    df_negara = df[df["sektor"] != "Organisasi internasional"]
    per_negara = analisis.ringkas_per_negara(df_negara)

    # APA: dua lapis. Choropleth = jumlah lembaga per negara; titik = setiap lembaga di kotanya.
    # MENGAPA titik digeser sedikit: banyak lembaga berkantor di kota yang sama (Washington, London),
    # tanpa geseran mereka akan bertumpuk menjadi satu titik.
    titik = df.copy()
    urutan = titik.groupby("kota").cumcount()
    sudut = urutan * 2.4
    titik["lat_t"] = titik["lat"] + np.where(urutan > 0, 0.9 * np.sin(sudut) * np.sqrt(urutan), 0)
    titik["lon_t"] = titik["lon"] + np.where(urutan > 0, 1.2 * np.cos(sudut) * np.sqrt(urutan), 0)
    titik["nilai_teks"] = titik["nilai_usd_juta"].map(format_usd)

    fig = go.Figure(go.Choropleth(
        locations=per_negara["iso3"], z=per_negara["jumlah"], text=per_negara["negara"],
        colorscale=SKALA_ORANYE, marker_line_color="#0b0f17",
        marker_line_width=0.6, colorbar=dict(title="Lembaga", thickness=10, len=0.5, x=0.0, y=0.25),
        hovertemplate="<b>%{text}</b><br>%{z} lembaga/kontrak<extra></extra>",
    ))
    kolom_warna = "sektor" if warnai == "Sektor" else "status"
    peta_warna = WARNA_SEKTOR if warnai == "Sektor" else WARNA_STATUS
    for kategori, warna in peta_warna.items():
        bagian = titik[titik[kolom_warna] == kategori]
        if bagian.empty:
            continue
        fig.add_trace(go.Scattergeo(
            lat=bagian["lat_t"], lon=bagian["lon_t"], name=kategori, mode="markers",
            marker=dict(size=10, color=warna, line=dict(color="#0b0f17", width=2),
                        symbol=[SIMBOL_KEPASTIAN[k] for k in bagian["kepastian"]]),
            customdata=bagian[["lembaga", "negara", "status", "tahun_mulai", "nilai_teks", "produk"]],
            hovertemplate=("<b>%{customdata[0]}</b><br>%{customdata[1]} · sejak %{customdata[3]}<br>"
                           "Status: %{customdata[2]}<br>Produk: %{customdata[5]}<br>Nilai: %{customdata[4]}<extra></extra>"),
        ))
    aksesibel.tampilkan_grafik(st, "g1", gaya_peta(fig, 580), width="stretch", config=KONFIG_PLOTLY)
    st.caption("Lingkaran = diumumkan resmi, belah ketupat = laporan media. Organisasi internasional "
               "digambar di markasnya (NATO di Mons, Europol di Den Haag, WFP di Roma) tetapi tidak ikut mewarnai negaranya.")
    st.info(DISCLAIMER)

    kiri, kanan = st.columns([3, 2])
    with kiri:
        st.subheader("Negara dengan lembaga terbanyak")
        tampil = per_negara.rename(columns={
            "negara": "Negara", "jumlah": "Lembaga", "sektor": "Sektor",
            "nilai_usd_juta": "Nilai (juta USD)", "kontroversi": "Kontroversi", "mundur": "Mundur"})
        st.dataframe(tampil.drop(columns="iso3"), hide_index=True, width="stretch",
                     column_config=KONFIG_TABEL, height=360)
    with kanan:
        st.subheader("🇮🇩 Bagaimana dengan Indonesia?")
        st.markdown(
            "Sampai November 2026 **tidak ditemukan kontrak publik** antara Palantir dan pemerintah Indonesia, "
            "dan juga tidak ada di negara ASEAN lain. Pelanggan Asia Palantir yang terdokumentasi adalah "
            "korporasi Jepang dan Korea Selatan, serta militer dan intelijen Australia dan Selandia Baru.\n\n"
            "Polanya menarik: Palantir paling kuat di negara sekutu dekat Amerika Serikat. Di Eropa, "
            "isu kedaulatan data justru membuat beberapa negara mundur sepanjang 2026."
        )
        jumlah_kawasan = df.groupby("kawasan").size().reset_index(name="lembaga").sort_values("lembaga")
        fig_k = px.bar(jumlah_kawasan, x="lembaga", y="kawasan", orientation="h",
                       title="Lembaga per kawasan", text="lembaga", color_discrete_sequence=[WARNA_UTAMA])
        fig_k.update_traces(marker_cornerradius=4, textposition="outside",
                            hovertemplate="%{y}: %{x} lembaga<extra></extra>")
        fig_k.update_layout(yaxis_title=None, xaxis_title=None)
        aksesibel.tampilkan_grafik(st, "g2", rapikan(fig_k, 300), width="stretch", config=KONFIG_PLOTLY)

    silang = analisis.sektor_per_kawasan(df)
    if not silang.empty:
        fig_x = px.imshow(silang, text_auto=True, aspect="auto", color_continuous_scale=SKALA_ORANYE,
                          title="Sektor pengguna di tiap kawasan (jumlah lembaga)", labels=dict(color="Lembaga", x="", y=""))
        fig_x.update_traces(hovertemplate="%{y} · %{x}: %{z} lembaga<extra></extra>", xgap=2, ygap=2)
        fig_x.update_layout(coloraxis_showscale=False)
        aksesibel.tampilkan_grafik(st, "g3", rapikan(fig_x, 80 + 44 * len(silang)), width="stretch", config=KONFIG_PLOTLY)

    if mode_belajar:
        with st.expander("🎓 Membuat peta dua lapis dengan Plotly"):
            st.markdown(
                "Peta ini adalah satu `go.Figure` berisi **satu trace `Choropleth`** (warna negara dari kode "
                "ISO-3) dan **beberapa trace `Scattergeo`** (satu per kategori warna, supaya legendanya rapi).\n\n"
                "Titik yang berbagi kota disusun mengikuti spiral kecil, sehingga tidak saling menutupi:"
            )
            st.code(
                "urutan = titik.groupby('kota').cumcount()          # 0, 1, 2, ... per kota\n"
                "sudut = urutan * 2.4                               # ±137 derajat (golden angle)\n"
                "titik['lat_t'] = lat + 0.9 * np.sin(sudut) * np.sqrt(urutan)\n"
                "titik['lon_t'] = lon + 1.2 * np.cos(sudut) * np.sqrt(urutan)",
                language="python",
            )
            st.markdown("Sudut 2,4 radian adalah *golden angle*: titik ke-n tidak pernah segaris dengan titik "
                        "sebelumnya, pola yang sama dengan susunan biji bunga matahari.")

# ----------------------------------------------------------------------------
# 4b. WHO'S WHO
# ----------------------------------------------------------------------------
with tab_siapa:
    tampilkan_tip(LABEL_TAB[1])
    kiri, kanan = st.columns([1, 1])
    with kiri:
        # APA: sunburst sektor -> negara -> lembaga. MENGAPA: satu gambar memperlihatkan sektor mana yang
        # mendominasi dan negara mana yang tersebar di banyak sektor.
        sb = df.assign(jumlah=1)
        fig_sb = px.sunburst(sb, path=["sektor", "negara", "lembaga"], values="jumlah", color="sektor",
                             color_discrete_map=WARNA_SEKTOR, maxdepth=2,
                             title="Sektor → negara (klik untuk masuk ke lembaga)")
        fig_sb.update_traces(marker_line_color="#0b0f17", marker_line_width=2, insidetextorientation="radial",
                             hovertemplate="<b>%{label}</b><br>%{value} lembaga<extra></extra>")
        aksesibel.tampilkan_grafik(st, "g4", rapikan(fig_sb, 560), width="stretch", config=KONFIG_PLOTLY)
    with kanan:
        hitung = df.groupby(["sektor", "status"]).size().reset_index(name="jumlah")
        urut_sektor = df["sektor"].value_counts().index.tolist()[::-1]
        fig_st = px.bar(hitung, y="sektor", x="jumlah", color="status", orientation="h",
                        color_discrete_map=WARNA_STATUS, category_orders={"sektor": urut_sektor, "status": muat_data.STATUS},
                        title="Status hubungan per sektor")
        fig_st.update_traces(marker_line_color="#0b0f17", marker_line_width=2,
                             hovertemplate="%{y} · %{fullData.name}: %{x}<extra></extra>")
        fig_st.update_layout(yaxis_title=None, xaxis_title="Jumlah lembaga")
        aksesibel.tampilkan_grafik(st, "g5", rapikan(fig_st, 560), width="stretch", config=KONFIG_PLOTLY)

    produk = analisis.produk_per_sektor(df)
    if not produk.empty:
        urut_produk = list(dict.fromkeys(produk["produk"]))[::-1]
        fig_pr = px.bar(produk, y="produk", x="lembaga", color="sektor", orientation="h",
                        color_discrete_map=WARNA_SEKTOR, category_orders={"produk": urut_produk},
                        title="Produk Palantir yang paling banyak dipakai, menurut sektor")
        fig_pr.update_traces(marker_line_color="#0b0f17", marker_line_width=2,
                             hovertemplate="%{y} · %{fullData.name}: %{x} lembaga<extra></extra>")
        fig_pr.update_layout(yaxis_title=None, xaxis_title="Jumlah lembaga")
        aksesibel.tampilkan_grafik(st, "g6", rapikan(fig_pr, 120 + 32 * len(urut_produk)), width="stretch", config=KONFIG_PLOTLY)
        st.caption("Satu lembaga bisa memakai beberapa produk sekaligus, jadi totalnya lebih besar dari jumlah lembaga.")

    st.subheader("🔎 Telusuri satu lembaga")
    c1, c2 = st.columns([1, 2])
    cari = c1.text_input("Cari nama lembaga, negara, atau produk", placeholder="contoh: NHS, ICE, Gotham, polisi")
    pilihan = df
    if cari:
        kunci = cari.lower()
        pilihan = df[df[["lembaga", "negara", "produk", "ringkasan", "sektor"]].apply(
            lambda b: b.str.lower().str.contains(kunci, regex=False)).any(axis=1)]
    if pilihan.empty:
        c2.warning("Tidak ada lembaga yang cocok.")
    else:
        nama = c2.selectbox("Lembaga", pilihan["lembaga"] + " · " + pilihan["negara"], index=0)
        baris = pilihan.iloc[(pilihan["lembaga"] + " · " + pilihan["negara"]).tolist().index(nama)]
        with st.container(border=True):
            a, b, c = st.columns(3)
            a.metric("Sejak", int(baris["tahun_mulai"]))
            b.metric("Status", baris["status"])
            c.metric("Nilai", format_usd(baris["nilai_usd_juta"]))
            st.markdown(f"<span style='background:{WARNA_SEKTOR[baris['sektor']]};padding:2px 10px;border-radius:10px;"
                        f"color:#fff;font-size:0.85rem'>{baris['sektor']}</span>", unsafe_allow_html=True)
            st.markdown(f"**{baris['lembaga']}** ({baris['negara']}, {baris['kota']}). Produk: *{baris['produk']}*.")
            st.write(baris["ringkasan"])
            if baris["catatan_nilai"]:
                nilai_asli = ""
                if pd.notna(baris["nilai_asli_juta"]):
                    nilai_asli = f"{baris['mata_uang']} {baris['nilai_asli_juta']:,.1f} juta. "
                st.caption(f"💵 {nilai_asli}{baris['catatan_nilai']}")
            st.caption(f"Kepastian: **{baris['kepastian']}** · Sumber: [{baris['sumber_nama']}]({baris['sumber_url']})")
            serupa = analisis.lembaga_serupa(df, baris)
            if not serupa.empty:
                st.caption("🔗 Mirip dengan: " + " · ".join(
                    f"**{r['lembaga']}** ({r['negara']}, sejak {int(r['tahun_mulai'])})" for _, r in serupa.iterrows()))
            terkait = analisis.kontroversi_untuk(baris, kon_semua)
            for _, k in terkait.iterrows():
                st.warning(f"**⚠️ {k['judul']}** ({k['tahun']}, {k['jenis']}). {k['ringkasan']} "
                           f"[{k['sumber_nama']}]({k['sumber_url']})")

# ----------------------------------------------------------------------------
# 4c. TIMELINE
# ----------------------------------------------------------------------------
with tab_waktu:
    tampilkan_tip(LABEL_TAB[2])
    tl = analisis.timeline_kumulatif(df)
    kiri, kanan = st.columns([3, 2])
    with kiri:
        # APA: setiap lembaga sebagai satu titik di tahun mulainya, dikelompokkan per sektor.
        # MENGAPA scatter, bukan bar: kita ingin melihat siapa, bukan hanya berapa.
        tsc = df.copy()
        fig_t = px.strip(tsc, x="tahun_mulai", y="sektor", color="status", color_discrete_map=WARNA_STATUS,
                         hover_data={"lembaga": True, "negara": True, "tahun_mulai": True, "sektor": False},
                         category_orders={"sektor": muat_data.SEKTOR, "status": muat_data.STATUS},
                         title="Kapan setiap lembaga mulai memakai Palantir")
        fig_t.update_traces(marker=dict(size=11, line=dict(color="#0b0f17", width=2)), jitter=0.5)
        fig_t.update_layout(xaxis_title=None, yaxis_title=None)
        aksesibel.tampilkan_grafik(st, "g7", rapikan(fig_t, 460), width="stretch", config=KONFIG_PLOTLY)
    with kanan:
        fig_a = go.Figure()
        fig_a.add_trace(go.Scatter(x=tl["tahun"], y=tl["aktif"], name="Lembaga aktif", mode="lines+markers",
                                   line=dict(color=WARNA_UTAMA, width=2), marker=dict(size=8),
                                   hovertemplate="%{x}: %{y} lembaga aktif<extra></extra>"))
        fig_a.add_trace(go.Bar(x=tl["tahun"], y=tl["baru"], name="Mulai tahun itu", marker_color="#3987e5",
                               marker_cornerradius=4, hovertemplate="%{x}: %{y} lembaga baru<extra></extra>"))
        fig_a.update_layout(title="Lembaga aktif per tahun", hovermode="x unified", barmode="overlay")
        aksesibel.tampilkan_grafik(st, "g8", rapikan(fig_a, 460), width="stretch", config=KONFIG_PLOTLY)

    st.subheader("⏳ Pelanggan paling setia")
    setia = analisis.durasi_hubungan(df, max(pd.Timestamp.today().year, int(df["tahun_mulai"].max())))
    fig_d = px.bar(setia.iloc[::-1], x="lama_tahun", y="lembaga", orientation="h", color="sektor",
                   color_discrete_map=WARNA_SEKTOR, custom_data=["negara", "tahun_mulai", "status"],
                   title="10 lembaga dengan hubungan terlama (tahun)")
    fig_d.update_traces(hovertemplate="<b>%{y}</b> · %{customdata[0]}<br>Sejak %{customdata[1]} · "
                                      "%{customdata[2]}<br>%{x} tahun<extra></extra>")
    fig_d.update_layout(xaxis_title="Lama hubungan (tahun)", yaxis_title=None, yaxis_categoryorder="array",
                        yaxis_categoryarray=setia["lembaga"].iloc[::-1].tolist())
    aksesibel.tampilkan_grafik(st, "g9", rapikan(fig_d, 420), width="stretch", config=KONFIG_PLOTLY)

    # Peta animasi: negara yang punya lembaga aktif di setiap tahun
    st.subheader("▶️ Penyebaran dari tahun ke tahun")
    animasi = analisis.peta_per_tahun(df[df["sektor"] != "Organisasi internasional"],
                                      int(df["tahun_mulai"].min()), int(df["tahun_mulai"].max()))
    if not animasi.empty:
        fig_m = px.choropleth(animasi, locations="iso3", color="jumlah", animation_frame="tahun",
                              hover_name="negara", range_color=(0, max(1, animasi["jumlah"].max())),
                              color_continuous_scale=SKALA_ORANYE,
                              labels={"jumlah": "Lembaga aktif"})
        fig_m.update_traces(marker_line_color="#0b0f17", marker_line_width=0.6)
        aksesibel.tampilkan_grafik(st, "g10", gaya_peta(fig_m, 520), width="stretch", config=KONFIG_PLOTLY)
        st.caption("Tekan ▶ untuk memutar. Lembaga yang kontraknya berakhir (misalnya NYPD 2017, Europol 2021) hilang dari peta pada tahun berikutnya.")

    st.markdown(
        "**Tiga gelombang.** (1) 2005–2012: intelijen dan polisi Amerika Serikat, lalu sekutu Five Eyes. "
        "(2) 2016–2020: kepolisian Eropa dan pandemi, saat pemerintah butuh dashboard cepat. "
        "(3) 2022–2026: perang di Ukraina dan AI militer (Maven, NATO, Inggris, Polandia), "
        "bersamaan dengan gelombang balik di Eropa: Swiss, Bundeswehr, Prancis, Belanda, dan Spanyol mulai menjaga jarak."
    )
    if mode_belajar:
        with st.expander("🎓 Menghitung 'aktif pada tahun X'"):
            st.markdown("Sebuah kontrak dihitung aktif pada tahun *t* jika sudah dimulai dan belum berakhir:")
            st.latex(r"\text{aktif}(t) = \{\, i \mid \text{mulai}_i \le t \;\wedge\; (\text{akhir}_i = \varnothing \;\vee\; \text{akhir}_i \ge t) \,\}")
            st.code("akhir = df['tahun_akhir'].astype('float')\n"
                    "aktif = df[(df['tahun_mulai'] <= t) & (akhir.isna() | (akhir >= t))]", language="python")
            st.markdown("Kolom `tahun_akhir` memakai tipe `Int64` (huruf I besar) milik pandas, yang bisa menyimpan "
                        "nilai kosong. Tipe `int64` biasa tidak bisa, sehingga kontrak yang masih berjalan akan "
                        "dipaksa menjadi angka desimal `NaN`.")

# ----------------------------------------------------------------------------
# 4d. CONTROVERSIES
# ----------------------------------------------------------------------------
with tab_kon:
    tampilkan_tip(LABEL_TAB[3])
    st.markdown("Setiap kontroversi diberi skor **dampak**: 1 = kritik dan liputan media, 2 = investigasi besar "
                "atau kampanye publik, 3 = berujung putusan pengadilan, kontrak dihentikan, atau diblokir.")
    kiri, kanan = st.columns(2)
    with kiri:
        per_jenis = analisis.ringkas_kontroversi(kon, "jenis").sort_values("jumlah")
        fig_j = px.bar(per_jenis, x="jumlah", y="jenis", orientation="h", text="jumlah",
                       color="dampak_rata", color_continuous_scale=[[0, "#3b2412"], [1, WARNA_UTAMA]],
                       range_color=(1, 3), title="Jenis kontroversi (warna = rata-rata dampak)")
        fig_j.update_traces(marker_cornerradius=4, textposition="outside",
                            hovertemplate="%{y}: %{x} kontroversi<br>rata-rata dampak %{marker.color:.1f}<extra></extra>")
        fig_j.update_layout(yaxis_title=None, xaxis_title=None, coloraxis_colorbar=dict(title="Dampak", thickness=10))
        aksesibel.tampilkan_grafik(st, "g11", rapikan(fig_j, 440), width="stretch", config=KONFIG_PLOTLY)
    with kanan:
        per_tahun = analisis.kontroversi_per_tahun(kon)
        fig_y = px.bar(per_tahun, x="tahun", y="jumlah", color="jenis", title="Kontroversi per tahun",
                       color_discrete_sequence=list(WARNA_SEKTOR.values()))
        fig_y.update_traces(marker_line_color="#0b0f17", marker_line_width=2,
                            hovertemplate="%{x} · %{fullData.name}: %{y}<extra></extra>")
        fig_y = rapikan(fig_y, 440)
        fig_y.update_layout(xaxis_title=None, yaxis_title=None, xaxis=dict(dtick=2),
                            legend=dict(orientation="h", yanchor="top", y=-0.12, x=0), margin=dict(t=50, b=10))
        aksesibel.tampilkan_grafik(st, "g12", fig_y, width="stretch", config=KONFIG_PLOTLY)

    hasil = analisis.ringkas_kontroversi(kon, "hasil")
    st.markdown("**Bagaimana akhirnya?** " + " · ".join(f"{h['hasil']}: **{h['jumlah']}**" for _, h in hasil.iterrows()))
    st.markdown(
        "**Polanya berbeda per kawasan.** Di Amerika Serikat, kritik berkisar pada imigrasi, deportasi, dan "
        "privasi data pajak. Di Inggris, sorotannya pada pengadaan tanpa tender dan data pasien NHS. Di Eropa "
        "daratan, isu terbesarnya adalah **kedaulatan data** dan konstitusi: siapa yang bisa mengakses data "
        "polisi dan militer jika vendornya perusahaan Amerika."
    )

    st.subheader("Daftar kontroversi")
    urut = st.radio("Urutkan", ["Dampak tertinggi", "Terbaru"], horizontal=True)
    daftar = kon.sort_values(["dampak", "tahun"] if urut == "Dampak tertinggi" else ["tahun", "dampak"], ascending=False)
    for _, k in daftar.iterrows():
        with st.expander(f"{'🔥' * int(k['dampak'])}  {k['judul']} · {k['negara']}, {k['tahun']}"):
            st.write(k["ringkasan"])
            st.caption(f"Jenis: {k['jenis']} · Hasil: {k['hasil']} · Sumber: [{k['sumber_nama']}]({k['sumber_url']})")
            lembaga_terkait = df_semua[df_semua["kontroversi"].str.contains(k["id"], regex=False)]["lembaga"].tolist()
            if lembaga_terkait:
                st.caption("Lembaga terkait: " + ", ".join(lembaga_terkait))

# ----------------------------------------------------------------------------
# 4e. FOLLOW THE REVENUE
# ----------------------------------------------------------------------------
with tab_uang:
    tampilkan_tip(LABEL_TAB[4])
    st.markdown("Kontrak di peta hanya sebagian kecil yang kebetulan diumumkan. Gambaran utuhnya ada di "
                "**laporan tahunan (10-K)** Palantir ke SEC: pendapatan per segmen dan per wilayah, diaudit.")
    seg = analisis.pangsa_pendapatan(pend, "segmen")
    wil = analisis.pangsa_pendapatan(pend, "wilayah")
    th_awal, th_akhir = int(seg["tahun"].min()), int(seg["tahun"].max())

    m1, m2, m3, m4 = st.columns(4)
    pemerintah_akhir = float(seg.loc[seg["tahun"] == th_akhir, "Pemerintah"].iloc[0])
    m1.metric(f"Pendapatan pemerintah {th_akhir}", format_usd(pemerintah_akhir))
    m2.metric("Porsi pemerintah", f"{seg.loc[seg['tahun'] == th_akhir, 'Pemerintah (%)'].iloc[0]:.0f}%")
    m3.metric(f"Pertumbuhan tahunan {th_awal}–{th_akhir}",
              f"{analisis.cagr(float(seg['Total'].iloc[0]), float(seg['Total'].iloc[-1]), th_akhir - th_awal):.0f}%",
              help="CAGR total pendapatan.")
    m4.metric(f"Porsi Amerika Serikat {th_akhir}", f"{wil.loc[wil['tahun'] == th_akhir, 'Amerika Serikat (%)'].iloc[0]:.0f}%",
              delta=f"{wil['Amerika Serikat (%)'].iloc[-1] - wil['Amerika Serikat (%)'].iloc[0]:+.0f} poin sejak {th_awal}")

    kiri, kanan = st.columns(2)
    with kiri:
        seg_long = seg.melt(id_vars="tahun", value_vars=["Pemerintah", "Komersial"], var_name="segmen", value_name="juta")
        fig_s = px.bar(seg_long, x="tahun", y="juta", color="segmen", title="Pendapatan per segmen (juta USD)",
                       color_discrete_map={"Pemerintah": WARNA_UTAMA, "Komersial": "#3987e5"})
        fig_s.update_traces(marker_line_color="#0b0f17", marker_line_width=2,
                            hovertemplate="%{x} · %{fullData.name}: $%{y:,.0f} juta<extra></extra>")
        fig_s.update_layout(xaxis_title=None, yaxis_title=None)
        aksesibel.tampilkan_grafik(st, "g13", rapikan(fig_s, 420), width="stretch", config=KONFIG_PLOTLY)
    with kanan:
        wil_long = wil.melt(id_vars="tahun", value_vars=["Amerika Serikat (%)", "Inggris (%)", "Negara lain (%)"],
                            var_name="wilayah", value_name="persen")
        wil_long["wilayah"] = wil_long["wilayah"].str.replace(" (%)", "", regex=False)
        fig_w = px.area(wil_long, x="tahun", y="persen", color="wilayah", title="Porsi pendapatan per wilayah (%)",
                        color_discrete_map={"Amerika Serikat": "#3987e5", "Inggris": WARNA_UTAMA, "Negara lain": "#199e70"})
        fig_w.update_traces(line=dict(width=2), hovertemplate="%{x} · %{fullData.name}: %{y:.1f}%<extra></extra>")
        fig_w.update_layout(xaxis_title=None, yaxis_title=None, yaxis=dict(range=[0, 100]), hovermode="x unified")
        aksesibel.tampilkan_grafik(st, "g14", rapikan(fig_w, 420), width="stretch", config=KONFIG_PLOTLY)

    tumbuh = analisis.pertumbuhan_tahunan(pend, "segmen").dropna(subset=["tumbuh_persen"])
    if not tumbuh.empty:
        fig_g = px.line(tumbuh, x="tahun", y="tumbuh_persen", color="kategori", markers=True,
                        title="Pertumbuhan pendapatan dibanding tahun sebelumnya (%)",
                        color_discrete_map={"Pemerintah": WARNA_UTAMA, "Komersial": "#3987e5"})
        fig_g.update_traces(hovertemplate="%{x} · %{fullData.name}: %{y:+.0f}%<extra></extra>")
        fig_g.add_hline(y=0, line_dash="dot", line_color="#6b7280")
        fig_g.update_layout(xaxis_title=None, yaxis_title=None, yaxis_ticksuffix="%", legend_title=None,
                            xaxis=dict(dtick=1))
        aksesibel.tampilkan_grafik(st, "g15", rapikan(fig_g, 340), width="stretch", config=KONFIG_PLOTLY)

    st.markdown(
        f"**Bacaannya:** Inggris konsisten menyumbang 10–16% pendapatan, terbesar kedua setelah Amerika Serikat, "
        f"cocok dengan banyaknya kontrak Inggris di peta (NHS, MoD, polisi). Sebaliknya, porsi negara lain menyusut dari "
        f"{wil['Negara lain (%)'].iloc[0]:.0f}% ({th_awal}) menjadi {wil['Negara lain (%)'].iloc[-1]:.0f}% ({th_akhir}): "
        "pertumbuhan Palantir makin bertumpu pada pasar Amerika, tepat saat sebagian Eropa mulai mundur."
    )
    if mode_belajar:
        with st.expander("🎓 Membaca tabel 10-K dari SEC EDGAR"):
            st.markdown(
                "`scripts/ambil_pendapatan_sec.py` mengunduh tiga 10-K (FY2021, FY2023, FY2025). Setiap 10-K memuat "
                "tiga tahun, jadi tiga dokumen sudah mencakup 2019–2025. Tabel HTML-nya berantakan: satu angka bisa "
                "terpecah menjadi `$`, `1,569,605`, `)` di sel terpisah, dan setiap sel terduplikasi karena *colspan*. "
                "`src/sec.py` merapikannya:"
            )
            st.code("bersihkan_baris(['Government', 'Government', '$', '2,402,287', '2,402,287', '$', '1,569,605'])\n"
                    "# -> ['Government', '2,402,287', '1,569,605']", language="python")
            st.markdown("Jebakan yang ditemukan: 10-K lama melaporkan **Prancis** terpisah, 10-K baru memasukkannya ke "
                        "*Rest of world*. Jika data digabung per kategori, tahun 2021 terhitung ganda. Solusinya: untuk "
                        "setiap tahun, ambil semua kategori dari 10-K **terbaru** yang memuat tahun itu.")
            st.markdown("CAGR (*compound annual growth rate*):")
            st.latex(r"\text{CAGR} = \left(\frac{\text{nilai akhir}}{\text{nilai awal}}\right)^{1/n} - 1")

# ----------------------------------------------------------------------------
# 4f. DATA & SOURCES
# ----------------------------------------------------------------------------
with tab_data:
    tampilkan_tip(LABEL_TAB[5])
    st.subheader("Lembaga pengguna")
    tabel = df[["lembaga", "negara", "sektor", "produk", "tahun_mulai", "tahun_akhir", "status",
                "nilai_usd_juta", "kepastian", "ringkasan", "sumber_url"]].rename(columns={
        "lembaga": "Lembaga", "negara": "Negara", "sektor": "Sektor", "produk": "Produk",
        "tahun_mulai": "Mulai", "tahun_akhir": "Akhir", "status": "Status", "nilai_usd_juta": "Nilai (juta USD)",
        "kepastian": "Kepastian", "ringkasan": "Ringkasan", "sumber_url": "Sumber"})
    st.dataframe(tabel, hide_index=True, width="stretch", column_config=KONFIG_TABEL, height=420)
    st.download_button("⬇️ Download pengguna_palantir.csv", df_semua.drop(columns=["masih_berjalan"]).to_csv(index=False),
                       "pengguna_palantir.csv", "text/csv")

    st.subheader("Kontroversi")
    st.dataframe(kon_semua.rename(columns={"sumber_url": "Sumber"}), hide_index=True, width="stretch",
                 column_config=KONFIG_TABEL, height=320)
    st.download_button("⬇️ Download kontroversi.csv", kon_semua.to_csv(index=False), "kontroversi.csv", "text/csv")
    st.download_button("📝 Unduh laporan Markdown", laporan.laporan_markdown(df, kon).encode("utf-8"),
                       "laporan_pengguna_palantir.md", "text/markdown",
                       help="Angka utama, negara dan sektor dengan lembaga terbanyak, serta kontroversi terbaru sesuai filter dalam format Markdown.")
    with st.expander("📣 Teks ringkas untuk dibagikan"):
        st.caption("Satu paragraf (maks. 280 karakter) yang merangkum filter saat ini. Salin dari kotak di bawah.")
        st.code(laporan.teks_bagikan(df, kon), language=None)
    with st.expander("🩺 Cek kualitas data"):
        st.caption("Pemeriksaan otomatis: ID ganda, tahun tidak konsisten, nilai tanpa mata uang, kepastian di luar daftar, "
                   "rujukan kontroversi yang tidak ada. Baris berstatus *perhatian* perlu dicek sebelum angka dikutip.")
        st.dataframe(laporan.cek_kualitas(df_semua, kon_semua), width="stretch", hide_index=True)

    st.subheader("Pendapatan Palantir (10-K)")
    st.dataframe(pend.rename(columns={"sumber_url": "Sumber"}), hide_index=True, width="stretch",
                 column_config=KONFIG_TABEL, height=260)

    st.subheader("Metodologi & keterbatasan")
    st.markdown(
        "- **Kurasi manual.** Setiap baris dirangkum dari satu sumber utama yang ditautkan. Prioritas sumber: "
        "pengumuman resmi atau dokumen pengadaan, lalu media dengan reputasi baik, lalu investigasi jurnalis.\n"
        "- **Kepastian.** *Resmi* = diumumkan pemerintah/Palantir atau tercatat di dokumen pengadaan. "
        "*Laporan media* = berasal dari liputan; bisa dibantah oleh pihak terkait.\n"
        "- **Nilai kontrak** sering berupa *plafon* (batas atas), bukan uang yang benar-benar dibelanjakan. "
        "Konversi ke USD memakai kurs perkiraan tetap: "
        + ", ".join(f"1 {k} = {v} USD" for k, v in analisis.KURS_KE_USD.items() if k != "USD") + ".\n"
        "- **Tidak lengkap.** Banyak kontrak intelijen dan militer bersifat rahasia. Korporasi hanya dicantumkan "
        "sebagai contoh (Airbus, bp, SOMPO, KT/LIG Nex1, Dubai Holding), bukan daftar lengkap ratusan klien komersial.\n"
        "- **Bukan penilaian.** Skor dampak kontroversi menggambarkan konsekuensinya (kritik, investigasi, putusan), "
        "bukan menilai siapa yang benar."
    )

# ----------------------------------------------------------------------------
# 4g. HOW IT WORKS
# ----------------------------------------------------------------------------
with tab_cara:
    tampilkan_tip(LABEL_TAB[6])
    # APA: cakupan dan umur setiap dataset. MENGAPA: rincian dari lencana 🕒 di sidebar.
    with st.expander("📅 Cakupan & kesegaran data"):
        st.caption("Tanggal terakhir tiap dataset dibanding hari ini. Status mengikuti jadwal pembaruan sumbernya: "
                   "🟢 sesuai jadwal, 🟡 mulai terlambat, 🔴 jauh lewat jadwal, ⚪ arsip yang memang tidak diperbarui.")
        st.dataframe(kesegaran.tabel_kesegaran(KESEGARAN), hide_index=True, width="stretch")
    # APA: kamus data per berkas dan kolom. MENGAPA: jenis, isi kosong, dan rentang tiap kolom kelihatan tanpa membuka
    # berkasnya; dokumen Markdown-nya bisa diunduh.
    with st.expander(kamus_data.JUDUL):
        st.caption(kamus_data.PENGANTAR)
        kamus = muat_kamus_data()
        if not kamus:
            st.info(kamus_data.TANPA_DATA)
        else:
            st.caption(kamus_data.teks_ringkasan(kamus))
            st.dataframe(pd.DataFrame(kamus_data.tabel_berkas(kamus)), hide_index=True, width="stretch")
            pilihan_kamus = st.selectbox("Berkas", [b.nama for b in kamus], key="kamus_berkas")
            berkas_kamus = next(b for b in kamus if b.nama == pilihan_kamus)
            st.dataframe(pd.DataFrame(kamus_data.tabel_kolom(berkas_kamus)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh kamus data (.md)", kamus_data.teks_markdown(kamus),
                               kamus_data.NAMA_BERKAS, "text/markdown", key="unduh_kamus")
    # APA: sebaran satu kolom angka dan baris yang menyimpang. MENGAPA: satu nilai ekstrem cukup untuk menggeser rata-rata
    # dan skala grafik; median, kuartil, dan daftar pencilan menunjukkan baris mana yang perlu dicek lebih dulu.
    with st.expander(sebaran.JUDUL):
        st.caption(sebaran.PENGANTAR)
        sb_tabel = muat_tabel_sebaran()
        if not sb_tabel:
            st.info(sebaran.TANPA_DATA)
        else:
            sb_nama = list(sb_tabel)
            sb_berkas = st.selectbox(
                "Berkas data", sb_nama, key="sebaran_berkas",
                index=sb_nama.index(sebaran.BERKAS_CONTOH) if sebaran.BERKAS_CONTOH in sb_nama else 0,
            )
            sb_df = sb_tabel[sb_berkas]
            sb_opsi = sebaran.kolom_angka(sb_df)
            sb_awal = sebaran.kolom_bawaan(sb_df)
            sb_kiri, sb_kanan = st.columns(2)
            sb_kolom = sb_kiri.selectbox("Kolom angka", sb_opsi, key="sebaran_kolom",
                                         index=sb_opsi.index(sb_awal) if sb_awal in sb_opsi else 0)
            sb_pengali = sb_kanan.radio("Batas pencilan", sebaran.PILIHAN_PENGALI, horizontal=True,
                                        key="sebaran_pengali", format_func=sebaran.format_pengali)
            sb_hasil = sebaran.ringkas(sb_df, sb_kolom, sb_pengali)
            st.caption(sebaran.teks_ringkasan(sb_hasil))
            aksesibel.tampilkan_grafik(st, "sebaran", sebaran.grafik(sb_df, sb_hasil, template=TEMPLATE),
                                       width="stretch", key="grafik_sebaran")
            st.dataframe(pd.DataFrame(sebaran.tabel_statistik(sb_hasil)), hide_index=True, width="stretch")
            sb_luar = sebaran.pencilan(sb_df, sb_hasil)
            if sb_luar.empty:
                st.info(sebaran.TANPA_PENCILAN)
            else:
                st.dataframe(sb_luar, hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh baris pencilan (.csv)", sebaran.csv_pencilan(sb_df, sb_hasil),
                                   sebaran.nama_berkas_csv(sb_berkas, sb_hasil), "text/csv", key="unduh_pencilan")
    # APA: tabel silang dua kolom kategori. MENGAPA: "berapa per X per Y?" butuh dua sumbu sekaligus, dan di spreadsheet
    # ini berarti pivot table manual yang mudah salah; di sini jumlah di tepi selalu utuh walau kategorinya dilipat.
    with st.expander(tabel_silang.JUDUL):
        st.caption(tabel_silang.PENGANTAR)
        ts_tabel = muat_tabel_silang()
        if not ts_tabel:
            st.info(tabel_silang.TANPA_DATA)
        else:
            ts_nama = list(ts_tabel)
            ts_berkas = st.selectbox(
                "Berkas data", ts_nama, key="silang_berkas",
                index=ts_nama.index(tabel_silang.BERKAS_CONTOH) if tabel_silang.BERKAS_CONTOH in ts_nama else 0,
            )
            ts_df = ts_tabel[ts_berkas]
            ts_baris_awal, ts_kolom_awal, ts_ukuran_awal, ts_angka_awal = tabel_silang.bawaan(ts_df)
            ts_sumbu = tabel_silang.kolom_silang(ts_df)
            ts_kiri, ts_kanan = st.columns(2)
            ts_baris = ts_kiri.selectbox("Baris", ts_sumbu, key="silang_baris", index=ts_sumbu.index(ts_baris_awal))
            ts_opsi_kolom = [s for s in ts_sumbu if s != ts_baris]
            ts_kolom = ts_kanan.selectbox("Kolom", ts_opsi_kolom, key="silang_kolom",
                                          index=ts_opsi_kolom.index(ts_kolom_awal) if ts_kolom_awal in ts_opsi_kolom else 0)
            ts_opsi_ukuran = tabel_silang.ukuran_tersedia(ts_df)
            ts_ukuran = ts_kiri.selectbox("Isi sel", ts_opsi_ukuran, key="silang_ukuran",
                                          index=ts_opsi_ukuran.index(ts_ukuran_awal))
            ts_angka = None
            if ts_ukuran != tabel_silang.BARIS:
                ts_opsi_angka = tabel_silang.kolom_angka(ts_df)
                ts_angka = ts_kanan.selectbox("Kolom angka", ts_opsi_angka, key="silang_angka",
                                              index=ts_opsi_angka.index(ts_angka_awal) if ts_angka_awal in ts_opsi_angka else 0)
            ts_maks = st.radio("Kategori per sumbu", tabel_silang.PILIHAN_MAKS, horizontal=True, key="silang_maks",
                               index=tabel_silang.PILIHAN_MAKS.index(tabel_silang.MAKS_KATEGORI))
            ts_hasil = tabel_silang.hitung(ts_df, ts_baris, ts_kolom, ts_ukuran, ts_angka, ts_maks)
            st.caption(tabel_silang.teks_ringkasan(ts_hasil))
            ts_mode = st.radio("Tampilan", tabel_silang.tampilan_tersedia(ts_hasil), horizontal=True, key="silang_tampilan")
            st.dataframe(tabel_silang.tabel_teks(ts_hasil, ts_mode), hide_index=True, width="stretch")
            if ts_hasil.jumlah_data:
                aksesibel.tampilkan_grafik(st, "silang", tabel_silang.grafik(ts_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_silang")
            st.download_button("⬇️ Unduh tabel silang (.csv)", tabel_silang.csv_silang(ts_hasil, ts_mode),
                               tabel_silang.nama_berkas_csv(ts_berkas, ts_hasil, ts_mode), "text/csv", key="unduh_silang")
    # APA: saring baris satu berkas data dengan syarat per kolom. MENGAPA: "tunjukkan hanya baris yang ..." adalah langkah
    # pertama sebelum menghitung apa pun, dan hasilnya harus bisa dibawa pulang sebagai CSV, bukan hanya dilihat di layar.
    with st.expander(penyaring.JUDUL):
        st.caption(penyaring.PENGANTAR)
        ps_tabel = muat_tabel_penyaring()
        if not ps_tabel:
            st.info(penyaring.TANPA_DATA)
        else:
            ps_nama = list(ps_tabel)
            ps_berkas = st.selectbox(
                "Berkas data", ps_nama, key="saring_berkas",
                index=ps_nama.index(penyaring.BERKAS_CONTOH) if penyaring.BERKAS_CONTOH in ps_nama else 0,
            )
            ps_df = ps_tabel[ps_berkas]
            ps_jenis = penyaring.jenis_kolom(ps_df)
            ps_kolom = st.multiselect("Kolom yang disaring", list(ps_jenis), key="saring_kolom",
                                      placeholder="pilih satu kolom atau lebih")
            ps_syarat = []
            for ps_k in ps_kolom:
                ps_seri = ps_df[ps_k]
                if ps_jenis[ps_k] == penyaring.ANGKA:
                    ps_bawah, ps_atas = penyaring.rentang(ps_seri)
                    if penyaring.bulat(ps_seri):
                        ps_bawah, ps_atas = int(ps_bawah), int(ps_atas)
                    if ps_bawah == ps_atas:
                        st.caption(f"{ps_k}: semua nilainya {penyaring.format_angka(ps_bawah)}, tidak perlu disaring.")
                        continue
                    ps_pilih = st.slider(f"{ps_k} (angka)", ps_bawah, ps_atas, (ps_bawah, ps_atas),
                                         key=f"saring_nilai_{ps_k}")
                    ps_syarat.append(penyaring.syarat_rentang(ps_k, *ps_pilih))
                elif ps_jenis[ps_k] == penyaring.KATEGORI:
                    ps_pilih = st.multiselect(f"{ps_k} (kategori)", penyaring.pilihan(ps_seri),
                                              key=f"saring_nilai_{ps_k}", placeholder="semua nilai")
                    if ps_pilih:
                        ps_syarat.append(penyaring.syarat_pilihan(ps_k, ps_pilih))
                else:
                    ps_kata = st.text_input(f"{ps_k} (teks)", key=f"saring_nilai_{ps_k}", placeholder="potongan kata")
                    if ps_kata.strip():
                        ps_syarat.append(penyaring.syarat_teks(ps_k, ps_kata))
            ps_hasil = penyaring.terapkan(ps_df, ps_syarat)
            st.caption(penyaring.teks_ringkasan(len(ps_df), len(ps_hasil), ps_syarat))
            if ps_syarat:
                st.dataframe(pd.DataFrame(penyaring.tabel_syarat(ps_syarat)), hide_index=True, width="stretch")
            st.dataframe(penyaring.tabel_tampil(ps_hasil), hide_index=True, width="stretch")
            if len(ps_hasil) > penyaring.MAKS_TAMPIL:
                st.caption(f"Hanya {penyaring.MAKS_TAMPIL} baris pertama yang tampil; berkas unduhannya memuat semua baris.")
            st.download_button("⬇️ Unduh hasil saringan (.csv)", penyaring.csv_hasil(ps_hasil),
                               penyaring.nama_berkas_csv(ps_berkas, ps_syarat), "text/csv", key="unduh_saringan")
    # APA: seberapa terpusat satu ukuran di segelintir kategori. MENGAPA: klasemen menunjukkan siapa yang terbesar, tetapi
    # belum menjawab apakah yang terbesar itu menguasai semuanya; diagram Pareto dan HHI menjawabnya dengan angka.
    with st.expander(konsentrasi.JUDUL):
        st.caption(konsentrasi.PENGANTAR)
        ks_tabel = muat_tabel_klasemen()
        if not ks_tabel:
            st.info(konsentrasi.TANPA_DATA)
        else:
            ks_nama = list(ks_tabel)
            ks_berkas = st.selectbox(
                "Berkas data", ks_nama, key="konsentrasi_berkas",
                index=ks_nama.index(konsentrasi.BERKAS_CONTOH) if konsentrasi.BERKAS_CONTOH in ks_nama else 0,
            )
            ks_df = pilih_rincian(ks_berkas, ks_tabel[ks_berkas], "konsentrasi_rincian")
            ks_kategori_awal, ks_ukuran_awal, ks_angka_awal = konsentrasi.bawaan(ks_df)
            ks_opsi_kategori = klasemen.kolom_kategori(ks_df)
            ks_opsi_ukuran = [u for u in konsentrasi.UKURAN if u in klasemen.ukuran_tersedia(ks_df)]
            ks_kiri, ks_kanan = st.columns(2)
            ks_kategori = ks_kiri.selectbox("Kolom kategori", ks_opsi_kategori, key="konsentrasi_kategori",
                                            index=ks_opsi_kategori.index(ks_kategori_awal))
            ks_ukuran = ks_kanan.selectbox("Ukuran", ks_opsi_ukuran, key="konsentrasi_ukuran",
                                           index=ks_opsi_ukuran.index(ks_ukuran_awal))
            ks_angka = None
            if ks_ukuran == konsentrasi.TOTAL:
                ks_opsi_angka = klasemen.kolom_angka(ks_df)
                ks_angka = st.selectbox("Kolom angka", ks_opsi_angka, key="konsentrasi_angka",
                                        index=ks_opsi_angka.index(ks_angka_awal) if ks_angka_awal in ks_opsi_angka else 0)
            ks_target = st.radio("Target pangsa kumulatif (%)", konsentrasi.PILIHAN_TARGET, horizontal=True,
                                 key="konsentrasi_target", index=konsentrasi.PILIHAN_TARGET.index(konsentrasi.TARGET))
            try:
                ks_hasil = konsentrasi.hitung(ks_df, ks_kategori, ks_ukuran, ks_angka, ks_target)
            except ValueError as e:
                st.info(f"Konsentrasi tidak bisa dihitung: {e}.")
            else:
                st.caption(konsentrasi.teks_ringkasan(ks_hasil))
                aksesibel.tampilkan_grafik(st, "konsentrasi", konsentrasi.grafik(ks_hasil, template=TEMPLATE),
                                           deskripsi=konsentrasi.deskripsi(ks_hasil), width="stretch",
                                           key="grafik_konsentrasi")
                st.dataframe(pd.DataFrame(konsentrasi.tabel_kunci(ks_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua kategori (.csv)", konsentrasi.csv_konsentrasi(ks_hasil),
                                   "konsentrasi.csv", "text/csv", key="unduh_konsentrasi")
    # APA: klasemen kategori menurut satu ukuran. MENGAPA: "siapa yang paling besar?" adalah pertanyaan pertama pada
    # tabel apa pun, dan jawabannya tidak boleh bergantung pada pengurutan manual di spreadsheet.
    with st.expander(klasemen.JUDUL):
        st.caption(klasemen.PENGANTAR)
        kl_tabel = muat_tabel_klasemen()
        if not kl_tabel:
            st.info(klasemen.TANPA_DATA)
        else:
            kl_nama = list(kl_tabel)
            kl_berkas = st.selectbox(
                "Berkas data", kl_nama, key="klasemen_berkas",
                index=kl_nama.index(klasemen.BERKAS_CONTOH) if klasemen.BERKAS_CONTOH in kl_nama else 0,
            )
            kl_df = pilih_rincian(kl_berkas, kl_tabel[kl_berkas], "klasemen_rincian")
            kl_kategori_awal, kl_ukuran_awal, kl_angka_awal = klasemen.bawaan(kl_df)
            kl_opsi_kategori = klasemen.kolom_kategori(kl_df)
            kl_opsi_ukuran = klasemen.ukuran_tersedia(kl_df)
            kl_kiri, kl_kanan = st.columns(2)
            kl_kategori = kl_kiri.selectbox("Kolom kategori", kl_opsi_kategori, key="klasemen_kategori",
                                            index=kl_opsi_kategori.index(kl_kategori_awal))
            kl_ukuran = kl_kanan.selectbox("Ukuran", kl_opsi_ukuran, key="klasemen_ukuran",
                                           index=kl_opsi_ukuran.index(kl_ukuran_awal))
            kl_angka = None
            if kl_ukuran != klasemen.BARIS:
                kl_opsi_angka = klasemen.kolom_angka(kl_df)
                kl_angka = st.selectbox("Kolom angka", kl_opsi_angka, key="klasemen_angka",
                                        index=kl_opsi_angka.index(kl_angka_awal) if kl_angka_awal in kl_opsi_angka else 0)
            kl_kiri, kl_kanan = st.columns(2)
            kl_n = kl_kiri.radio("Tampilkan", klasemen.PILIHAN_N, horizontal=True, key="klasemen_n",
                                 index=klasemen.PILIHAN_N.index(klasemen.N_BAWAAN))
            kl_arah = kl_kanan.radio("Urutan", klasemen.ARAH, horizontal=True, key="klasemen_arah")
            kl_hasil = klasemen.susun(kl_df, kl_kategori, kl_ukuran, kl_angka, kl_n, kl_arah)
            st.caption(klasemen.teks_ringkasan(kl_hasil))
            if kl_hasil.baris:
                aksesibel.tampilkan_grafik(st, "klasemen", klasemen.grafik(kl_hasil, template=TEMPLATE),
                                           width="stretch", key="grafik_klasemen")
                st.dataframe(pd.DataFrame(klasemen.tabel_klasemen(kl_hasil)), hide_index=True, width="stretch")
    # APA: naik turunnya satu ukuran dari periode pertama sampai terakhir. MENGAPA: membandingkan dua periode bisa
    # menyesatkan kalau salah satunya kebetulan ekstrem; di sini kelihatan juga jeda data dan periode yang belum penuh.
    with st.expander(tren_periode.JUDUL):
        st.caption(tren_periode.PENGANTAR)
        tp_tabel = muat_tabel_periode()
        if not tp_tabel:
            st.info(tren_periode.TANPA_DATA)
        else:
            tp_nama = list(tp_tabel)
            tp_berkas = st.selectbox(
                "Berkas data", tp_nama, key="tren_berkas",
                index=tp_nama.index(tren_periode.BERKAS_CONTOH) if tren_periode.BERKAS_CONTOH in tp_nama else 0,
            )
            tp_df = tp_tabel[tp_berkas]
            tp_jenis = dua_periode.kolom_waktu(tp_df)
            tp_ukuran_awal, tp_angka_awal = tren_periode.bawaan(tp_df)
            tp_kiri, tp_kanan = st.columns(2)
            tp_waktu = tp_kiri.selectbox("Kolom waktu", list(tp_jenis), key="tren_waktu")
            tp_opsi_ukuran = tren_periode.ukuran_tersedia(tp_df)
            tp_ukuran = tp_kanan.selectbox("Ukuran", tp_opsi_ukuran, key="tren_ukuran",
                                           index=tp_opsi_ukuran.index(tp_ukuran_awal))
            tp_angka = None
            if tp_ukuran != tren_periode.BARIS:
                tp_opsi_angka = dua_periode.kolom_angka(tp_df)
                tp_angka = st.selectbox("Kolom angka", tp_opsi_angka, key="tren_angka",
                                        index=tp_opsi_angka.index(tp_angka_awal) if tp_angka_awal in tp_opsi_angka else 0)
            tp_kelompok, tp_isi = tren_periode.KELOMPOK_BAWAAN.get(tp_berkas, (tren_periode.SEMUA, None))
            tp_opsi_kelompok = [tren_periode.SEMUA, *klasemen.kolom_kategori(tp_df)]
            tp_kiri, tp_kanan = st.columns(2)
            tp_kelompok = tp_kiri.selectbox("Persempit menurut", tp_opsi_kelompok, key="tren_kelompok",
                                            index=tp_opsi_kelompok.index(tp_kelompok))
            if tp_kelompok != tren_periode.SEMUA:
                tp_opsi_isi = tren_periode.nilai_kelompok(tp_df, tp_kelompok)
                tp_isi = tp_kanan.selectbox("Hanya", tp_opsi_isi, key="tren_isi",
                                            index=tp_opsi_isi.index(tp_isi) if tp_isi in tp_opsi_isi else 0)
                tp_df = tren_periode.pilih_kelompok(tp_df, tp_kelompok, tp_isi)
            tp_satuan_awal = dua_periode.satuan_bawaan(dua_periode.ke_waktu(tp_df[tp_waktu], tp_jenis[tp_waktu]),
                                                       tp_jenis[tp_waktu])
            tp_opsi_satuan = tren_periode.satuan_tersedia(tp_jenis[tp_waktu])
            tp_kiri, tp_kanan = st.columns(2)
            tp_satuan = tp_kiri.radio("Satuan periode", tp_opsi_satuan, horizontal=True, key="tren_satuan",
                                      index=tp_opsi_satuan.index(tp_satuan_awal))
            tp_jendela = tp_kanan.radio("Rata-rata bergerak (periode)", tren_periode.PILIHAN_JENDELA, horizontal=True,
                                        key="tren_jendela", index=tren_periode.PILIHAN_JENDELA.index(tren_periode.JENDELA),
                                        help="1 berarti tanpa rata-rata bergerak")
            try:
                tp_hasil = tren_periode.susun(tp_df, tp_waktu, tp_satuan, tp_ukuran, tp_angka, tp_jendela)
            except ValueError as e:
                st.info(f"Tren tidak bisa dihitung: {e}.")
            else:
                st.caption(tren_periode.teks_ringkasan(tp_hasil))
                aksesibel.tampilkan_grafik(st, "tren_periode", tren_periode.grafik(tp_hasil, template=TEMPLATE),
                                           deskripsi=tren_periode.deskripsi(tp_hasil), width="stretch",
                                           key="grafik_tren_periode")
                st.dataframe(pd.DataFrame(tren_periode.tabel_tren(tp_hasil)), hide_index=True, width="stretch")
                st.download_button("⬇️ Unduh semua periode (.csv)", tren_periode.csv_tren(tp_hasil),
                                   "tren_per_periode.csv", "text/csv", key="unduh_tren")
    # APA: dua periode dari satu berkas data berdampingan. MENGAPA: pertanyaan "dibanding periode sebelumnya naik
    # atau turun?" bisa dijawab langsung dari data yang ada, tanpa mengunduh dan mengolahnya di spreadsheet.
    with st.expander(dua_periode.JUDUL):
        st.caption(dua_periode.PENGANTAR)
        bp_tabel = muat_tabel_periode()
        if not bp_tabel:
            st.info(dua_periode.TANPA_DATA)
        else:
            bp_nama = list(bp_tabel)
            bp_berkas = st.selectbox(
                "Berkas data", bp_nama, key="periode_berkas",
                index=bp_nama.index(dua_periode.BERKAS_CONTOH) if dua_periode.BERKAS_CONTOH in bp_nama else 0,
            )
            bp_df = pilih_rincian(bp_berkas, bp_tabel[bp_berkas], "periode_rincian")
            bp_jenis = dua_periode.kolom_waktu(bp_df)
            bp_kolom = st.selectbox("Kolom waktu", list(bp_jenis), key="periode_kolom")
            bp_waktu = dua_periode.ke_waktu(bp_df[bp_kolom], bp_jenis[bp_kolom])
            bp_satuan = st.radio(
                "Satuan periode", dua_periode.SATUAN, horizontal=True, key="periode_satuan",
                index=dua_periode.SATUAN.index(dua_periode.satuan_bawaan(bp_waktu, bp_jenis[bp_kolom])),
            )
            bp_daftar = dua_periode.daftar_periode(bp_waktu, bp_satuan)
            bp_bawaan = dua_periode.periode_bawaan(bp_daftar)
            if bp_bawaan is None:
                st.info(dua_periode.TANPA_DATA)
            else:
                bp_label = [p.label for p in bp_daftar]
                bp_kiri, bp_kanan = st.columns(2)
                bp_a = dua_periode.cari_periode(bp_daftar, bp_kiri.selectbox(
                    "Periode A", bp_label, index=bp_label.index(bp_bawaan[0].label), key="periode_a"))
                bp_b = dua_periode.cari_periode(bp_daftar, bp_kanan.selectbox(
                    "Periode B", bp_label, index=bp_label.index(bp_bawaan[1].label), key="periode_b"))
                bp_baris = dua_periode.bandingkan(bp_df, bp_kolom, bp_a, bp_b)
                st.caption(dua_periode.teks_ringkasan(bp_baris, bp_a.label, bp_b.label))
                st.dataframe(pd.DataFrame(dua_periode.tabel_banding(bp_baris, bp_a.label, bp_b.label)),
                             hide_index=True, width="stretch")
    # APA: satu kotak pencarian untuk semua berkas data. MENGAPA: pertanyaan "kata ini ada di berkas mana?" tidak perlu
    # membuka berkas satu per satu.
    with st.expander(pencarian.JUDUL):
        st.caption(pencarian.PENGANTAR)
        kata_cari = st.text_input("Kata kunci", placeholder=f"contoh: {pencarian.CONTOH}", key="cari_data")
        if kata_cari.strip():
            tabel_cari = muat_tabel_pencarian()
            hasil_cari = pencarian.cari(tabel_cari, kata_cari)
            (st.success if hasil_cari else st.info)(pencarian.teks_ringkasan(hasil_cari, kata_cari, len(tabel_cari)))
            if hasil_cari:
                st.dataframe(pd.DataFrame(pencarian.tabel_hasil(hasil_cari)), hide_index=True, width="stretch")
                for cocokan in hasil_cari:
                    st.markdown(pencarian.contoh_markdown(cocokan, kata_cari))
    with st.expander(cuplikan.JUDUL):
        st.caption(cuplikan.PENGANTAR)
        cuplikan_lama = cuplikan.muat_cuplikan()
        if cuplikan_lama is None:
            st.info(cuplikan.TANPA_CUPLIKAN)
        else:
            daftar_perubahan = cuplikan.bandingkan(cuplikan_lama, cuplikan.buat_cuplikan())
            pesan = st.warning if cuplikan.ada_perubahan(daftar_perubahan) else st.success
            pesan(cuplikan.teks_ringkasan(daftar_perubahan, cuplikan_lama.get("dibuat")))
            st.dataframe(pd.DataFrame(cuplikan.tabel_perubahan(daftar_perubahan)), hide_index=True, width="stretch")

    # APA: satu berkas data sebagai halaman HTML A4 yang siap dicetak. MENGAPA: mencetak aplikasinya langsung ikut
    # membawa menu dan tombol, dan tabelnya terpotong di tepi layar.
    with st.expander(halaman_cetak.JUDUL):
        st.caption(halaman_cetak.PENGANTAR)
        tabel_cetak = muat_tabel_cetak(paket_data.tanda_isi())
        if not tabel_cetak:
            st.info(halaman_cetak.TANPA_DATA)
        else:
            hc_nama = list(tabel_cetak)
            hc_berkas = st.selectbox(
                "Berkas data", hc_nama, key="cetak_berkas",
                index=hc_nama.index(halaman_cetak.BERKAS_CONTOH) if halaman_cetak.BERKAS_CONTOH in hc_nama else 0,
            )
            hc_df = tabel_cetak[hc_berkas]
            hc_kolom = st.multiselect("Kolom yang dicetak", list(hc_df.columns), halaman_cetak.kolom_bawaan(hc_df),
                                      key="cetak_kolom")
            hc_baris = st.radio("Baris pertama yang dicetak", halaman_cetak.PILIHAN_BARIS, horizontal=True,
                                index=halaman_cetak.PILIHAN_BARIS.index(halaman_cetak.BARIS_BAWAAN), key="cetak_baris")
            try:
                hc_cetak = halaman_cetak.siapkan(hc_df, hc_kolom, hc_baris)
            except ValueError as e:
                st.info(f"Halaman belum bisa dibuat: {e}.")
            else:
                st.caption(halaman_cetak.teks_ringkasan(hc_df, hc_cetak))
                st.download_button("⬇️ Unduh halaman cetak (.html)",
                                   susun_halaman_cetak(paket_data.tanda_isi(), hc_berkas, tuple(hc_kolom), hc_baris,
                                                       sitasi.hari_ini()),
                                   halaman_cetak.nama_berkas_html(hc_berkas), "text/html", key="unduh_cetak")

    # APA: semua berkas tabel di data/ dalam satu buku kerja Excel, satu lembar per berkas plus lembar Daftar isi.
    # MENGAPA: banyak orang lebih nyaman mengolah angka di spreadsheet daripada membuka belasan CSV satu per satu.
    with st.expander(ekspor_excel.JUDUL):
        st.caption(ekspor_excel.PENGANTAR)
        daftar_excel, buku_excel = muat_ekspor_excel(paket_data.tanda_isi())
        st.caption(ekspor_excel.teks_ringkasan(daftar_excel))
        if daftar_excel:
            st.dataframe(ekspor_excel.tabel_daftar(daftar_excel), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh semua tabel (.xlsx)", buku_excel, ekspor_excel.nama_berkas_excel(),
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key="unduh_excel")

    # APA: semua berkas data plus kamus, sumber, sitasi, dan lisensi dalam satu ZIP. MENGAPA: orang yang ingin
    # mengolah ulang angkanya cukup mengunduh sekali, lalu bisa mengecek keasliannya lewat MANIFEST.csv.
    with st.expander(paket_data.JUDUL):
        st.caption(paket_data.PENGANTAR)
        isi_paket, zip_paket = muat_paket_data(paket_data.tanda_isi())
        st.caption(paket_data.teks_ringkasan(isi_paket))
        st.dataframe(pd.DataFrame(paket_data.tabel_isi(isi_paket)), hide_index=True, width="stretch")
        if isi_paket:
            st.download_button("⬇️ Unduh paket data (.zip)", zip_paket, paket_data.nama_berkas_zip(), "application/zip",
                               key="unduh_paket_data")

    # APA: glosarium yang bisa dicari. MENGAPA: banyak singkatan teknis; pembaca baru bisa langsung mencari artinya.
    with st.expander(sitasi.JUDUL):
        st.markdown(sitasi.PENGANTAR)
        gaya_sitasi = st.radio("Gaya kutipan", sitasi.GAYA, horizontal=True, key="gaya_sitasi")
        tanggal_akses = sitasi.hari_ini()
        st.code(sitasi.sitasi_proyek(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.markdown("**Sumber data asli**")
        st.dataframe(pd.DataFrame(sitasi.tabel_sumber()), hide_index=True, width="stretch",
                     column_config={"Tautan": st.column_config.LinkColumn("Tautan")})
        st.code(sitasi.sitasi_sumber(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.download_button("⬇️ Unduh semua kutipan (.bib)", sitasi.berkas_bib(tanggal_akses),
                           sitasi.nama_berkas_bib(), "application/x-bibtex", key="unduh_bib")
    with st.expander("💡 Semua tips"):
        st.caption("Tips yang sama tampil bergiliran di atas setiap tab, satu per hari.")
        st.markdown(panduan.tips_markdown(LABEL_TAB))
    with st.expander("📖 Glosarium istilah"):
        kueri_istilah = st.text_input("Cari istilah", placeholder="contoh: Foundry", key="cari_istilah")
        hasil_istilah = glosarium.cari_istilah(kueri_istilah)
        if not hasil_istilah:
            st.caption("Istilah tidak ditemukan. Coba kata lain.")
        for istilah, arti in hasil_istilah:
            st.markdown(f"**{istilah}**: {arti}")

    st.subheader("Dari berita dan dokumen ke peta")
    st.graphviz_chart("""
    digraph {
      rankdir=LR; bgcolor="transparent";
      node [shape=box, style="rounded,filled", fillcolor="#161c28", color="#fb923c", fontcolor="#e8e8e8", fontname="Helvetica"];
      edge [color="#8b93a7"];
      a [label="Sumber publik\\n(pengumuman, pengadaan,\\nmedia, parlemen)"];
      b [label="Kurasi manual\\ndata/pengguna_palantir.csv\\ndata/kontroversi.csv"];
      c [label="SEC EDGAR 10-K\\nscripts/ambil_pendapatan_sec.py"];
      d [label="src/muat_data.py\\nvalidasi skema"];
      e [label="src/analisis.py\\nkurs, kawasan, timeline,\\nringkasan"];
      f [label="app.py\\nStreamlit + Plotly"];
      a -> b -> d; c -> d; d -> e -> f;
    }
    """)
    st.markdown(
        "**Produk Palantir yang muncul di data:**\n\n"
        "| Produk | Untuk siapa | Fungsinya |\n|---|---|---|\n"
        "| **Gotham** | Intelijen, militer, polisi | Menghubungkan orang, tempat, kendaraan, dan kejadian dari banyak basis data menjadi satu graf yang bisa ditelusuri |\n"
        "| **Foundry** | Pemerintahan sipil, kesehatan, korporasi | Platform integrasi data dengan *ontology*: tabel mentah dipetakan menjadi objek bisnis (pasien, kapal, pesawat) |\n"
        "| **AIP** | Semua | Lapisan model bahasa besar di atas Gotham/Foundry, dengan batasan akses dan jejak audit |\n"
        "| **Maven Smart System** | Militer AS & NATO | Fusi sensor, citra satelit, dan intelijen untuk mengenali dan memprioritaskan target |\n"
        "| **MetaConstellation** | Militer | Mengatur satelit komersial untuk memotret area tertentu dan menganalisis hasilnya |\n"
    )
    st.markdown(
        "**Mengapa ini penting.** Palantir tidak mengumpulkan data sendiri. Ia menjual kemampuan untuk "
        "*menyatukan* data yang sebelumnya terpisah. Justru di situlah perdebatannya: data yang aman saat "
        "terpisah bisa menjadi alat pengawasan saat disatukan. Mahkamah Konstitusi Jerman memakai logika "
        "yang sama pada 2023, dan isu kedaulatan data di Eropa berangkat dari pertanyaan siapa yang memegang kuncinya."
    )
    st.caption("Kode sumber dan panduan belajar: docs/BELAJAR.md dan docs/LATIHAN.md di repositori.")
