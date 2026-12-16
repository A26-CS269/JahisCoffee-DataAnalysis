# Business Insight Jahis Coffee (28 Okt – 23 Nov 2026)

> Data item berasal dari sheet berlabel **Data Dummy**. Temuan ini ilustratif sampai dicocokkan dengan data POS asli.

## Fakta
| Ukuran | Nilai |
|---|---|
| Revenue | Rp20.008.000 |
| Pesanan unik | 1.022 |
| AOV / median | Rp19.577 / Rp16.000 |
| Unit terjual | 1.508 |
| Pesanan 1 unit | 74,8% |
| Nilai pesanan min / maks | Rp9.000 / Rp135.000 |
| Pembayaran | QRIS 100% |

- Jam tertinggi 19.00 (152 pesanan); jam 19.00–20.59 menyumbang 277 pesanan (27,1%). Pada jam yang ada transaksinya, terendah 17.00 (5 pesanan).
- Rata-rata revenue per hari: Jumat Rp865.250 (tertinggi), Senin Rp551.750 (terendah).
- Tanggal tertinggi 31 Okt (Rp1.570.000); terendah 23 Nov (Rp211.000).
- Produk terlaris (unit): Supresso 301, Creamy Aren Latte 284, Americano 193, Sea Salt Latte 189, Chocolate 165.
- Revenue produk tertinggi: Creamy Aren Latte Rp4.544.000.
- Kategori: Milk Based Coffee 59,8%, Matcha 13,5%, Black 12,8%, Milk Shake 8,4%, White 5,3%, Squash 0,2%.

## Interpretasi (dugaan, belum terbukti)
- Transaksi didominasi pembelian kecil satu unit, dengan puncak malam hari.
- Penurunan tajam pukul 17.00 bisa berupa jeda operasional atau waktu ibadah. Data tidak dapat menjelaskannya.
- 23 Nov rendah karena data berakhir pukul 14.05; 28 Okt baru mulai pukul 15.15. Keduanya hari parsial.
- Potensi masalah operasional: antrean pada 19.00–20.59, ketergantungan pada satu kategori, dan ketergantungan pada satu kanal pembayaran. Data tidak memuat waktu tunggu maupun stok.

## Rekomendasi (uji, lalu ukur)
1. Siapkan staf dan bahan sebelum 19.00. Ukur waktu penyajian pada jam puncak.
2. Jaga stok bahan untuk lima produk teratas.
3. Uji paket dua minuman. Ukur AOV dan porsi pesanan satu unit dibanding 74,8%.
4. Uji promo Senin–Rabu selama beberapa minggu dengan pembanding.
5. Evaluasi menu Squash (5 unit), termasuk biaya bahannya, sebelum memutuskan.
6. Sediakan cadangan bila QRIS gangguan.
7. Catat HPP per produk. Profit dan margin **tidak** disimpulkan di sini.

## Kualitas data dan perubahan
- Tidak ada missing value atau duplikat penuh pada kedua sheet, dan tidak ada baris yang dihapus.
- Perubahan: konversi waktu ke WIB, ekstraksi bank penerbit dari JSON, fitur tanggal/jam/hari.
- `total_amount` berulang per item: dijumlah langsung menghasilkan Rp33.748.000 (lebih 68,7%). Revenue memakai `subtotal`, yang cocok dengan total per pesanan.
- Rekonsiliasi: 833 dari 1.022 pesanan cocok dengan mutasi QRIS primer (nominal sama). 189 tidak punya pasangan.
- Mutasi primer bersih Rp21.210.324, memuat nominal negatif, nominal sangat kecil, dan 669 baris tanpa pasangan. Angka ini tidak setara dengan revenue item.

## Keterbatasan
Periode hanya 27 hari; tidak ada HPP, diskon, stok, waktu tunggu, atau metode non-QRIS. Arti penerbit "EDIK" tidak dijelaskan dalam data.
