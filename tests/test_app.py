import pytest
from app import create_app
from models import db, Warehouse

# =========================
# FIXTURE
# =========================
@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['JWT_SECRET_KEY'] = 'ini-adalah-secret-key-yang-sangat-panjang-dan-aman-32char'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Setup Warehouse Default (ID: 1)
            wh = Warehouse(name="Gudang Pusat", location="Jakarta")
            db.session.add(wh)
            db.session.commit()
            yield client
            db.session.remove()
            db.drop_all()

# =========================
# HELPER
# =========================
def register_and_login(client, role='admin', username='admin'):
    client.post('/auth/register', json={'username': username, 'password': 'password', 'role': role})
    res = client.post('/auth/login', json={'username': username, 'password': 'password'})
    return res.get_json()['access_token']

def auth_header(token):
    return {'Authorization': f'Bearer {token}'}

# =========================
# 1. AUTH & RBAC TESTS
# =========================

def test_auth_and_rbac(client):
    # Register & Login
    client.post('/auth/register', json={'username': 'kasir1', 'password': 'password', 'role': 'sales'})
    res = client.post('/auth/login', json={'username': 'kasir1', 'password': 'password'})
    token = res.get_json()['access_token']
    headers = auth_header(token)

    # Test RBAC: Sales tidak boleh tambah warehouse
    res = client.post('/master/warehouse', headers=headers, json={'name': 'Gudang Ilegal'})
    assert res.status_code == 403

    # Test RBAC: Sales boleh lihat stok
    res = client.get('/report/stock', headers=headers)
    assert res.status_code == 200

# =========================
# 2. MASTER DATA TESTS
# =========================

def test_master_data_management(client):
    token = register_and_login(client)
    headers = auth_header(token)

    # Warehouse
    res = client.post('/master/warehouse', headers=headers, json={'name': 'Gudang Cabang'})
    assert res.status_code == 201
    wh_id = res.get_json()['id']

    # Duplicate Warehouse (Should Fail)
    res = client.post('/master/warehouse', headers=headers, json={'name': 'Gudang Cabang'})
    assert res.status_code == 400

    # Supplier
    client.post('/master/supplier', headers=headers, json={'name': 'PT. Maju Mundur', 'contact': '0812'})
    res = client.get('/master/supplier', headers=headers)
    assert len(res.get_json()) == 1
    assert res.get_json()[0]['name'] == 'PT. Maju Mundur'

# =========================
# 3. MULTI-WAREHOUSE ISOLATION
# =========================

def test_warehouse_isolation(client):
    token = register_and_login(client)
    headers = auth_header(token)

    # Buat Gudang B (ID: 2)
    res_wh = client.post('/master/warehouse', headers=headers, json={'name': 'Gudang B'})
    wh_b_id = res_wh.get_json()['id']

    # Tambah Material
    res_rm = client.post('/master/raw_material', headers=headers, json={'name': 'Biji Kopi', 'unit': 'kg'})
    rm_id = res_rm.get_json()['id']

    # Purchase ke Gudang Pusat (ID: 1)
    client.post('/transaction/purchase', headers=headers, json={
        'raw_material_id': rm_id, 'warehouse_id': 1, 'qty': 50, 'purchase_price': 1000
    })

    # Cek Stok di Gudang Pusat (Harus 50)
    res = client.get(f'/report/stock?warehouse_id=1', headers=headers)
    assert float(res.get_json()['raw_materials'][0]['total_stock']) == 50.0

    # Cek Stok di Gudang B (Harus 0)
    res = client.get(f'/report/stock?warehouse_id={wh_b_id}', headers=headers)
    assert float(res.get_json()['raw_materials'][0]['total_stock']) == 0.0

# =========================
# 4. CORE ERP LOGIC (FIFO, COGS, PROFIT)
# =========================

