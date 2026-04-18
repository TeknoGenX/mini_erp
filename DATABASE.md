# Dokumentasi Database Mini ERP

Sistem ini menggunakan **SQLAlchemy ORM** dengan database **SQLite**. Arsitektur database dirancang untuk mendukung manajemen inventaris multi-gudang, pelacakan FIFO, dan audit sistem.

## 📊 Skema Relasional

### 1. Manajemen Pengguna & Keamanan
- **`User`**: Menyimpan kredensial dan role (RBAC).
  - Kolom: `id`, `username`, `password_hash`, `role`.
- **`AuditLog`**: Mencatat setiap aktivitas user (Action, IP, User Agent).
  - Relasi: `BelongsTo User`.

### 2. Data Master
- **`Warehouse`**: Lokasi penyimpanan fisik.
  - Relasi: `HasMany MaterialBatch`, `HasMany ProductStock`.
- **`Supplier`**: Data pemasok bahan baku.
  - Relasi: `HasMany MaterialBatch`.
- **`RawMaterial`**: Katalog bahan baku.
  - Metode: `get_total_stock(warehouse_id)` - Menghitung stok real-time dari batch yang tersedia.
- **`Product`**: Katalog barang jadi.
  - Kolom: `price`, `last_hpp` (HPP produksi terakhir).
  - Relasi: `HasMany BillOfMaterial` (Resep).

### 3. Logika Inventaris & Produksi (Core ERP)
- **`MaterialBatch` (FIFO Engine)**: Inti dari sistem inventaris.
  - Kolom Penting:
    - `initial_qty`: Jumlah awal saat beli.
    - `remaining_qty`: Sisa stok yang belum terpakai.
    - `purchase_price`: Harga beli (digunakan untuk hitung HPP).
    - `arrival_date`: Penentu urutan FIFO.
- **`ProductStock`**: Tabel join untuk melacak kuantitas produk jadi di setiap gudang.
- **`BillOfMaterial` (BOM)**: Menghubungkan Produk dengan Bahan Baku yang dibutuhkan.

### 4. Transaksi & Ledger
- **`Production`**: Catatan aktivitas manufaktur.
  - Menyimpan `total_production_cost` hasil akumulasi harga batch bahan baku.
- **`Sale`**: Catatan penjualan.
  - Kolom Penting: `total_cogs` (Harga Pokok Penjualan) untuk hitung laba bersih per transaksi.
- **`InventoryMovement` (Central Ledger)**: Buku besar yang mencatat setiap mutasi stok.
  - Tipe: `IN`, `OUT`.
  - Referensi: `purchase`, `production`, `sale`.

---

## 🛠️ Detail Kolom Penting

| Tabel | Kolom | Tipe | Deskripsi |
| :--- | :--- | :--- | :--- |
| `User` | `role` | String | `admin`, `gudang`, `sales` |
| `MaterialBatch` | `remaining_qty` | Numeric | Stok yang tersedia untuk dikonsumsi |
| `Product` | `last_hpp` | Numeric | Biaya produksi terakhir (HPP) |
| `Sale` | `total_cogs` | Numeric | Biaya modal produk yang terjual |
| `InventoryMovement` | `movement_type` | String | `IN` (Masuk), `OUT` (Keluar) |

## 🧠 Logika Bisnis di Level Model

1.  **Metode FIFO**: Sistem tidak hanya mengurangi stok total, tapi mencari `MaterialBatch` tertua (`arrival_date` terkecil) yang masih memiliki `remaining_qty > 0` di gudang yang ditentukan.
2.  **Ketelitian Finansial**: Semua kolom nilai uang dan kuantitas menggunakan tipe data **`Numeric(12, 2)`** (bukan Float) untuk menghindari kesalahan pembulatan angka desimal.
3.  **Timestamp Otomatis**: Melalui `TimestampMixin`, setiap record memiliki `created_at` dan `updated_at` untuk keperluan tracking audit.
