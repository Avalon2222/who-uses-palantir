"""Fungsi analisis murni (tanpa Streamlit) supaya mudah diuji dengan pytest."""

from __future__ import annotations

import numbers

import pandas as pd

from src.muat_data import kode_mata_uang, pecah_kontroversi

# Kurs perkiraan rata-rata 2024-2026, hanya untuk membandingkan skala kontrak.
# Nilai aslinya tetap ditampilkan di tabel.
KURS_KE_USD = {"USD": 1.0, "GBP": 1.30, "EUR": 1.10, "AUD": 0.66, "CAD": 0.73}

KAWASAN = {
    "USA": "Amerika Utara", "CAN": "Amerika Utara",
    "GBR": "Eropa", "DEU": "Eropa", "FRA": "Eropa", "NLD": "Eropa", "CHE": "Eropa",
    "ESP": "Eropa", "GRC": "Eropa", "POL": "Eropa", "LTU": "Eropa", "DNK": "Eropa",
    "UKR": "Eropa", "BEL": "Eropa", "ITA": "Eropa",
    "ISR": "Timur Tengah", "ARE": "Timur Tengah",
    "JPN": "Asia-Pasifik", "KOR": "Asia-Pasifik", "AUS": "Asia-Pasifik", "NZL": "Asia-Pasifik",
}

# Status yang menandakan hubungan sedang mundur atau ditolak
STATUS_MUNDUR = {"Ditinjau ulang", "Ditolak/diblokir"}


def nilai_usd_juta(nilai: float | None, mata_uang: str) -> float | None:
    """Konversi nilai kontrak (juta) ke juta USD dengan kurs perkiraan."""
    # Simbol ("€", "US$") dari suntingan manual dulu ditolak sebagai "mata uang tidak dikenal",
    # padahal kursnya ada; pakai penormal yang sama dengan validasi data.
    mata_uang = kode_mata_uang(mata_uang)
    if nilai is None or pd.isna(nilai) or not mata_uang:
        return None
    if mata_uang not in KURS_KE_USD:
        raise ValueError(f"mata uang tidak dikenal: {mata_uang}")
    return round(float(nilai) * KURS_KE_USD[mata_uang], 1)


def lengkapi(df: pd.DataFrame) -> pd.DataFrame:
    """Tambah kolom turunan: nilai dalam USD, kawasan, jumlah kontroversi, organisasi lintas negara."""
    df = df.copy()
    df["nilai_usd_juta"] = [nilai_usd_juta(n, m) for n, m in zip(df["nilai_asli_juta"], df["mata_uang"])]
    df["kawasan"] = df["iso3"].map(KAWASAN).fillna("Lainnya")
    df.loc[df["sektor"] == "Organisasi internasional", "kawasan"] = "Organisasi internasional"
    df["jumlah_kontroversi"] = df["kontroversi"].map(lambda s: len(pecah_kontroversi(s)))
    df["masih_berjalan"] = df["status"].isin(["Aktif", "Rintisan", "Ditinjau ulang"])
    return df


def _daftar(nilai) -> list:
    """Satu teks ("Kesehatan") dibungkus jadi list; isin() menolak teks tunggal."""
    return [nilai] if isinstance(nilai, str) else list(nilai)


def saring(df: pd.DataFrame, sektor=None, status=None, kepastian=None, tahun=None) -> pd.DataFrame:
    """Filter sederhana. Argumen None berarti tidak difilter."""
    m = pd.Series(True, index=df.index)
    if sektor:
        m &= df["sektor"].isin(_daftar(sektor))
    if status:
        m &= df["status"].isin(_daftar(status))
    if kepastian:
        m &= df["kepastian"].isin(_daftar(kepastian))
    if tahun:
        # Rentang terbalik (2025, 2020) tetap dibaca 2020-2025, bukan hasil kosong.
        # Satu tahun saja (2020) dibaca sebagai rentang 2020-2020.
        rentang = (tahun, tahun) if isinstance(tahun, numbers.Real) else tuple(tahun)
        m &= df["tahun_mulai"].between(min(rentang), max(rentang))
    return df[m]


