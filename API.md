# Dokumentasi API Mini ERP

Dokumentasi ini merinci semua titik akhir (endpoint) API yang tersedia dalam sistem Mini ERP. Semua permintaan dan tanggapan menggunakan format **JSON**.

## 🔐 Autentikasi

### 1. Pendaftaran Pengguna (Register)
Mendaftarkan pengguna baru ke sistem.
- **Endpoint**: `POST /auth/register`
- **Payload**:
  ```json
  {
    "username": "user123",
    "password": "password123",
    "role": "admin" // Pilihan: admin, gudang, sales
  }
  ```

### 2. Masuk (Login)
Mendapatkan token JWT untuk akses API.
- **Endpoint**: `POST /auth/login`
- **Payload**:
  ```json
  {
    "username": "user123",
    "password": "password123"
  }
  ```
- **Respons Berhasil**:
  ```json
  {
    "access_token": "eyJhbG...",
    "role": "admin"
  }
  ```

---

## 🏗️ Data Master (Otorisasi Diperlukan)
*Header: `Authorization: Bearer <token>`*

### 1. Tambah Gudang
- **Endpoint**: `POST /master/warehouse` (Peran: admin)
- **Payload**: `{"name": "Gudang Utama", "location": "Jakarta"}`

### 2. Tambah Material (Bahan Baku)
- **Endpoint**: `POST /master/raw_material` (Peran: admin, gudang)
- **Payload**: `{"name": "Kopi", "unit": "kg", "min_stock": 10}`

### 3. Tambah Produk Jadi
- **Endpoint**: `POST /master/product` (Peran: admin)
- **Payload**: `{"name": "Espresso", "price": 25000}`

### 4. Definisi BOM (Bill of Material)
Menentukan kebutuhan bahan baku untuk 1 unit produk.
- **Endpoint**: `POST /master/bom` (Peran: admin)
- **Payload**:
  ```json
  {
    "product_id": 1,
    "raw_material_id": 1,
    "quantity_needed": 0.05
  }
  ```

---

## 💸 Transaksi
*Header: `Authorization: Bearer <token>`*

### 1. Pembelian Material (Purchase)
Mencatat stok masuk bahan baku ke gudang tertentu.
- **Endpoint**: `POST /transaction/purchase` (Peran: admin, gudang)
- **Payload**:
  ```json
  {
    "raw_material_id": 1,
    "warehouse_id": 1,
    "qty": 100,
    "purchase_price": 5000,
    "supplier_id": 1
  }
  ```

### 2. Produksi (Production)
Mengonversi bahan baku menjadi produk jadi menggunakan metode FIFO.
- **Endpoint**: `POST /transaction/produce` (Peran: admin, gudang)
- **Payload**:
  ```json
  {
    "product_id": 1,
    "warehouse_id": 1,
    "qty_produced": 20
  }
  ```

### 3. Penjualan (Sale)
Mencatat penjualan produk dan menghitung COGS (HPP Penjualan) secara otomatis.
- **Endpoint**: `POST /transaction/sell` (Peran: admin, sales)
- **Payload**:
  ```json
  {
    "product_id": 1,
    "warehouse_id": 1,
    "qty_sold": 5
  }
  ```

---

## 📊 Laporan & Admin
*Header: `Authorization: Bearer <token>`*

### 1. Stok Real-time
Melihat stok bahan baku dan produk di seluruh gudang.
- **Endpoint**: `GET /report/stock?warehouse_id=1`

### 2. Ringkasan Keuangan
Melihat total pembelian, HPP produksi, pendapatan, dan laba kotor riil.
- **Endpoint**: `GET /report/summary` (Peran: admin)

### 3. Ekspor Data Penjualan (Excel)
- **Endpoint**: `GET /admin/export/sales?start=2026-01-01&end=2026-12-31` (Peran: admin)
- **Tipe Konten**: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`

### 4. Log Audit
- **Endpoint**: `GET /admin/logs` (Peran: admin)
