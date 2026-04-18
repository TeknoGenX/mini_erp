# Roadmap Pengembangan Mini ERP

Dokumen ini merinci rencana pengembangan masa depan untuk sistem Mini ERP, mulai dari peningkatan backend hingga antarmuka pengguna dan fitur cerdas lainnya.

## 🗺️ Visi Masa Depan
Menjadikan sistem ini sebagai solusi ERP yang ringan, modular, namun sangat kuat untuk bisnis manufaktur skala kecil hingga menengah.

---

## 🚀 Fase 1: Penguatan Core & Fitur Transaksi (Jangka Pendek)
*Fokus: Memperdalam fitur backend yang sudah ada.*

- [ ] **Transfer Antar Gudang**: Fitur untuk memindahkan stok material atau produk dari satu gudang ke gudang lainnya.
- [ ] **Stok Opname (Adjustment)**: Endpoint khusus untuk menyesuaikan stok sistem dengan stok fisik (beserta audit log alasan penyesuaian).
- [ ] **Notifikasi Stok Rendah**: Sistem peringatan otomatis jika stok berada di bawah `min_stock` (via Email atau integrasi Telegram).
- [ ] **Supplier Performance**: Melacak kecepatan pengiriman dan ketepatan harga dari supplier berdasarkan riwayat `MaterialBatch`.

## 🖥️ Fase 2: Visualisasi & Antarmuka Pengguna (Jangka Menengah)
*Fokus: Membangun Dashboard untuk kemudahan penggunaan.*

- [ ] **Web Dashboard (Frontend)**: Membangun antarmuka menggunakan **React.js** atau **Next.js** untuk manajemen visual.
- [ ] **Grafik Insight Bisnis**: Visualisasi tren penjualan, biaya produksi, dan laba kotor per bulan menggunakan Chart.js/D3.js.
- [ ] **Ekspor Laporan**: Fitur untuk mengunduh laporan stok dan laporan keuangan dalam format **PDF** dan **Excel**.
- [ ] **Barcode & QR Scanner**: Integrasi scanner untuk mempercepat proses input pembelian dan penjualan produk.

## 🧠 Fase 3: Kecerdasan & Otomasi (Jangka Panjang)
*Fokus: Implementasi fitur cerdas untuk efisiensi bisnis.*

- [ ] **MRP (Material Requirements Planning)**: Prediksi otomatis kapan harus membeli bahan baku berdasarkan kecepatan produksi dan tren penjualan.
- [ ] **Integrasi Akuntansi**: Sinkronisasi otomatis ke sistem akuntansi eksternal atau modul General Ledger yang lebih mendalam.
- [ ] **Multi-Currency**: Dukungan untuk transaksi pembelian material menggunakan mata uang asing.
- [ ] **Mobile App for Warehouse**: Aplikasi mobile khusus staf gudang untuk melakukan scan barang masuk dan keluar di lapangan.

## ⚙️ Fase 4: Skalabilitas & Infrastruktur
*Fokus: Kesiapan sistem untuk skala yang lebih besar.*

- [ ] **PostgreSQL Migration**: Migrasi dari SQLite ke PostgreSQL untuk mendukung konkurensi data yang lebih tinggi.
- [ ] **Dockerization**: Menyediakan file `docker-compose.yml` untuk deployment yang lebih mudah dan konsisten.
- [ ] **Caching Layer**: Menggunakan Redis untuk mempercepat response endpoint laporan yang berat.
- [ ] **CI/CD Pipeline**: Implementasi pengujian otomatis dan deployment otomatis menggunakan GitHub Actions.

---

## 🤝 Kontribusi
Jika Anda memiliki ide atau permintaan fitur, silakan buat *issue* atau kirimkan *pull request* untuk membantu kami menyempurnakan roadmap ini!
