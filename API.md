# Dokumentasi API Mini ERP

Dokumentasi ini merinci semua endpoint API yang tersedia dalam sistem Mini ERP. Semua request dan response menggunakan format **JSON**.

## 🔐 Autentikasi

### 1. Register Pengguna
Mendaftarkan pengguna baru ke sistem.
- **Endpoint**: `POST /auth/register`
- **Body**:
  ```json
  {
    "username": "user123",
    "password": "password123",
    "role": "admin" // Pilihan: admin, gudang, sales
  }
  ```

### 2. Login
Mendapatkan token JWT untuk akses API.
- **Endpoint**: `POST /auth/login`
- **Body**:
  ```json
  {
    "username": "user123",
    "password": "password123"
  }
  ```
- **Response Success**:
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
- **Endpoint**: `POST /master/warehouse` (Role: admin)
- **Body**: `{"name": "Gudang Utama", "location": "Jakarta"}`

### 2. Tambah Material (Bahan Baku)
- **Endpoint**: `POST /master/raw_material` (Role: admin, gudang)
- **Body**: `{"name": "Kopi", "unit": "kg", "min_stock": 10}`

### 3. Tambah Produk Jadi
- **Endpoint**: `POST /master/product` (Role: admin)
- **Body**: `{"name": "Espresso", "price": 25000}`

### 4. Definisi BOM (Bill of Material)
Menentukan kebutuhan bahan baku untuk 1 unit produk.
- **Endpoint**: `POST /master/bom` (Role: admin)
- **Body**:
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
- **Endpoint**: `POST /transaction/purchase` (Role: admin, gudang)
- **Body**:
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
- **Endpoint**: `POST /transaction/produce` (Role: admin, gudang)
- **Body**:
  ```json
  {
    "product_id": 1,
    "warehouse_id": 1,
    "qty_produced": 20
  }
  ```

### 3. Penjualan (Sale)
Mencatat penjualan produk dan menghitung COGS (HPP) secara otomatis.
- **Endpoint**: `POST /transaction/sell` (Role: admin, sales)
- **Body**:
  ```json
  {
    "product_id": 1,
    "warehouse_id": 1,
    "qty_sold": 5
  }
  ```

---

## 📊 Laporan
*Header: `Authorization: Bearer <token>`*

### 1. Stok Real-time
Melihat stok bahan baku dan produk di seluruh gudang.
- **Endpoint**: `GET /report/stock`
- **Response**: List material dan produk beserta jumlah stoknya.

### 2. Ringkasan Keuangan
Melihat total pembelian, HPP produksi, pendapatan, dan laba kotor riil.
- **Endpoint**: `GET /report/summary` (Role: admin)
- **Response Success**:
  ```json
  {
    "financial_summary": {
      "total_purchase_cost": 500000,
      "total_production_hpp": 100000,
      "total_sales_revenue": 125000,
      "total_cogs_sold": 25000,
      "estimated_gross_profit": 100000
    }
  }
  ```

### 3. Riwayat Produksi
- **Endpoint**: `GET /report/productions?page=1`
- **Response**: List aktivitas produksi dengan pagination.
