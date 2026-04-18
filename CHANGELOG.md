# Catatan Perubahan (Changelog) - Sistem Mini ERP

## [1.0.0] - 2026-04-18

### ✨ Fitur Baru
- **Multi-Warehouse**: Pelacakan stok terpisah antar lokasi gudang.
- **Ledger Inventaris**: Pencatatan mutasi otomatis di tabel `InventoryMovement`.
- **Ekspor Excel**: Fitur unduh laporan penjualan ke format `.xlsx`.
- **Audit Logging**: Pencatatan otomatis setiap aktivitas pengguna untuk audit sistem.
- **FIFO Engine**: Perhitungan HPP produksi otomatis berdasarkan urutan masuk material.

### 🛠️ Perbaikan
- **Keamanan JWT**: Memperkuat kunci rahasia minimal 32 byte untuk menghilangkan peringatan keamanan.
- **Transaksi Database**: Memperbaiki error "Session already begun" dengan manajemen transaksi manual yang lebih presisi.
- **Pembersihan Kode**: Menstandarisasi impor dan memperbaiki masalah `NameError` pada log aktivitas.

### 📝 Dokumentasi
- Seluruh dokumen teknis kini tersedia dalam Bahasa Indonesia yang konsisten.
- Penambahan `ARCHITECTURE.md` untuk penjelasan desain sistem.
