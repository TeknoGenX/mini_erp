# Arsitektur Sistem Mini ERP

Dokumen ini menjelaskan arsitektur teknis dan pola desain yang digunakan dalam pengembangan sistem Mini ERP ini.

## 🏛️ Pola Desain Utama

### 1. Application Factory Pattern
Aplikasi ini tidak menggunakan instance Flask global tunggal, melainkan menggunakan fungsi `create_app()` di `app.py`.
- **Manfaat**: Memudahkan pengujian (testing) dengan isolasi database in-memory dan memungkinkan konfigurasi yang berbeda untuk development/production.

### 2. Modular Blueprints
Rute API dipisahkan ke dalam modul-modul fungsional di dalam direktori `routes/`:
- `auth`: Autentikasi dan identitas.
- `master`: Manajemen data statis.
- `transaction`: Logika bisnis inti yang kompleks.
- `report`: Agregasi data dan analitik.

## ⚙️ Logika Bisnis Inti

### 📈 FIFO (First-In-First-Out) Engine
Sistem menggunakan algoritma penelusuran batch di `routes/transaction.py`.
- Saat produksi terjadi, sistem mencari record `MaterialBatch` berdasarkan `arrival_date` paling awal.
- Biaya produksi dihitung secara dinamis berdasarkan harga beli asli dari batch yang dikonsumsi, bukan harga rata-rata.

### 🔐 Layer Keamanan (RBAC)
Keamanan diterapkan menggunakan dekorator khusus di `utils.py`:
- `@jwt_required()`: Memastikan identitas pengguna.
- `@role_required(['admin', ...])`: Memeriksa klaim peran dalam token JWT sebelum mengizinkan akses ke endpoint.

## 🔄 Alur Data (Data Flow)

1. **Input**: Pengguna mengirimkan JSON melalui API.
2. **Validation**: Dekorator `@require_fields` memastikan payload lengkap.
3. **Logic**: Controller di Blueprint memproses data (misal: menghitung FIFO).
4. **Persistence**: SQLAlchemy mengelola transaksi database.
5. **Ledger**: Setiap perubahan stok secara otomatis memicu pembuatan record di `InventoryMovement`.
6. **Audit**: Setiap aksi sukses dicatat ke tabel `AuditLog`.

## 🛠️ Prinsip Teknis

- **Atomicity**: Menggunakan transaksi database (`commit`/`rollback`) untuk memastikan bahwa jika satu bagian dari transaksi ERP gagal (misal: stok produk bertambah tapi stok bahan baku gagal dikurangi), seluruh operasi dibatalkan.
- **Precision**: Menggunakan tipe data `Numeric` untuk semua perhitungan finansial guna menghindari kesalahan floating point.
- **Efficiency**: Menggunakan `joinedload` dan `selectinload` pada relasi SQLAlchemy untuk mencegah masalah performa N+1 query pada endpoint laporan.
