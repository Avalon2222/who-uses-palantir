# 🔮 Who Uses Palantir

[![tests](https://github.com/Avalon2222/who-uses-palantir/actions/workflows/tests.yml/badge.svg)](https://github.com/Avalon2222/who-uses-palantir/actions/workflows/tests.yml) [![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://who-uses-palantir.streamlit.app)

> Peta dunia **48 lembaga dan kontrak Palantir** di 19 negara dan 3 organisasi internasional: militer, intelijen,
> polisi, imigrasi, rumah sakit, sampai korporasi. Setiap baris punya sumber, status, nilai kontrak bila diumumkan,
> dan kontroversi yang mengikutinya, ditambah data pendapatan Palantir 2019–2025 langsung dari laporan 10-K SEC.
> Python, pandas, Plotly, Streamlit.

## 🇬🇧 In English

**The seeing stone has customers.** A sourced world map of who buys Palantir: armies, spy agencies, police forces, immigration enforcement, health systems and a few big corporations. Every entry links to its source, says whether it was officially announced or only reported by the press, and connects to the controversies it triggered, from a German constitutional court ruling to London's mayor blocking a police contract.

- **Map** 48 deployments across 19 countries plus NATO, Europol and the UN World Food Programme.
- **Track** how adoption spread from 2005 to 2026, and the 2026 European pullback over data sovereignty.
- **Rank** 26 controversies by type and consequence (criticism, investigation, court ruling, cancelled contract).
- **Follow the money** with segment and regional revenue parsed straight from Palantir's SEC 10-K filings.

**Built with:** Python, pandas, Plotly, Streamlit, lxml  
**Data:** hand-curated public sources (official announcements, procurement records, investigative journalism) + SEC EDGAR  
**Engineering:** validated dataset schema, an EDGAR table parser, and a pytest suite with CI on GitHub Actions

*The rest of this README is in Indonesian.*

**🚀 Coba langsung di browser:** [who-uses-palantir.streamlit.app](https://who-uses-palantir.streamlit.app)

![World map](docs/screenshots/01_peta.png)

> ℹ️ **Disclaimer.** Seluruh data dirangkum dari **sumber publik** yang ditautkan di setiap baris. Daftar ini tidak
> lengkap, karena banyak kontrak intelijen dan militer bersifat rahasia. Kolom `kepastian` membedakan yang diumumkan
> resmi dari yang hanya dilaporkan media. Skor dampak menggambarkan konsekuensi sebuah kontroversi, bukan menilai
> siapa yang benar. Proyek edukatif dan portofolio pribadi, tidak berafiliasi dengan Palantir atau instansi mana pun.

## Latar belakang

Palantir jarang terlihat, tetapi ada di mana-mana: di balik dashboard pandemi NHS, sistem deportasi ICE, targeting
di Ukraina, sampai analisis data polisi Jerman. Perusahaan ini tidak mengumpulkan data sendiri. Yang dijualnya adalah
kemampuan **menyatukan** data yang sebelumnya terpisah, dan justru di situlah perdebatannya: data yang aman saat
terpisah bisa menjadi alat pengawasan saat disatukan.

Pertanyaannya sederhana: **siapa saja yang sebenarnya memakai Palantir, sejak kapan, dan apa yang terjadi
sesudahnya?** Jawabannya tersebar di ratusan siaran pers, dokumen pengadaan, jawaban parlemen, dan investigasi
jurnalis dalam enam bahasa. Proyek ini mengumpulkannya ke dalam satu dataset yang bisa diperiksa ulang, lalu
memetakannya.

## 🚀 Mulai dari sini

**Lembaga mana saja di dunia yang memakai Palantir?** Buka aplikasinya, lalu coba tiga langkah ini:

1. **🌍 World map**: Lihat sebaran pelanggan Palantir, lalu warnai titiknya menurut sektor atau status.
2. **🏛️ Who's who**: Cari satu lembaga untuk melihat produk yang dipakai beserta sumbernya.
3. **⚠️ Controversies**: Baca kontroversi yang pernah muncul, urutkan dari yang terbaru atau yang paling berdampak.

Langkah yang sama juga tampil di aplikasi, di expander **🚀 Mulai dari sini** di atas deretan tab.

## Fitur

| Tab | Isi |
|---|---|
| 🌍 World map | Choropleth jumlah lembaga per negara + titik setiap lembaga di kotanya (warna menurut sektor atau status, bentuk menurut kepastian sumber), tabel negara, dan catatan khusus Indonesia & ASEAN |
| 🏛️ Who's who | Sunburst sektor → negara → lembaga, status hubungan per sektor, dan pencarian satu lembaga lengkap dengan nilai kontrak, sumber, dan kontroversinya |
| ⏳ Timeline | Kapan setiap lembaga mulai, jumlah lembaga aktif per tahun, dan **peta animasi** penyebaran 2005–2026 |
| ⚠️ Controversies | 26 kontroversi menurut jenis, tahun, dan hasil akhirnya, dengan skor dampak 1–3 dan tautan sumber |
| 💰 Follow the revenue | Pendapatan pemerintah vs komersial dan porsi Amerika Serikat / Inggris / negara lain 2019–2025 dari 10-K SEC |
| 📋 Data & sources | Tiga tabel yang bisa diunduh, metodologi, kurs, dan keterbatasan |
| 🧭 How it works | Alur data dan penjelasan produk Palantir (Gotham, Foundry, AIP, Maven, MetaConstellation) |
| 🎓 Learning mode | Toggle di sidebar: penjelasan kode, rumus, dan jebakan yang ditemukan saat membangun aplikasi |

![Who's who](docs/screenshots/02_siapa.png)
![Controversies](docs/screenshots/04_kontroversi.png)
![Follow the revenue](docs/screenshots/05_pendapatan.png)

## Cara menjalankan

```bash
git clone https://github.com/Avalon2222/who-uses-palantir.git
cd who-uses-palantir
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Jalankan pengujian dengan `python -m pytest tests/ -v` (28 tes, tanpa internet).

Memperbarui data pendapatan setelah Palantir menerbitkan 10-K baru (biasanya Februari):

```bash
python scripts/ambil_pendapatan_sec.py
```

Tambahkan dulu nomor akses 10-K terbaru ke daftar `LAPORAN` di skrip tersebut, dan ganti alamat email contoh di
`User-Agent` dengan email kamu (SEC menolak permintaan tanpa kontak).

## Cara kerja (ringkas)

```mermaid
flowchart LR
    S[Sumber publik<br/>pengumuman · pengadaan · parlemen · media] --> K[Kurasi manual<br/>pengguna_palantir.csv<br/>kontroversi.csv]
    E[SEC EDGAR<br/>10-K FY2021 · FY2023 · FY2025] --> X[scripts/ambil_pendapatan_sec.py<br/>src/sec.py]
    X --> P[pendapatan_palantir.csv]
    K --> M[src/muat_data.py<br/>validasi skema]
    P --> M
    M --> A[src/analisis.py<br/>kurs · kawasan · timeline · ringkasan]
    A --> U[app.py<br/>7 tab, Plotly]
```

| Modul | Yang dilakukan |
|---|---|
| `data/*.csv` | Dataset kurasi: satu baris per lembaga (20 kolom: sektor, produk, tahun, status, nilai, koordinat, kepastian, sumber, id kontroversi) dan satu baris per kontroversi |
| `src/muat_data.py` | Membaca CSV dengan tipe yang benar (`Int64` untuk tahun yang boleh kosong) dan `validasi()` yang memeriksa sektor, status, URL https, ISO-3, koordinat, mata uang, urutan tahun, dan tautan ke kontroversi |
| `src/sec.py` | Parser tabel 10-K: merapikan sel yang terpecah dan terduplikasi, membedakan tabel pendapatan dari tabel laba kontribusi, melewati kolom persen |
| `src/analisis.py` | Konversi kurs, kawasan, filter, ringkasan per negara, "aktif pada tahun X", timeline, peta per tahun, ringkasan kontroversi, pangsa pendapatan, CAGR |
| `app.py` | Sidebar (sektor, status, kepastian, tahun, learning mode) → tujuh tab |

Definisi yang dipakai:

- **Status**: *Aktif*, *Rintisan* (letter of intent, pilot, atau belum beroperasi), *Ditinjau ulang* (berjalan tetapi
  dievaluasi atau dijadwalkan diganti), *Ditolak/diblokir*, *Berakhir*, *Status tidak jelas*.
- **Kepastian**: *Resmi* = diumumkan pemerintah/Palantir atau tercatat di dokumen pengadaan; *Laporan media* =
  berasal dari liputan jurnalis.
- **Dampak kontroversi**: 1 = kritik dan liputan, 2 = investigasi besar atau kampanye publik, 3 = putusan pengadilan,
  kontrak dihentikan, atau diblokir.
- **Nilai kontrak** sering berupa plafon, bukan belanja nyata; dikonversi ke USD dengan kurs perkiraan tetap.

## Data

| Data | Sumber | Keterangan |
|---|---|---|
| Lembaga pengguna | Kurasi dari 55 tautan sumber publik (49 media dan lembaga) | `data/pengguna_palantir.csv`: 48 baris, 17 resmi + 31 laporan media, kurasi November 2026 |
| Kontroversi | Kurasi dari liputan, putusan, dan dokumen parlemen | `data/kontroversi.csv`: 26 baris, 2016–2026 |
| Pendapatan Palantir | [SEC EDGAR](https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001321655&type=10-K), 10-K FY2021/FY2023/FY2025 | `data/pendapatan_palantir.csv`: segmen & wilayah 2019–2025, juta USD |

Rincian, aturan kurasi, dan keterbatasan ada di [`data/SUMBER_DATA.md`](data/SUMBER_DATA.md).

## Yang ditemukan (snapshot November 2026)

- **Semua lembaga yang sedang mundur ada di Eropa.** Tujuh lembaga berstatus *ditinjau ulang* atau *ditolak*:
  NHS England, Met Police London, Bundeswehr, DGSI Prancis, Kementerian Pertahanan Belanda, militer Swiss, dan
  intelijen militer Spanyol. Alasannya hampir selalu sama: **kedaulatan data**, yaitu siapa yang bisa mengakses data
  polisi dan militer bila vendornya perusahaan Amerika.
- **Sementara itu Amerika makin dalam.** Plafon kontrak baru 2024–2026 di AS saja (Army $10 miliar, Maven $1,3 miliar,
  DHS $1 miliar, Navy $448 juta, USDA $300 juta) melampaui seluruh kontrak publik negara lain digabung.
- **Laporan keuangan mengonfirmasi polanya.** Porsi Amerika Serikat di pendapatan Palantir naik dari 40% (2019)
  menjadi **74% (2025)**; porsi negara selain AS dan Inggris turun dari 44% ke 16%. Inggris stabil di 10–16%,
  pasar terbesar kedua, sesuai banyaknya kontrak Inggris di peta (NHS, MoD, polisi, regulator keuangan).
- **Pemerintah tetap separuh bisnisnya.** Segmen pemerintah 54% dari pendapatan 2025 ($2,4 miliar); total pendapatan
  tumbuh rata-rata 35% per tahun sejak 2019.
- **Kontroversinya berbeda per kawasan.** AS: imigrasi, deportasi, dan data pajak. Inggris: pengadaan tanpa tender
  dan data pasien. Eropa daratan: konstitusi dan kedaulatan. Dua kontroversi berujung putusan pengadilan
  (gugatan DCGS-A 2016 yang dimenangkan Palantir, dan Mahkamah Konstitusi Jerman 2023).
- **Indonesia dan ASEAN: tidak ditemukan kontrak publik.** Pelanggan Asia yang terdokumentasi adalah korporasi Jepang
  dan Korea Selatan, serta militer dan intelijen Australia dan Selandia Baru.

## Struktur repo

```
who-uses-palantir/
├── app.py                        # UI Streamlit (sidebar, 7 tab, peta, grafik)
├── src/
│   ├── muat_data.py              # baca CSV + validasi skema
│   ├── analisis.py               # kurs, kawasan, timeline, ringkasan, pangsa pendapatan
│   └── sec.py                    # parser tabel 10-K SEC EDGAR
├── scripts/
│   ├── ambil_pendapatan_sec.py   # bangun ulang data/pendapatan_palantir.csv
│   └── tangkap_layar.py          # screenshot untuk README (Playwright)
├── data/                         # pengguna_palantir.csv, kontroversi.csv, pendapatan_palantir.csv, SUMBER_DATA.md
├── docs/                         # BELAJAR.md, LATIHAN.md, screenshots/
├── tests/                        # pytest: data, analisis, parser SEC
└── requirements.txt
```

## Belajar dari proyek ini

- [`docs/BELAJAR.md`](docs/BELAJAR.md): cara merancang dataset kurasi yang bisa diperiksa ulang, validasi skema,
  membaca tabel 10-K, peta dua lapis Plotly, dan logika "aktif pada tahun X".
- [`docs/LATIHAN.md`](docs/LATIHAN.md): delapan latihan bertingkat, dari menambah lembaga baru sampai mengambil
  kontrak otomatis dari USAspending dan membandingkannya dengan data kurasi.

## Rencana berikutnya

- Menarik kontrak federal AS otomatis dari USAspending.gov dan kontrak Inggris dari Contracts Finder, lalu mencocokkan
  dengan dataset kurasi.
- Riwayat perubahan per lembaga (kapan diperpanjang, kapan ditinjau), bukan hanya status terakhir.
- Versi bahasa Inggris untuk ringkasan setiap lembaga.

## 📒 Kamus data

Setiap kolom di berkas CSV dan JSON folder `data/` dirangkum otomatis: jenis (angka bulat, angka desimal, tanggal,
boolean, kategori, atau teks), jumlah baris terisi, nilai unik, nilai terkecil dan terbesar, serta beberapa contoh.
Bagian **📒 Kamus data** di tab penjelasan menampilkannya per berkas dan bisa diunduh sebagai Markdown; salinan
yang sudah dibuat tersimpan di [`docs/KAMUS_DATA.md`](docs/KAMUS_DATA.md). Jenisnya ditebak dari isinya, jadi
kolom berisi `ya/tidak` tercatat sebagai boolean dan kolom tanggal berformat ISO 8601 tercatat sebagai tanggal.

Setelah data berubah, perbarui kamusnya:

```bash
python -m src.kamus_data          # tulis ulang docs/KAMUS_DATA.md
python -m src.kamus_data --cek    # pastikan berkas dan kolomnya masih sama (keluar 1 kalau beda)
```

## 📐 Sebaran & pencilan

Di tab penjelasan ada ekspander **📐 Sebaran & pencilan**. Pilih satu berkas data dan satu kolom angka; ringkasannya
memakai minimum, kuartil 1, median, kuartil 3, dan maksimum, yang tidak mudah tergeser satu nilai ekstrem seperti
rata-rata. Baris yang nilainya di bawah `Q1 - k × IQR` atau di atas `Q3 + k × IQR` (aturan Tukey, `k` = 1,5 untuk
pencilan umum atau 3 untuk pencilan ekstrem) ditandai sebagai pencilan, diurutkan dari yang paling jauh dari median,
dan bisa diunduh sebagai CSV untuk dicek satu per satu. Histogramnya menandai median dan kedua pagar.

Dari terminal:

```bash
python -m src.sebaran                                   # berkas dan kolom contoh
python -m src.sebaran data/pengguna_palantir.csv nilai_asli_juta   # kolom lain di berkas mana pun
python -m src.sebaran data/pengguna_palantir.csv nilai_asli_juta --pengali 3
```

Semua logikanya murni di `src/sebaran.py` dan diuji di `tests/test_sebaran.py`. Kuartil dihitung dengan interpolasi
linear seperti bawaan pandas, nilai yang tepat di pagar tidak dihitung sebagai pencilan, dan sel yang kosong atau bukan
angka tidak ikut dihitung tetapi jumlahnya selalu disebut di ringkasan. Pencilan bukan berarti salah: bisa salah ketik,
kejadian luar biasa, atau memang begitu datanya.

## 🧮 Tabel silang

Di tab penjelasan ada ekspander **🧮 Tabel silang**. Pilih satu berkas data lalu dua kolom kategori, satu untuk baris
dan satu untuk kolom; tiap sel berisi jumlah baris, total, atau rata-rata satu kolom angka untuk pasangan kategori itu.
Kolom tanggal ikut ditawarkan sebagai sumbu tahun. Paling banyak 6, 12, atau 25 kategori per sumbu yang dipertahankan;
sisanya dilipat menjadi satu baris atau kolom "lainnya" supaya jumlah di tepi tabel tetap utuh. Angkanya bisa dibaca
sebagai persen dari total, per baris, atau per kolom, digambar sebagai peta panas, dan diunduh sebagai CSV.

Dari terminal:

```bash
python -m src.tabel_silang                      # berkas contoh dengan pasangan kolom contoh
python -m src.tabel_silang data/pengguna_palantir.csv sektor status  # jumlah baris per pasangan kategori
python -m src.tabel_silang data/pengguna_palantir.csv sektor status total nilai_asli_juta
python -m src.tabel_silang data/pengguna_palantir.csv sektor status --persen baris
```

Semua logikanya murni di `src/tabel_silang.py` dan diuji di `tests/test_tabel_silang.py`. Sumbu kategori memakai
aturan yang sama dengan 🏆 Klasemen, ditambah kolom angka bulat dengan sedikit nilai berbeda (tahun, kuartal). Sumbu
angka diurutkan menaik dan yang dilipat adalah nilai-nilai paling awal; sumbu lain diurutkan dari jumlah terbesar.
Baris yang salah satu kategorinya kosong tidak dihitung, tetapi jumlahnya selalu disebut di ringkasan.

## 🎛️ Saring tabel per kolom

Di tab penjelasan ada ekspander **🎛️ Saring tabel per kolom**. Pilih satu berkas data lalu kolom yang ingin disaring:
kolom angka disaring dengan penggeser rentang, kolom kategori dengan daftar nilai, dan kolom teks dengan potongan kata.
Semua syarat berlaku sekaligus, jumlah baris yang lolos selalu dilaporkan (juga kalau nol), dan hasilnya bisa diunduh
sebagai CSV lengkap walau layar hanya menampilkan 200 baris pertama.

Dari terminal, syarat ditulis sebagai teks pendek: `kolom=a..b` (rentang angka), `kolom=a|b` (salah satu nilai), dan
`kolom~kata` (mengandung potongan teks):

```bash
python -m src.penyaring                             # berkas contoh dengan syarat contoh
python -m src.penyaring data/pengguna_palantir.csv  # tanpa syarat: jenis dan isi tiap kolom
python -m src.penyaring data/pengguna_palantir.csv "sektor=Militer & pertahanan" "status=Aktif"
```

Semua logikanya murni di `src/penyaring.py` dan diuji di `tests/test_penyaring.py`. Jenis kolom dikenali dari isinya
(angka kalau 80 % selnya terbaca sebagai angka, kategori kalau nilai berbedanya 30 atau kurang, selebihnya teks), sel
kosong tidak pernah lolos syarat, dan pencocokan teks tidak peka huruf besar maupun aksen, sama seperti pencarian
global.

## ⚖️ Konsentrasi

Di tab penjelasan ada ekspander **⚖️ Konsentrasi**. Klasemen menunjukkan siapa yang terbesar, bagian ini menjawab
seberapa besar kendalinya: berapa kategori yang cukup untuk mencapai 80 % dari total (targetnya bisa diganti 50 atau 90 %),
lengkap dengan diagram Pareto dan unduh CSV. Sebarannya dirangkum dengan indeks Herfindahl-Hirschman (HHI), yaitu jumlah
kuadrat pangsa, dari mendekati 0 (tersebar) sampai 10.000 (semuanya milik satu kategori).

Dari terminal:

```bash
python -m src.konsentrasi                                # berkas dan ukuran bawaan
python -m src.konsentrasi data/kontroversi.csv negara   # menurut jumlah baris
python -m src.konsentrasi data/kontroversi.csv --target 50
```

Semua logikanya murni di `src/konsentrasi.py` dan diuji di `tests/test_konsentrasi.py`. Sebutan "tersebar" (di bawah
1.000), "cukup terpusat", dan "terpusat" (1.800 ke atas) mengikuti patokan pedoman merger Amerika Serikat edisi 2023,
jadi untuk data selain pasar anggap sebagai gambaran kasar. Angkanya hanya menggambarkan isi berkas data di repo ini:
kategori yang tidak tercatat tentu tidak ikut terhitung.

## 🏆 Klasemen

Di tab penjelasan ada ekspander **🏆 Klasemen**. Pilih satu berkas data, kolom kategorinya (misalnya negara atau
provinsi), dan ukurannya: total, rata-rata, atau maksimum satu kolom angka, atau sekadar jumlah baris. Kategori lalu
diurutkan dari yang terbesar (atau terkecil) dalam grafik batang dan tabel, lengkap dengan pangsanya terhadap total;
kategori di luar daftar dilipat menjadi satu baris supaya totalnya tetap utuh.
Bawaannya `negara` menurut jumlah baris pada `pengguna_palantir.csv`, sepuluh teratas; `nilai_asli_juta` memuat beberapa
mata uang, jadi totalnya tidak dijadikan bawaan.

Dari terminal:

```bash
python -m src.klasemen                       # berkas contoh, kategori dan ukuran bawaan, 10 teratas
python -m src.klasemen data/pengguna_palantir.csv negara "jumlah baris" - 5 terbawah
```

Semua logikanya murni di `src/klasemen.py` dan diuji di `tests/test_klasemen.py`. Kolom kategori dikenali dari isinya
(teks dengan 2–500 nilai berbeda; tautan, pengenal, dan keterangan panjang dilewati), peringkat memakai aturan
kompetisi (nilai sama berbagi posisi dan posisi berikutnya dilompati), dan baris tanpa kategori dihitung lalu
dilaporkan, bukan dibuang diam-diam.

## 📈 Tren per periode

Di tab penjelasan ada ekspander **📈 Tren per periode**. Membandingkan dua periode bisa menyesatkan kalau salah satunya
kebetulan ekstrem, jadi bagian ini menampilkan seluruh perjalanannya: total, rata-rata, atau jumlah baris untuk setiap
tahun, bulan, minggu, hari, atau jam, lengkap dengan rata-rata bergerak dan unduh CSV. Datanya bisa dipersempit ke satu
kelompok saja. Bawaannya total `nilai_juta_usd` per tahun pada `pendapatan_palantir.csv`.

Dari terminal:

```bash
python -m src.tren_periode                     # berkas dan ukuran bawaan
python -m src.tren_periode data/pendapatan_palantir.csv tahun --ukuran "jumlah baris" --jendela 5
python -m src.tren_periode data/pendapatan_palantir.csv --hanya "kategori=Pemerintah"
```

Semua logikanya murni di `src/tren_periode.py` dan diuji di `tests/test_tren_periode.py`. Periode tanpa baris tetap
ditampilkan: nilainya 0 untuk total dan jumlah baris, kosong untuk rata-rata. Kalau data periode terakhir belum sampai
ujung periodenya, periode itu digambar pucat dan tidak ikut dibandingkan, supaya tahun yang baru berjalan tidak terbaca
sebagai penurunan. Untuk kolom yang hanya berisi tahun, penuh tidaknya tahun terakhir tidak bisa diketahui dari datanya.
Pendapatan Palantir tercatat dua kali di berkasnya, per segmen dan per wilayah, jadi bawaannya hanya menghitung
rincian segmen supaya totalnya tidak dobel.

## 📆 Bandingkan dua periode

Di tab penjelasan ada ekspander **📆 Bandingkan dua periode**. Pilih satu berkas data, kolom waktunya, dan satuan
periode (tahun, bulan, minggu, hari, atau jam), lalu dua periode ditampilkan berdampingan: jumlah baris serta total
dan rata-rata tiap kolom angka, dengan selisih dan persentase perubahannya. Bawaannya dua periode terakhir yang ada
datanya, misalnya `2024` dan `2025` pada `pendapatan_palantir.csv`. Berkas itu mencatat pendapatan yang sama per segmen
dan per wilayah, jadi hanya satu rincian yang dihitung (bawaannya segmen).

Dari terminal:

```bash
python -m src.dua_periode                      # berkas contoh, dua periode terakhir
python -m src.dua_periode data/pendapatan_palantir.csv tahun tahun 2024 2025
```

Semua logikanya murni di `src/dua_periode.py` dan diuji di `tests/test_dua_periode.py`. Kolom waktu dikenali dari
isinya (tanggal ISO, tahun, atau stempel waktu Unix), kolom pengenal seperti id, kode, IMO, dan MMSI serta koordinat
sengaja tidak dijumlahkan, dan periode yang kosong tidak ditawarkan supaya perbandingannya selalu punya isi.

## 🔍 Cari di semua data

Pertanyaan yang paling sering muncul saat membuka folder `data/` adalah "kata ini ada di berkas mana?". Bagian
**🔍 Cari di semua data** di tab penjelasan menjawabnya dengan satu kotak: ketik kata atau angka (minimal 2
karakter), lalu semua berkas CSV dan JSON di `data/` diperiksa sekaligus tanpa peka huruf besar maupun aksen.
Hasilnya berupa tabel berkas yang cocok (jumlah baris cocok, total baris, kolom tempat kata itu muncul) dan
beberapa contoh baris dengan kata kuncinya ditebalkan.

Logikanya ada di `src/pencarian.py` dan bisa dipakai langsung dari Python:

```python
from src import pencarian

for cocokan in pencarian.cari_di_data("Palantir"):
    print(cocokan.berkas, cocokan.baris_cocok, cocokan.nama_kolom)
```

## 🔄 Apa yang berubah sejak cuplikan terakhir

Berkas di `data/` bisa berubah tanpa terasa, apalagi yang diperbarui otomatis. `data/cuplikan_data.json`
menyimpan cuplikan setiap berkas data pada satu titik waktu: jumlah baris, daftar kolom, ukuran, dan sidik
SHA-256 isinya. Bagian **🔄 Apa yang berubah sejak cuplikan terakhir** di tab penjelasan membandingkan data
yang sedang dipakai aplikasi dengan cuplikan itu, lalu menandai berkas yang baru, hilang, bertambah atau
berkurang baris, dan kolom yang berubah.

Setelah data baru diperiksa, perbarui cuplikannya:

```bash
python -m src.cuplikan          # tulis cuplikan baru
python -m src.cuplikan --cek    # hanya tampilkan perbedaan (keluar 1 kalau ada yang berubah)
```

## 🖨️ Halaman cetak

Mencetak aplikasinya langsung dari peramban ikut membawa menu dan tombol. Bagian **🖨️ Halaman cetak** menyusun satu
berkas data menjadi halaman A4 yang bersih: ringkasan setiap kolom, tabel dengan judul kolom yang berulang di setiap
lembar, dan sumber datanya. Kolom dan jumlah barisnya bisa dipilih, dan kertasnya otomatis mendatar untuk tabel lebar.
Unduh berkas `.html`-nya, buka di peramban, lalu cetak atau simpan sebagai PDF.

Dari terminal:

```bash
python -m src.halaman_cetak data/pendapatan_palantir.csv
python -m src.halaman_cetak data/pendapatan_palantir.csv --kolom "tahun,kategori,nilai_juta_usd" --baris 50 --keluar cetak.html
```

Kalau hanya sebagian baris atau kolom yang dicetak, halamannya menyebutkan berapa dari keseluruhannya. Logikanya ada di
`src/halaman_cetak.py` dan diuji di `tests/test_halaman_cetak.py`.

## 📗 Ekspor ke Excel

Lebih nyaman mengolah angka di spreadsheet? Bagian **📗 Ekspor ke Excel** di aplikasi menyediakan satu buku kerja
`.xlsx` berisi semua berkas tabel di `data/`: lembar **Daftar isi** di depan (nama lembar, berkas asal, jumlah baris
dan kolom, lengkap dengan tautan ke tiap lembar), lalu satu lembar per berkas dengan baris judul yang dibekukan dan
lebar kolom yang disesuaikan. Isi JSON bersarang ditulis sebagai teks, dan tabel yang melebihi batas baris Excel
dipotong dengan catatan di daftar isi. Isi yang sama selalu menghasilkan berkas yang sama persis.

Buku kerja yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.ekspor_excel                       # tulis who-uses-palantir-semua-tabel.xlsx
python -m src.ekspor_excel --cek who-uses-palantir-semua-tabel.xlsx   # cocokkan isi lembar dengan data/ saat ini
```

## 📦 Paket data lengkap

Ingin mengolah ulang angkanya sendiri? Bagian **📦 Paket data lengkap** di aplikasi menyediakan satu ZIP berisi
semua berkas di `data/`, ditambah `docs/KAMUS_DATA.md`, `data/SUMBER_DATA.md`, `CITATION.cff`, dan `LICENSE`.
Di dalamnya ada `BACA_DULU.txt` dan `MANIFEST.csv` yang mencatat jumlah baris, ukuran, dan sidik SHA-256 setiap
berkas. Isi yang sama selalu menghasilkan ZIP yang sama persis, jadi dua unduhan mudah dibandingkan.

Paket yang sama bisa dibuat dan diperiksa dari terminal:

```bash
python -m src.paket_data                     # tulis who-uses-palantir-paket-data.zip
python -m src.paket_data --cek who-uses-palantir-paket-data.zip   # cocokkan isi ZIP dengan MANIFEST.csv
```

## 📚 Cara mengutip

Kalau angka, grafik, atau kode dari proyek ini kamu pakai di tulisan, presentasi, atau laporan, kutip seperti ini (gaya APA):

> Avalon2222. (2026). Who Uses Palantir [Perangkat lunak]. GitHub. https://github.com/Avalon2222/who-uses-palantir. Aplikasi web: https://who-uses-palantir.streamlit.app.

Versi BibTeX, kutipan untuk setiap sumber data, dan tombol unduh `.bib` ada di aplikasi, bagian **📚 Cara mengutip** (satu tempat dengan glosarium). GitHub juga membaca [`CITATION.cff`](CITATION.cff), jadi tombol **Cite this repository** di sidebar repo langsung memberi format APA dan BibTeX.

Yang paling penting tetap sumber aslinya. Sebutkan juga:

- [SEC EDGAR: laporan 10-K Palantir Technologies Inc.](https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001321655&type=10-K), U.S. Securities and Exchange Commission. Lisensi: Domain publik
- [Lembaga pengguna Palantir dan kontroversinya](https://github.com/Avalon2222/who-uses-palantir/blob/main/data/SUMBER_DATA.md), Avalon2222. Lisensi: MIT

## 🔢 Format angka ringkas

Angka besar lebih enak dibaca dalam bentuk ringkas. Modul `src/angka_singkat.py` menyediakan helper kecil
yang bisa dipakai di mana saja:

| Fungsi | Contoh | Hasil |
|---|---|---|
| `singkat(nilai)` | `singkat(2_500_000)` | `2,5 jt` |
| `ribuan(nilai, desimal)` | `ribuan(1234.5, 2)` | `1.234,50` |
| `persen_dari(bagian, total)` | `persen_dari(25, 200)` | `12,5%` |
| `format_tabel(df)` | semua kolom angka | teks siap tampil |

Satuan yang dipakai: `rb` (ribu), `jt` (juta), `M` (miliar), `T` (triliun). Nilai kosong ditampilkan sebagai `–`.
Coba langsung dari terminal:

```bash
python -m src.angka_singkat 1234567
# 1,2 jt	1.234.567
```

## Lisensi

Kode: MIT. Ringkasan dataset ditulis sendiri; fakta dan angka mengikuti sumber yang ditautkan di setiap baris.
