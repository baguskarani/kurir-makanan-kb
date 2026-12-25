# Kurir Makanan

Tugas Besar Praktikum Kecerdasan Buatan, Teknik Komputer, Telkom University Surabaya.

Satu kurir mengantar makanan ke 8 pelanggan di peta jalan 15x15. Program menentukan urutan pengantaran berdasarkan ongkos jalan, suhu makanan, dan kepadatan jalan.

**Modul:** A*, Logika Fuzzy, Genetic Algorithm.

## Alur Sistem

1. Peta dan data pelanggan dibaca dari `config.json`.
2. Algoritma pencarian menghitung rute antar semua titik.
3. Fuzzy (Mamdani, centroid) menghitung prioritas tiap pelanggan dari suhu dan kepadatan.
4. GA menyusun urutan pengantaran (fitness = ongkos + bobot x penalti prioritas; makin kecil makin baik).
5. Rute ditampilkan sebagai animasi.

## Instalasi

Butuh Python 3.9+ dan Matplotlib.

    pip install matplotlib

## Menjalankan

Jalankan dari folder proyek.

    python kurir.py                    # A* + animasi
    python kurir.py --algo bfs         # pilihan: bfs, dfs, greedy, astar
    python kurir.py --ubah P4:suhu=20 P4:macet=100 P3:suhu=90 P3:macet=0
    python kurir.py --simpan rute.png  # simpan gambar tanpa animasi
    python eksperimen.py               # semua tabel dan grafik

## Peta

| Simbol | Arti | Ongkos |
|---|---|---|
| `S` | titik awal | 1 |
| `.` | jalan lancar (putih) | 1 |
| `m` | kuning | 3 |
| `x` | merah | 5 |
| `#` | tertutup (abu-abu) | tidak bisa dilewati |

Peta, pelanggan, bobot prioritas, dan parameter GA dapat diubah di `config.json`.

## Isi Repositori

| Berkas | Isi |
|---|---|
| `kurir.py` | program utama |
| `config.json` | peta dan parameter |
| `eksperimen.py` | skrip pengujian |
| `hasil_eksperimen.txt` | hasil pengujian |
| `grafik_fuzzy.png` | fungsi keanggotaan fuzzy |
| `konvergensi.png` | kurva konvergensi GA |
| `rute_awal.png`, `rute_P4.png` | rute sebelum dan sesudah masukan fuzzy diubah |

## Video Demo

[(Demo)](https://drive.google.com/file/d/140_SwsDAJ2geb3djJk2CnvnsA6ZXKwCj/view?usp=sharing)

## Bantuan AI dan Sumber

Claude (Anthropic) digunakan untuk membantu membuat kode awal