def ringkas_per_negara(df: pd.DataFrame) -> pd.DataFrame:
    """Satu baris per negara: jumlah lembaga, sektor, nilai kontrak publik, kontroversi."""
    if df.empty:
        return pd.DataFrame(columns=["iso3", "negara", "jumlah", "sektor", "nilai_usd_juta",
                                     "kontroversi", "mundur"])
    g = df.groupby("iso3")
    # Organisasi internasional menumpang iso3 negara markasnya (NATO -> BEL, Uni Eropa -> NLD).
    # Nama negara diambil dari baris lembaga biasa dulu, supaya Belanda tidak tampil sebagai
    # "Organisasi internasional (Uni Eropa)" hanya karena barisnya kebetulan lebih dulu.
    biasa = df[df["sektor"] != "Organisasi internasional"].groupby("iso3")["negara"].first()
    hasil = pd.DataFrame({
        "negara": biasa.reindex(g.size().index).fillna(g["negara"].first()),
        "jumlah": g.size(),
        # dropna: sektor kosong (NaN) bersama teks membuat sorted() melempar TypeError.
        "sektor": g["sektor"].agg(lambda s: ", ".join(sorted(set(s.dropna().astype(str))))),
        "nilai_usd_juta": g["nilai_usd_juta"].sum(min_count=1),
        "kontroversi": g["jumlah_kontroversi"].sum(),
        "mundur": g["status"].agg(lambda s: int(s.isin(STATUS_MUNDUR).sum())),
    }).reset_index()
    # Negara yang seri (jumlah dan nilai sama, atau nilai kosong) diurutkan menurut nama.
    return hasil.sort_values(["jumlah", "nilai_usd_juta", "negara"], ascending=[False, False, True],
                             kind="mergesort").reset_index(drop=True)


def aktif_pada(df: pd.DataFrame, tahun: int) -> pd.DataFrame:
    """Baris yang sudah dimulai dan belum berakhir pada `tahun`."""
    akhir = df["tahun_akhir"].astype("float")
    return df[(df["tahun_mulai"] <= tahun) & (akhir.isna() | (akhir >= tahun))]


def peta_per_tahun(df: pd.DataFrame, dari: int, sampai: int) -> pd.DataFrame:
    """Jumlah lembaga aktif per negara untuk setiap tahun (bahan peta animasi)."""
    baris = []
    # Satu baris per negara per tahun. Organisasi internasional menumpang iso3 negara markasnya
    # (Uni Eropa -> NLD), jadi grup per (iso3, negara) membuat NLD muncul dua kali di peta.
    biasa = df[df["sektor"] != "Organisasi internasional"].groupby("iso3")["negara"].first()
    # Rentang terbalik (2025, 2020) dibaca 2020-2025, sama seperti saring(); dulu peta animasinya kosong.
    dari, sampai = int(min(dari, sampai)), int(max(dari, sampai))
    for th in range(dari, sampai + 1):
        a = aktif_pada(df, th)
        nama = a.groupby("iso3")["negara"].first()
        for iso3, n in a.groupby("iso3").size().items():
            negara = biasa.get(iso3, nama[iso3])
            baris.append({"tahun": th, "iso3": iso3, "negara": negara, "jumlah": int(n)})
    return pd.DataFrame(baris, columns=["tahun", "iso3", "negara", "jumlah"])


def timeline_kumulatif(df: pd.DataFrame, sampai: int | None = None) -> pd.DataFrame:
    """Per tahun: lembaga baru, lembaga aktif, dan jumlah negara aktif.

    `sampai` default = tahun mulai paling akhir di data (tahun_akhir bisa berupa
    rencana di masa depan, misalnya kontrak yang berlaku s.d. 2028).
    """
    if df.empty:
        return pd.DataFrame(columns=["tahun", "baru", "aktif", "negara_aktif"])
    akhir = int(sampai or df["tahun_mulai"].max())
    baris = []
    for th in range(int(df["tahun_mulai"].min()), akhir + 1):
        a = aktif_pada(df, th)
        baris.append({
            "tahun": th,
            "baru": int((df["tahun_mulai"] == th).sum()),
            "aktif": len(a),
            # Sama seperti rekap(): organisasi internasional tidak menambah jumlah negara
            # (NATO menumpang iso3 Belgia meski tidak ada lembaga Belgia yang memakai Palantir).
            "negara_aktif": a.loc[a["sektor"] != "Organisasi internasional", "iso3"].nunique(),
        })
    # Kolom tetap ada walau `sampai` lebih awal dari tahun pertama (tanpa baris sama sekali).
    return pd.DataFrame(baris, columns=["tahun", "baru", "aktif", "negara_aktif"])


def ringkas_kontroversi(kon: pd.DataFrame, kolom: str) -> pd.DataFrame:
    """Hitung kontroversi per `kolom` (jenis/hasil/negara) beserta rata-rata dampak.

    Nilai `kolom` yang kosong dihitung sebagai "Tidak diketahui"; groupby biasa membuangnya
    sehingga total jumlah lebih kecil dari banyaknya kontroversi.
    """
    kon = kon.assign(**{kolom: kon[kolom].astype(object).where(kon[kolom].notna(), "Tidak diketahui")})
    return (kon.groupby(kolom)
               .agg(jumlah=("id", "count"), dampak_rata=("dampak", "mean"))
               .reset_index()
               .sort_values(["jumlah", "dampak_rata"], ascending=False)
               .reset_index(drop=True))


