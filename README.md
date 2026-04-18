# Sistem Mini ERP (Flask + SQLAlchemy)

Sistem Mini ERP (Enterprise Resource Planning) tingkat profesional yang dibangun menggunakan Flask. Sistem ini memiliki model data relasional yang kuat, manajemen inventaris metode FIFO, dukungan multi-gudang, dan pelacakan keuangan real-time.

## 🚀 Fitur Utama

### 📦 Inventaris & Produksi
- **Mesin FIFO (First-In-First-Out)**: Pengurangan bahan baku otomatis berdasarkan tanggal masuk untuk menghitung HPP (Harga Pokok Produksi) secara akurat dan real-time.
- **Dukungan Multi-Gudang**: Melacak stok bahan baku dan produk jadi di berbagai lokasi gudang yang berbeda secara terisolasi.
- **BOM (Bill of Materials)**: Definisi resep produk dan alur kerja produksi otomatis.
- **Buku Besar Inventaris**: Setiap perubahan stok (MASUK/KELUAR) tercatat di ledger pusat `InventoryMovement`.

### 💰 Keuangan & Penjualan
- **Pelacakan COGS (HPP Penjualan)**: Harga Pokok Penjualan dihitung per transaksi berdasarkan biaya produksi aktual.
- **Analisis Laba Riil**: Laporan Laba Kotor (Gross Profit) real-time berdasarkan HPP aktual vs Pendapatan.
- **Manajemen Pembelian**: Mencatat pengadaan material dan riwayat pemasok (supplier).

### 🔒 Keamanan & Tata Kelola
- **Autentikasi JWT**: Akses API yang aman dengan token akses.
- **RBAC (Role-Based Access Control)**: Tingkatan izin akses untuk peran `admin`, `gudang`, dan `sales`.
- **Audit Logging**: Setiap aktivitas sensitif dicatat lengkap dengan identitas pengguna, timestamp, dan alamat IP.

## 🛠️ Stack Teknologi
- **Framework**: Flask (Pola Application Factory)
- **Database**: SQLite (SQLAlchemy ORM)
- **Migrasi**: Flask-Migrate (Alembic)
- **Keamanan**: Flask-JWT-Extended, Werkzeug Security
- **Pengujian**: Pytest

## 📂 Struktur Proyek
```text
mini_erp/
├── app.py              # Pabrik Aplikasi & Konfigurasi
├── models.py           # Skema Relasional (12+ Model)
├── utils.py            # Pembantu logika bisnis & dekorator
├── routes/             # API Blueprints
│   ├── auth.py         # Registrasi & Login
│   ├── master.py       # Data Master (Produk, Material, Gudang)
│   ├── transaction.py  # Logika Inti (Pembelian, Produksi, Penjualan)
│   ├── report.py       # Insight Bisnis & Laporan Inventaris
│   └── admin.py        # Ekspor Excel & Audit Log
├── tests/              # Suite Pengujian Otomatis
└── migrations/         # Versi Database (Alembic)
```

## ⚙️ Instalasi & Persiapan

1. **Clone Repository**
2. **Buat Lingkungan Virtual (Virtual Environment)**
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

## 🧪 Pengujian (Testing)
Jalankan suite pengujian komprehensif untuk memverifikasi logika FIFO dan integritas transaksi:
```bash
PYTHONPATH=. pytest -v
```
