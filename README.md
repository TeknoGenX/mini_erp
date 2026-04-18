# Sistem Mini ERP (Flask + SQLAlchemy)

Sistem Mini ERP (Enterprise Resource Planning) tingkat profesional yang dibangun menggunakan Flask. Sistem ini memiliki model data relasional yang kuat, manajemen inventaris metode FIFO, dukungan multi-gudang, dan pelacakan keuangan real-time.

## 🚀 Fitur Utama

### 📦 Inventaris & Produksi
- **FIFO (First-In-First-Out) Engine**: Pengurangan bahan baku otomatis berdasarkan tanggal masuk untuk menghitung HPP (Harga Pokok Produksi) secara akurat dan real-time.
- **Dukungan Multi-Gudang**: Melacak stok bahan baku dan produk jadi di berbagai lokasi gudang yang berbeda.
- **BOM (Bill of Materials)**: Definisi resep produk dan alur kerja produksi otomatis.
- **Buku Besar Inventaris**: Setiap perubahan stok (MASUK/KELUAR) tercatat di ledger pusat `InventoryMovement`.

### 💰 Keuangan & Penjualan
- **Pelacakan COGS (HPP Penjualan)**: Harga Pokok Penjualan dihitung per transaksi berdasarkan biaya produksi aktual.
- **Analisis Laba Riil**: Laporan Laba Kotor (Gross Profit) real-time berdasarkan HPP aktual vs Pendapatan.
- **Manajemen Pembelian**: Mencatat pengadaan material dan riwayat supplier.

### 🔒 Keamanan & Tata Kelola
- **Autentikasi JWT**: Akses API yang aman dengan token-based authentication.
- **RBAC (Role-Based Access Control)**: Tingkatan izin akses untuk role `admin`, `gudang`, dan `sales`.
- **Audit Logging**: Setiap aktivitas sensitif dicatat lengkap dengan identitas pengguna, timestamp, dan alamat IP.

## 🛠️ Tech Stack
- **Framework**: Flask (Application Factory Pattern)
- **Database**: SQLite (SQLAlchemy ORM)
- **Migrations**: Flask-Migrate (Alembic)
- **Security**: Flask-JWT-Extended, Werkzeug Security
- **Testing**: Pytest

## 📂 Struktur Proyek
```text
mini_erp/
├── app.py              # Application Factory & Konfigurasi
├── models.py           # Skema Relasional (12+ Model)
├── utils.py            # Helper logika bisnis & decorator
├── routes/             # API Blueprints
│   ├── auth.py         # Registrasi & Login
│   ├── master.py       # Data Master (Produk, Material, Gudang)
│   ├── transaction.py  # Logika Inti (Pembelian, Produksi, Penjualan)
│   └── report.py       # Insight Bisnis & Laporan Inventaris
├── tests/              # Automated Test Suite
└── migrations/         # Database Versioning (Alembic)
```

## ⚙️ Instalasi & Setup

1. **Clone Repository**
2. **Buat Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Instal Dependensi**
   ```bash
   pip install -r requirements.txt
   ```
4. **Inisialisasi Database**
   ```bash
   flask db upgrade
   # atau jalankan script init
   python init_db.py
   ```
5. **Jalankan Aplikasi**
   ```bash
   flask run
   ```

## 📡 Endpoints API (Referensi Cepat)

### Autentikasi
- `POST /auth/register`: Mendaftarkan pengguna baru.
- `POST /auth/login`: Mendapatkan JWT Access Token.

### Data Master
- `POST /master/warehouse`: Menambah gudang baru.
- `POST /master/raw_material`: Menambah data bahan baku.
- `POST /master/product`: Membuat katalog produk.
- `POST /master/bom`: Menentukan resep/BOM produk.

### Transaksi
- `POST /transaction/purchase`: Mencatat pembelian material ke gudang tertentu.
- `POST /transaction/produce`: Eksekusi produksi (konsumsi material metode FIFO).
- `POST /transaction/sell`: Mencatat penjualan, menghitung HPP Penjualan & Laba.

### Laporan
- `GET /report/stock`: Stok real-time per gudang.
- `GET /report/summary`: Ringkasan keuangan (Pembelian, HPP, Pendapatan, Laba Kotor).

## 🧪 Pengujian (Testing)
Jalankan suite pengujian untuk memverifikasi logika FIFO dan integritas transaksi:
```bash
PYTHONPATH=. pytest -v
```
