# Dokumentasi Database Mini ERP

Sistem ini menggunakan **SQLAlchemy ORM** dengan database **SQLite**. Arsitektur database dirancang untuk mendukung manajemen inventaris multi-gudang, pelacakan FIFO, dan audit sistem.

## 📊 Skema Relasional

### 1. Manajemen Pengguna & Keamanan
- **`User`**: Menyimpan kredensial dan peran (RBAC).
- **`AuditLog`**: Mencatat setiap aktivitas pengguna (Aksi, IP, User Agent).

### 2. Data Master
- **`Warehouse`**: Lokasi penyimpanan fisik barang.
- **`Supplier`**: Data pemasok bahan baku.
- **`RawMaterial`**: Katalog bahan baku.
- **`Product`**: Katalog produk jadi.
- **`BillOfMaterial` (BOM)**: Definisi resep/kebutuhan material untuk produk.

### 3. Logika Inventaris & Produksi (Core ERP)
- **`MaterialBatch` (Mesin FIFO)**:
  - Mencatat setiap pembelian material sebagai batch terpisah.
  - Kolom `remaining_qty` melacak sisa stok yang tersedia untuk dikonsumsi berdasarkan urutan tanggal masuk.
- **`ProductStock`**: Tabel penghubung untuk melacak jumlah produk jadi di setiap gudang secara spesifik.

### 4. Transaksi & Buku Besar (Ledger)
- **`Production`**: Log aktivitas produksi (manufaktur).
- **`Sale`**: Log aktivitas penjualan produk beserta perhitungan COGS (HPP Penjualan).
- **`InventoryMovement` (Buku Besar Pusat)**: Mencatat setiap mutasi stok secara kronologis untuk audit internal.

---

## 🛠️ Detail Kolom Kunci

| Tabel | Kolom | Tipe | Deskripsi |
| :--- | :--- | :--- | :--- |
| `User` | `role` | String | `admin`, `gudang`, atau `sales` |
| `MaterialBatch` | `purchase_price` | Numeric | Harga beli batch asli (untuk HPP) |
| `Product` | `last_hpp` | Numeric | Biaya produksi satuan terakhir |
| `Sale` | `total_cogs` | Numeric | Total modal dari produk yang terjual |
| `InventoryMovement` | `movement_type` | String | `IN` (Masuk) atau `OUT` (Keluar) |

## 🧠 Logika Tingkat Data

1.  **Metode FIFO**: Sistem mencari `MaterialBatch` tertua yang masih memiliki sisa stok di gudang tujuan untuk dikonsumsi terlebih dahulu.
2.  **Integritas Relasional**: Menggunakan `ForeignKey` dengan aturan `ON DELETE CASCADE` atau `SET NULL` untuk menjaga kebersihan data.
3.  **Mixin Timestamp**: Setiap tabel mewarisi kolom `created_at` dan `updated_at` secara otomatis untuk pelacakan waktu.