def kontroversi_per_tahun(kon: pd.DataFrame) -> pd.DataFrame:
    """Tabel tahun x jenis kontroversi (bahan stacked bar). Jenis kosong -> "Tidak diketahui"."""
    kon = kon.assign(jenis=kon["jenis"].astype(object).where(kon["jenis"].notna(), "Tidak diketahui"))
    return kon.groupby(["tahun", "jenis"]).size().reset_index(name="jumlah")


def kontroversi_untuk(pengguna_row: pd.Series, kon: pd.DataFrame) -> pd.DataFrame:
    ids = pecah_kontroversi(pengguna_row.get("kontroversi"))
    return kon[kon["id"].isin(ids)]


def _produk(teks) -> set[str]:
    return {p.strip().lower() for p in str(teks or "").split(",") if p.strip()}


def lembaga_serupa(df: pd.DataFrame, baris: pd.Series, n: int = 3) -> pd.DataFrame:
    """Lembaga lain yang paling mirip dengan `baris`: sektor sama (+2) dan tiap produk yang sama (+1).

    Lembaga itu sendiri tidak ikut; skor nol dibuang. Seri skor diurutkan dari yang mulai lebih dulu.
    """
    produk = _produk(baris.get("produk"))
    lain = df[df["id"] != baris["id"]].copy()
    lain["skor"] = ((lain["sektor"] == baris["sektor"]).astype(int) * 2
                    + lain["produk"].map(lambda p: len(produk & _produk(p))))
    lain = lain[lain["skor"] > 0]
    return lain.sort_values(["skor", "tahun_mulai"], ascending=[False, True], kind="mergesort").head(n).reset_index(drop=True)


def durasi_hubungan(df: pd.DataFrame, tahun_kini: int, n: int | None = 10) -> pd.DataFrame:
    """Berapa tahun tiap lembaga memakai Palantir: sampai tahun_akhir, atau sampai `tahun_kini` kalau masih berjalan.

    Diurutkan dari yang paling lama; seri diurutkan dari yang mulai lebih dulu.
    """
    akhir = df["tahun_akhir"].astype("float").fillna(tahun_kini).clip(upper=tahun_kini)
    hasil = df.assign(lama_tahun=(akhir - df["tahun_mulai"]).clip(lower=0).astype(int))
    hasil = hasil.sort_values(["lama_tahun", "tahun_mulai"], ascending=[False, True], kind="mergesort")
    return (hasil if n is None else hasil.head(n)).reset_index(drop=True)


def pangsa_pendapatan(pend: pd.DataFrame, jenis: str) -> pd.DataFrame:
    """Pivot tahun x kategori (juta USD) plus kolom persen.

    Untuk wilayah, Prancis (hanya dilaporkan terpisah 2019-2021) digabung ke
    'Negara lain' supaya kategorinya konsisten di semua tahun.
    """
    d = pend[pend["jenis"] == jenis].copy()
    if jenis == "wilayah":
        d["kategori"] = d["kategori"].replace({"Prancis": "Negara lain"})
    p = d.pivot_table(index="tahun", columns="kategori", values="nilai_juta_usd", aggfunc="sum").fillna(0)
    total = p.sum(axis=1)
    pembagi = total.where(total != 0)  # tahun dengan total 0 -> persen NaN, bukan inf/NaN acak
    for kol in list(p.columns):
        p[f"{kol} (%)"] = (p[kol] / pembagi * 100).round(1)
    p["Total"] = total.round(1)
    return p.reset_index()


def cagr(awal: float, akhir: float, tahun: int) -> float:
    """Compound annual growth rate dalam persen."""
    # NaN lolos dari perbandingan <= 0 dan diam-diam menghasilkan NaN; tolak dengan jelas.
    if pd.isna(awal) or pd.isna(akhir) or pd.isna(tahun):
        raise ValueError("awal, akhir, dan tahun tidak boleh kosong")
    if awal <= 0 or tahun <= 0:
        raise ValueError("awal dan tahun harus positif")
    if akhir < 0:
        # Akar pecahan dari rasio negatif menghasilkan bilangan kompleks, bukan persen.
        raise ValueError("akhir tidak boleh negatif")
    return round(((akhir / awal) ** (1 / tahun) - 1) * 100, 1)


