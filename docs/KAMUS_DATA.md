# 📒 Kamus data · Who Uses Palantir

Dibuat otomatis dari isi folder `data/` pada 11 Des 2026 20:08 WIB dengan `python -m src.kamus_data`. 3 berkas data, 36 kolom, 111 baris. Jenis kolom: 5 angka bulat, 4 angka desimal, 11 kategori, 16 teks.

| Berkas | Baris | Kolom | Jenis kolom |
|---|---:|---:|---|
| `kontroversi.csv` | 26 | 10 | 2 angka bulat, 2 kategori, 6 teks |
| `pendapatan_palantir.csv` | 37 | 6 | 1 angka bulat, 1 angka desimal, 4 kategori |
| `pengguna_palantir.csv` | 48 | 20 | 2 angka bulat, 3 angka desimal, 5 kategori, 10 teks |

## `kontroversi.csv`

26 baris · 10 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | teks | 26 | 26 |  |  | dcgs-a · ai-targeting · no-tech-for-ice |
| `judul` | teks | 26 | 26 |  |  | Palantir menggugat US Army · AI untuk memilih target perang · Teknologi untuk deportasi |
| `negara` | teks | 26 | 14 |  |  | Amerika Serikat · Inggris · Jerman |
| `tahun` | angka bulat | 26 | 11 | 2016 | 2026 | 2016 · 2024 · 2025 |
| `jenis` | kategori | 26 | 7 |  |  | Pengadaan & tender · Privasi & pengawasan · Kedaulatan data |
| `hasil` | kategori | 26 | 6 |  |  | Investigasi media · Kontrak dihentikan · Protes & kampanye |
| `dampak` | angka bulat | 26 | 3 | 1 | 3 | 3 · 2 · 1 |
| `ringkasan` | teks | 26 | 26 |  |  | Palantir menggugat Angkatan Darat AS ka… · Maven Smart System memakai AI untuk men… · ImmigrationOS senilai $30 juta diberika… |
| `sumber_nama` | teks | 26 | 25 |  |  | Defense News · DefenseScoop · Biometric Update |
| `sumber_url` | teks | 26 | 26 |  |  | https://www.defensenews.com/land/2016/1… · https://defensescoop.com/2025/05/23/dod… · https://www.biometricupdate.com/202504/… |

## `pendapatan_palantir.csv`

37 baris · 6 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `tahun` | angka bulat | 37 | 7 | 2019 | 2025 | 2019 · 2020 · 2021 |
| `jenis` | kategori | 37 | 2 |  |  | wilayah · segmen |
| `kategori` | kategori | 37 | 6 |  |  | Amerika Serikat · Inggris · Komersial |
| `nilai_juta_usd` | angka desimal | 37 | 37 | 76.2 | 3320 | 397 · 345.5 · 482.5 |
| `sumber_10k` | kategori | 37 | 3 |  |  | 10-K FY2025 · 10-K FY2021 · 10-K FY2023 |
| `sumber_url` | kategori | 37 | 3 |  |  | https://www.sec.gov/Archives/edgar/data… · https://www.sec.gov/Archives/edgar/data… · https://www.sec.gov/Archives/edgar/data… |

## `pengguna_palantir.csv`

48 baris · 20 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `id` | teks | 48 | 48 |  |  | us-army-ea · us-dod-maven · us-navy-shipos |
| `negara` | teks | 48 | 22 |  |  | Amerika Serikat · Inggris · Organisasi internasional (NATO) |
| `iso3` | teks | 48 | 21 |  |  | USA · GBR · BEL |
| `lembaga` | teks | 48 | 48 |  |  | US Army (Enterprise Agreement) · Pentagon CDAO: Maven Smart System · US Navy: ShipOS |
| `sektor` | kategori | 48 | 8 |  |  | Militer & pertahanan · Kepolisian · Korporasi |
| `produk` | kategori | 48 | 14 |  |  | Gotham · Foundry · Foundry, AIP |
| `tahun_mulai` | angka bulat | 48 | 16 | 2005 | 2026 | 2025 · 2024 · 2026 |
| `tahun_akhir` | angka bulat | 9 (18.8%) | 7 | 2017 | 2028 | 2018 · 2017 · 2023 |
| `status` | kategori | 48 | 6 |  |  | Aktif · Berakhir · Rintisan |
| `nilai_asli_juta` | angka desimal | 20 (41.7%) | 19 | 0.8 | 10000 | 10000 · 1300 · 448 |
| `mata_uang` | kategori | 20 (41.7%) | 5 |  |  | USD · GBP · EUR |
| `catatan_nilai` | teks | 35 (72.9%) | 35 |  |  | Plafon 10 tahun, bukan belanja pasti · Plafon naik dari 480 juta (2024) ke ham… · Nilai maksimum, dua tahun |
| `kota` | teks | 48 | 33 |  |  | Arlington, VA · Washington, DC · Colorado Springs, CO |
| `lat` | angka desimal | 48 | 48 | -41.29 | 55.68 | 38.87 · 38.88 · 38.87 |
| `lon` | angka desimal | 48 | 48 | -104.82 | 174.78 | -77.06 · -77.03 · -77 |
| `ringkasan` | teks | 48 | 48 |  |  | Kontrak payung 10 tahun yang menyatukan… · Sistem AI untuk menggabungkan data sens… · Sistem operasi data untuk galangan kapa… |
| `kepastian` | kategori | 48 | 2 |  |  | Laporan media · Resmi |
| `sumber_nama` | teks | 48 | 43 |  |  | Washington Technology · DefenseScoop · USNI News |
| `sumber_url` | teks | 48 | 48 |  |  | https://washingtontechnology.com/contra… · https://defensescoop.com/2025/05/23/dod… · https://news.usni.org/2025/12/09/navy-p… |
| `kontroversi` | teks | 32 (66.7%) | 25 |  |  | dcgs-a · ai-targeting · no-tech-for-ice |
