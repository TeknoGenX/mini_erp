# Dokumentasi Pengujian (Testing)

Sistem ini dilengkapi dengan suite pengujian otomatis menggunakan **Pytest** untuk menjamin kualitas logika bisnis inti.

## 🧪 Isolasi Lingkungan

Pengujian menggunakan database **SQLite In-Memory**.
- **Isolasi**: Data tes tidak akan mencemari database produksi (`erp.db`).
- **Konsistensi**: Database dibuat ulang (`db.create_all()`) pada setiap awal fungsi pengujian.

## 🚀 Perintah Pengujian

Jalankan perintah berikut di terminal:

### 1. Semua Pengujian
```bash
PYTHONPATH=. pytest -v
```

### 2. Pengujian dengan Log Detail
```bash
PYTHONPATH=. pytest -v -s
```

## 📋 Cakupan Pengujian

### 1. Keamanan & RBAC
- Menguji otorisasi JWT.
- Memastikan role `sales` tidak dapat mengakses fungsi `admin` (403 Forbidden).

### 2. Manajemen Gudang & Isolasi
- Memverifikasi stok di Gudang A tidak terpengaruh oleh transaksi di Gudang B.

### 3. Logika Finansial (FIFO & COGS)
- Memastikan pembelian material dengan harga berbeda dikonsumsi sesuai urutan waktu.
- Memverifikasi akurasi perhitungan HPP (HPP Produksi) dan Laba Kotor riil.

### 4. Validasi & Error Handling
- Menguji penolakan sistem terhadap data yang tidak lengkap (400 Bad Request).
- Menguji penanganan error 404 untuk endpoint yang salah.

### 5. Admin & Pelaporan
- Memverifikasi pencatatan log audit otomatis.
- Menguji fitur ekspor Excel dan pagination pada laporan.