def rekap(df: pd.DataFrame, kon: pd.DataFrame) -> dict:
    """Angka utama untuk kartu KPI."""
    negara = df.loc[df["sektor"] != "Organisasi internasional", "iso3"].nunique()
    return {
        "lembaga": len(df),
        "negara": int(negara),
        "organisasi_internasional": int((df["sektor"] == "Organisasi internasional").sum()),
        "kontroversi": len(kon),
        # sum() biasa sudah 0 kalau semua nilai kosong; `NaN or 0` tetap NaN karena NaN itu truthy.
        "nilai_publik_usd_juta": float(df["nilai_usd_juta"].sum()),
        "mundur": int(df["status"].isin(STATUS_MUNDUR).sum()),
        "pemerintah": int((df["sektor"] != "Korporasi").sum()),
    }


def produk_per_sektor(df: pd.DataFrame) -> pd.DataFrame:
    """Berapa lembaga yang memakai tiap produk Palantir (Gotham, Foundry, AIP, ...), dipecah per sektor.

    Satu lembaga bisa memakai beberapa produk, jadi dihitung sekali untuk tiap produknya. Ejaan produk
    disatukan tanpa peduli huruf besar-kecil; nama yang ditampilkan memakai ejaan yang paling sering muncul.
    """
    kolom = ["produk", "sektor", "lembaga"]
    baris = []
    ejaan: dict[str, list[str]] = {}
    for _, r in df.iterrows():
        teks = r.get("produk")
        teks = str(teks) if pd.notna(teks) else ""
        for p in sorted({p.strip() for p in teks.split(",") if p.strip()}):
            kunci = p.lower()
            ejaan.setdefault(kunci, []).append(p)
            baris.append({"kunci": kunci, "sektor": r["sektor"]})
    if not baris:
        return pd.DataFrame(columns=kolom)
    # Ejaan terbanyak; seri dipilih menurut urutan abjad supaya hasilnya stabil.
    nama = {k: sorted(set(v), key=lambda e: (-v.count(e), e))[0] for k, v in ejaan.items()}
    hasil = pd.DataFrame(baris).groupby(["kunci", "sektor"]).size().reset_index(name="lembaga")
    hasil["produk"] = hasil["kunci"].map(nama)
    total = hasil.groupby("produk")["lembaga"].transform("sum")
    hasil = hasil.assign(_total=total).sort_values(["_total", "produk", "lembaga", "sektor"],
                                                   ascending=[False, True, False, True], kind="mergesort")
    return hasil[kolom].reset_index(drop=True)


def pertumbuhan_tahunan(pend: pd.DataFrame, jenis: str = "segmen") -> pd.DataFrame:
    """Pertumbuhan pendapatan tiap kategori dibanding tahun sebelumnya (persen), dalam bentuk panjang.

    Hanya tahun yang tepat berurutan yang dibandingkan; kategori yang tahun lalunya 0 atau kosong tidak
    punya angka pertumbuhan (NaN), bukan tak hingga.
    """
    kolom = ["tahun", "kategori", "nilai_juta_usd", "tumbuh_persen"]
    d = pend[pend["jenis"] == jenis]
    if d.empty:
        return pd.DataFrame(columns=kolom)
    if jenis == "wilayah":
        d = d.assign(kategori=d["kategori"].replace({"Prancis": "Negara lain"}))
    p = d.pivot_table(index="tahun", columns="kategori", values="nilai_juta_usd", aggfunc="sum")
    p = p.reindex(range(int(p.index.min()), int(p.index.max()) + 1))
    lalu = p.shift(1)
    tumbuh = (p / lalu.where(lalu > 0) - 1) * 100
    panjang = p.rename_axis("tahun").reset_index().melt("tahun", var_name="kategori", value_name="nilai_juta_usd")
    panjang["tumbuh_persen"] = tumbuh.rename_axis("tahun").reset_index().melt("tahun", var_name="k", value_name="t")["t"].values
    return panjang.dropna(subset=["nilai_juta_usd"]).reset_index(drop=True)[kolom]


def sektor_per_kawasan(df: pd.DataFrame) -> pd.DataFrame:
    """Tabel silang kawasan x sektor (jumlah lembaga). Baris dan kolom diurutkan dari total terbesar,
    seri menurut abjad, supaya pola "Eropa = kesehatan & polisi, Amerika = militer" langsung terlihat."""
    if df.empty:
        return pd.DataFrame()
    t = pd.crosstab(df["kawasan"].fillna("Lainnya"), df["sektor"].fillna("Tidak diketahui"))
    baris = sorted(t.index, key=lambda k: (-t.loc[k].sum(), k))
    kolom = sorted(t.columns, key=lambda k: (-t[k].sum(), k))
    return t.loc[baris, kolom].rename_axis(index="kawasan", columns="sektor")
