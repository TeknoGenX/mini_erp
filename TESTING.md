# Dokumentasi Pengujian (Testing) Mini ERP

Sistem ini dilengkapi dengan suite pengujian otomatis menggunakan **Pytest** untuk memastikan integritas logika bisnis, terutama pada mekanisme FIFO, perhitungan HPP, dan kontrol akses (RBAC).

## 🧪 Persiapan Lingkungan Tes

Pengujian menggunakan database **SQLite In-Memory** melalui fixture di `tests/test_app.py`. Hal ini memastikan:
1.  **Isolasi Total**: Tes tidak akan mengubah atau menghapus data di database produksi (`erp.db`).
2.  **Kecepatan**: Operasi database di memori jauh lebih cepat daripada di disk.
3.  **Konsistensi**: Database dibuat dari nol (`db.create_all()`) setiap kali fungsi tes dijalankan dan dihapus (`db.drop_all()`) setelah selesai.

## 🚀 Cara Menjalankan Tes

Pastikan virtual environment Anda aktif, lalu jalankan perintah berikut di root direktori:

### 1. Menjalankan Semua Tes
```bash
PYTHONPATH=. pytest -v
```

### 2. Menjalankan Tes dengan Output Debug (Print)
```bash
PYTHONPATH=. pytest -v -s
```

### 3. Menjalankan File Tes Spesifik
```bash
PYTHONPATH=. pytest tests/test_app.py
```

## 📋 Skenario Pengujian yang Dicakup

### 1. Autentikasi & Keamanan (`test_register_login`)
- Verifikasi registrasi user baru.
- Verifikasi login dan perolehan token JWT.
- Memastikan password disimpan dalam bentuk hash (bcrypt/pbkdf2).

### 2. Alur Produksi & FIFO (`test_bom_flow`)
- Alur lengkap: Beli Material -> Buat Produk -> Produksi.
- Memastikan stok bahan baku berkurang dan stok produk bertambah.
- Verifikasi perhitungan biaya produksi otomatis.

### 3. Validasi Stok (`test_insufficient_stock`)
- Memastikan sistem menolak produksi jika stok bahan baku tidak mencukupi.
- Verifikasi pesan error yang sesuai.

### 4. Kontrol Akses / RBAC (`test_rbac`)
- Memastikan user dengan role `gudang` tidak bisa mengakses fitur admin (misal: tambah produk).
- Memastikan response `403 Forbidden` dikembalikan pada akses ilegal.

### 5. Manajemen Supplier (`test_supplier`)
- Verifikasi CRUD data supplier.

### 6. Laporan Keuangan Riil (`test_financial_report`)
- Skenario akhir: Beli -> Produksi -> Jual.
- Verifikasi laporan summary:
    - `total_purchase_cost`: Total modal pembelian.
    - `total_production_hpp`: Total biaya produksi yang terjadi.
    - `total_sales_revenue`: Total omzet penjualan.
    - `total_cogs_sold`: Harga Pokok Penjualan (HPP) dari barang yang terjual.
    - `estimated_gross_profit`: Laba kotor yang dihitung secara akurat.

## 🛠️ Tips Debugging

Jika terjadi kegagalan tes:
- Gunakan `-s` untuk melihat output log atau print di terminal.
- Periksa `API.md` untuk memastikan skema JSON yang dikirim saat tes sudah benar.
- Pastikan `warehouse_id` selalu disertakan dalam payload transaksi karena sistem sekarang mendukung multi-gudang.
