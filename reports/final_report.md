# Laporan Akhir
Nama: Dailatul Arofah. NRP: 3324600046

## Hasil analitik
Data: 1.067.371 baris, 776.577 valid (72,76%), 290.794 dikarantina.
Pelanggaran terbanyak: customer_id kosong (243.007), duplikat (34.335),
quantity tidak positif (22.950), invoice batal (19.494).

| Segmen | Pelanggan | Recency | Frequency | Monetary | Pendapatan |
|---|---|---|---|---|---|
| 1 Terbaik | 1.191 (20,4%) | 17 hari | 13 | £4.890 | 73,51% |
| 2 Aktif bernilai kecil | 1.260 (21,5%) | 24 hari | 3 | £716 | 6,18% |
| 3 Mulai menjauh | 1.447 (24,7%) | 185 hari | 4 | £1.450 | 16,68% |
| 4 Tidak aktif | 1.954 (33,4%) | 402 hari | 1 | £273 | 3,62% |

Recency, Frequency, dan Monetary adalah nilai median.
Penjualan naik pada September-November di 2010 dan 2011. United Kingdom mendominasi.

![Pendapatan bulanan](figures/monthly_revenue.png)
![Negara teratas](figures/top_countries.png)
![Segmen](figures/segments.png)

## Evaluasi performa
Silhouette k=4 adalah 0,366, tertinggi pada rentang 3-6. Secara keseluruhan k=2 lebih
tinggi (0,437); k=4 dipilih agar segmen lebih rinci. Segmen masih saling berdekatan.
Pengujian: 13 passed, 1 skipped (test DAG dijalankan terpisah lewat CI).

## Keterbatasan
- Data 2009-2011 dari satu toko; Desember 2011 hanya sampai tanggal 9.
- Transaksi tanpa customer_id tidak ikut segmentasi.
- Pembelian asal dari invoice batal tidak otomatis dihapus.
- Pemuatan bertahap merupakan simulasi.

## Rekomendasi
- Segmen 1: program loyalitas.
- Segmen 2: promo untuk menaikkan frekuensi belanja.
- Segmen 3: prioritas kampanye reaktivasi.
- Segmen 4: kampanye berbiaya rendah.