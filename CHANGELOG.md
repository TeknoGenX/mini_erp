# Changelog - Mini ERP System

Semua perubahan signifikan pada proyek ini akan dicatat dalam file ini.

## [1.0.0] - 2026-04-18

### ✨ Fitur Baru
- **Application Factory Pattern**: Refaktor struktur aplikasi menggunakan `create_app()` untuk skalabilitas dan pengujian yang lebih baik.
- **Sistem Inventaris FIFO**: Implementasi logika *First-In-First-Out* pada `MaterialBatch` untuk perhitungan HPP (Harga Pokok Produksi) yang akurat.
- **Multi-Warehouse**: Dukungan pelacakan stok bahan baku dan produk jadi per lokasi gudang yang berbeda.
- **Inventory Ledger**: Penambahan model `InventoryMovement` untuk mencatat setiap mutasi stok (MASUK/KELUAR).
- **COGS per Sale**: Pelacakan Harga Pokok Penjualan (HPP) riil pada setiap transaksi penjualan untuk menghitung laba kotor yang akurat.
- **Role-Based Access Control (RBAC)**: Implementasi dekorator `role_required` untuk membatasi akses berdasarkan peran (`admin`, `gudang`, `sales`).
- **Audit Logging**: Sistem pencatatan aktivitas otomatis untuk setiap tindakan sensitif di dalam sistem.
- **Reporting System**: Laporan ringkasan keuangan yang mencakup total pembelian, HPP produksi, pendapatan, dan laba kotor riil.

### 🛠️ Perbaikan & Optimasi
- **Database Transaction**: Memperbaiki masalah "A transaction is already begun" dengan beralih ke manajemen transaksi manual (`commit`/`rollback`).
- **JWT Identity Fix**: Memperbaiki error 422 dengan memastikan `identity` pada token JWT dikirim sebagai tipe data String.
- **Model Mixin Fix**: Memperbaiki `TimestampMixin` menggunakan `declared_attr` agar kolom `created_at` dan `updated_at` terdeteksi dengan benar di SQLite.
- **SQLite Locking Fix**: Menambahkan `db.session.remove()` pada teardown pengujian untuk mencegah error "database is locked".
- **Refaktor Blueprint**: Pemisahan rute menjadi modul-modul terpisah (`auth`, `master`, `transaction`, `report`).
- **Tipe Data Finansial**: Memastikan semua perhitungan nilai uang menggunakan tipe data `Numeric` (Decimal) untuk menghindari error pembulatan.

### 📝 Dokumentasi
- **README.md**: Panduan instalasi dan gambaran umum fitur dalam Bahasa Indonesia.
- **API.md**: Dokumentasi lengkap setiap endpoint API beserta parameter dan otorisasi.
- **DATABASE.md**: Penjelasan skema database, relasi model, dan logika bisnis level data.
- **TESTING.md**: Panduan menjalankan automated tests dan skenario pengujian.
- **CHANGELOG.md**: Catatan sejarah perubahan aplikasi.

---
*Catatan: Versi ini menandai transisi aplikasi dari prototype dasar ke sistem ERP fungsional yang siap dikembangkan lebih lanjut.*