def test_full_erp_workflow(client):
    token = register_and_login(client)
    headers = auth_header(token)

    # 1. Setup Material & Product
    rm_id = client.post('/master/raw_material', headers=headers, json={'name': 'Susu', 'unit': 'L'}).get_json()['id']
    p_id = client.post('/master/product', headers=headers, json={'name': 'Latte', 'price': 20000}).get_json()['id']
    client.post('/master/bom', headers=headers, json={'product_id': p_id, 'raw_material_id': rm_id, 'quantity_needed': 0.2})

    # 2. Pembelian Batch 1 (Murah): 10L @ 10.000
    client.post('/transaction/purchase', headers=headers, json={'raw_material_id': rm_id, 'warehouse_id': 1, 'qty': 10, 'purchase_price': 10000})

    # 3. Pembelian Batch 2 (Mahal): 10L @ 20.000
    client.post('/transaction/purchase', headers=headers, json={'raw_material_id': rm_id, 'warehouse_id': 1, 'qty': 10, 'purchase_price': 20000})

    # 4. Produksi 60 unit (Butuh 12L)
    # Konsumsi FIFO: 10L (Batch 1) + 2L (Batch 2)
    # Total HPP Produksi = (10 * 10.000) + (2 * 20.000) = 100.000 + 40.000 = 140.000
    # HPP per unit = 140.000 / 60 = 2.333,33
    res_prod = client.post('/transaction/produce', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_produced': 60})
    assert res_prod.status_code == 200
    assert float(res_prod.get_json()['cost']) == 140000.0

    # 5. Penjualan 10 unit
    # Revenue = 10 * 20.000 = 200.000
    # COGS = 10 * 2.333,33 = 23.333,33
    res_sale = client.post('/transaction/sell', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_sold': 10})
    assert res_sale.status_code == 200
    assert float(res_sale.get_json()['total_price']) == 200000.0

    # 6. Cek Laporan
    res_rpt = client.get('/report/summary', headers=headers)
    summary = res_rpt.get_json()['financial_summary']
    assert float(summary['total_production_hpp']) == 140000.0
    assert float(summary['total_sales_revenue']) == 200000.0
    # COGS dibulatkan karena numeric di DB
    assert round(float(summary['total_cogs_sold']), 1) == 23333.3

# =========================
# 5. EDGE CASES & ERRORS
# =========================

def test_error_scenarios(client):
    token = register_and_login(client)
    headers = auth_header(token)

    # Sell Out of Stock
    p_id = client.post('/master/product', headers=headers, json={'name': 'Kopi Hitam', 'price': 5000}).get_json()['id']
    res = client.post('/transaction/sell', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_sold': 1})
    assert res.status_code == 400
    assert "Stok tidak mencukupi" in res.get_json()['error']

    # Production without BOM
    p2_id = client.post('/master/product', headers=headers, json={'name': 'Teh', 'price': 3000}).get_json()['id']
    res = client.post('/transaction/produce', headers=headers, json={'product_id': p2_id, 'warehouse_id': 1, 'qty_produced': 1})
    assert res.status_code == 400
    assert "BOM belum didefinisikan" in res.get_json()['error']

# =========================
# 6. HISTORY REPORTS
# =========================

def test_reports_history(client):
    token = register_and_login(client)
    headers = auth_header(token)

    # Setup 1 produksi
    rm_id = client.post('/master/raw_material', headers=headers, json={'name': 'Air', 'unit': 'L'}).get_json()['id']
    p_id = client.post('/master/product', headers=headers, json={'name': 'Air Mineral', 'price': 1000}).get_json()['id']
    client.post('/master/bom', headers=headers, json={'product_id': p_id, 'raw_material_id': rm_id, 'quantity_needed': 1})
    client.post('/transaction/purchase', headers=headers, json={'raw_material_id': rm_id, 'warehouse_id': 1, 'qty': 10, 'purchase_price': 100})
    client.post('/transaction/produce', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_produced': 5})

    # Cek riwayat produksi
    res = client.get('/report/productions', headers=headers)
    assert res.status_code == 200
    assert len(res.get_json()['items']) == 1
    assert res.get_json()['items'][0]['product_name'] == 'Air Mineral'
