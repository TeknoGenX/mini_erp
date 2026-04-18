# Arsitektur Sistem Mini ERP

Dokumen ini menjelaskan arsitektur teknis dan pola desain yang mendasari pengembangan sistem Mini ERP ini.

## 🏛️ Pola Desain Utama

### 1. Pola Application Factory
Aplikasi ini menggunakan fungsi `create_app()` di `app.py` untuk menginisialisasi aplikasi Flask.
- **Manfaat**: Memudahkan pengujian dengan isolasi database in-memory dan memungkinkan konfigurasi dinamis berdasarkan lingkungan (development, testing, production).

### 2. Blueprints Modular
Rute API dipisahkan berdasarkan domain fungsional dalam direktori `routes/`:
- `auth`: Autentikasi dan identitas pengguna.
- `master`: Pengelolaan data statis (Produk, Material, Gudang).
- `transaction`: Logika bisnis inti (FIFO, Produksi, Penjualan).
- `report` & `admin`: Agregasi data, analitik, dan fitur administratif.

## ⚙️ Logika Bisnis Inti

### 📈 Mesin FIFO (First-In-First-Out)
Sistem menggunakan algoritma pelacakan batch dalam `routes/transaction.py`:
- Saat produksi, sistem mengidentifikasi `MaterialBatch` tertua berdasarkan `arrival_date`.
- Biaya produksi dihitung secara dinamis dari harga beli batch asli yang dikonsumsi.

### 🔐 Kontrol Akses Berbasis Peran (RBAC)
Keamanan diterapkan menggunakan dekorator khusus di `utils.py`:
- `@jwt_required()`: Memvalidasi identitas pengguna melalui token JWT.
- `@role_required(['admin', ...])`: Memeriksa klaim peran dalam token sebelum mengizinkan eksekusi fungsi.

## 🔄 Alur Data

1. **Masukan (Input)**: Client mengirimkan data JSON melalui API.
2. **Validasi**: Dekorator `@require_fields` memastikan semua data wajib telah dikirim.
3. **Logika**: Kontroler memproses data (misal: menjalankan logika FIFO).
4. **Persistensi**: SQLAlchemy mengelola transaksi database secara atomik.
5. **Ledger & Audit**: Mutasi stok dicatat ke `InventoryMovement`, dan aksi user dicatat ke `AuditLog`.

## 🛠️ Prinsip Teknis

- **Atomisitas**: Menggunakan transaksi database (`commit`/`rollback`) untuk memastikan integritas data jika terjadi kegagalan sistem di tengah proses.
- **Presisi Finansial**: Menggunakan tipe data `Numeric` (bukan Float) untuk semua kolom uang dan kuantitas demi akurasi perhitungan desimal.
- **Efisiensi Kueri**: Menggunakan teknik pemuatan relasi `joinedload` untuk mencegah masalah kueri N+1 pada laporan.
