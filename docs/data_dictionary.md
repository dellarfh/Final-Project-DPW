# Sumber dan Skema Data

- Nama: Online Retail II (UCI), pembuat Daqing Chen
- Tautan: https://archive.ics.uci.edu/dataset/502/online+retail+ii
- Lisensi: CC BY 4.0
- Periode: 01/12/2009 - 09/12/2011
- Tanggal unduh: 14/12/2026
- Unit observasi: satu baris produk dalam satu invoice

| Kolom | Tipe | Arti |
|---|---|---|
| invoice_no | teks | Nomor invoice, awalan C = batal |
| stock_code | teks | Kode produk |
| description | teks | Nama produk |
| quantity | angka | Jumlah barang |
| invoice_date | waktu | Waktu transaksi |
| unit_price | angka | Harga satuan (GBP) |
| customer_id | bilangan bulat | ID pelanggan |
| country | teks | Negara pelanggan |

## Kontrak Data
| Aturan | Baris dikarantina bila |
|---|---|
| missing_invoice_date | tanggal kosong |
| cancelled_invoice | nomor invoice diawali C |
| invalid_invoice_no | bukan 6 digit (boleh diawali C) |
| non_product_code | kode bukan 5 digit + huruf opsional |
| non_positive_quantity | quantity <= 0 |
| non_positive_price | harga <= 0 |
| missing_customer_id | ID pelanggan kosong |
| missing_country | negara kosong |
| duplicate_row | baris identik (satu salinan dipertahankan) |

## Dampak Cleaning terhadap Analisis
- Transaksi tanpa customer_id tidak ikut segmentasi.
- Pembelian asal dari invoice yang dibatalkan tidak otomatis dihapus, sehingga nilai belanja
  sebagian pelanggan bisa terlalu tinggi.
- Kode non-produk (misalnya ongkir) tidak dihitung sebagai belanja.
- Duplikat identik yang sebenarnya sah juga ikut terhapus.