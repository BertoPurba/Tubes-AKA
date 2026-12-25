# Binary Search Penerbangan — Tugas Besar AKA

**Analisis Kompleksitas Waktu Pencarian Penerbangan pada Dataset 2015 Flight Delays and Cancellations Menggunakan Binary Search Iteratif dan Rekursif**

Program terminal (`main.py`) berbasis Python untuk mencari data penerbangan menggunakan *composite key* (`tanggal + nomor penerbangan`) sekaligus membandingkan *running time* dan jumlah langkah algoritma **Binary Search Iteratif** vs **Rekursif**.

## Kelompok (DS-49-01)
* Alfredo Lionel Novarianto (`103052530003`)
* Berto Jdoyvan Purba (`103052500089`)

## Dataset
Sumber: [2015 Flight Delays and Cancellations — Kaggle (U.S. DOT / BTS)](https://www.kaggle.com/datasets/usdot/flight-delays)

Letakkan file dataset di folder yang sama dengan `main.py`:
* `flights.csv` — data utama penerbangan (~5,8 juta baris, wajib ada)
* `airlines.csv` — referensi nama lengkap maskapai (*lookup* di Menu 1)
* `airports.csv` — referensi nama dan lokasi bandara (*lookup* di Menu 1)

*(Data dibentuk menjadi integer `(YEAR * 10000 + MONTH * 100 + DAY) * 100000 + FLIGHT_NUMBER` dan diurutkan dengan `mergesort` pada tahap preprocessing sebelum pengukuran waktu dimulai.)*

## Fitur Utama (`main.py`)
1. **Cari Penerbangan Spesifik** berdasarkan tanggal dan nomor penerbangan
2. **Benchmark 1 Skenario** (*Best*, *Average*, atau *Worst Case*) dengan ukuran input kustom
3. **Benchmark Lengkap 3 Skenario** + ekspor tabel ke `hasil_benchmark.csv`
4. **Visualisasi Grafik** *running time* berskala logaritmik (`.png`)
5. **Keluar**

## Cara Menjalankan
Pastikan Python 3.10+ sudah terpasang, lalu instal dependensi:

```bash
pip install pandas matplotlib
```

Jalankan program dari folder yang berisi `main.py` dan file CSV:

```bash
python main.py
```
*(Di Windows, gunakan `py main.py` jika perintah `python` tidak terbaca.)*

Saat pertama dijalankan, kamu bisa mengisi batas baris `flights.csv` untuk pengujian cepat (misalnya `50000` atau `1050000`), atau tekan **Enter** untuk memuat seluruh dataset.

## Output Program
* `hasil_benchmark.csv` — hasil tabel 3 skenario dari Menu 3
* `grafik_running_time.png` — grafik 1 skenario dari Menu 2 → Menu 4
* `grafik_semua_skenario.png` — grafik 3 skenario dari Menu 3 → Menu 4

## Ringkasan Kompleksitas

| Algoritma | Best Case | Average Case | Worst Case | Kompleksitas Ruang |
| --- | :---: | :---: | :---: | :---: |
| Binary Search Iteratif | O(1) | O(log n) | O(log n) | O(1) |
| Binary Search Rekursif | O(1) | O(log n) | O(log n) | O(log n) |
