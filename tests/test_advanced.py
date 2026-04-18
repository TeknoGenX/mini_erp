import pytest
from app import create_app
from models import db, InventoryMovement, Warehouse
import datetime

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['JWT_SECRET_KEY'] = 'ini-adalah-secret-key-yang-sangat-panjang-dan-aman-32char'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            wh = Warehouse(name="Gudang Utama")
            db.session.add(wh)
            db.session.commit()
            yield client
            db.session.remove()
            db.drop_all()

def get_admin_token(client):
    client.post('/auth/register', json={'username': 'admin', 'password': 'password', 'role': 'admin'})
    res = client.post('/auth/login', json={'username': 'admin', 'password': 'password'})
    return res.get_json()['access_token']

# =========================
# 1. TEST INVENTORY LEDGER (InventoryMovement)
# =========================
def test_inventory_ledger_recording(client):
    token = get_admin_token(client)
    headers = {'Authorization': f'Bearer {token}'}

    # Lakukan Pembelian
    rm_id = client.post('/master/raw_material', headers=headers, json={'name': 'Biji Kopi', 'unit': 'kg'}).get_json()['id']
    client.post('/transaction/purchase', headers=headers, json={
        'raw_material_id': rm_id, 'warehouse_id': 1, 'qty': 100, 'purchase_price': 5000
    })

    # Verifikasi tabel InventoryMovement secara langsung via DB (melalui app context)
    with client.application.app_context():
        movements = db.session.query(InventoryMovement).all()
        assert len(movements) == 1
        assert movements[0].movement_type == "IN"
        assert movements[0].qty == 100
        assert movements[0].reference == "purchase"

# =========================
# 2. TEST VALIDATION (require_fields)
# =========================
def test_validation_decorator(client):
    token = get_admin_token(client)
    headers = {'Authorization': f'Bearer {token}'}

    # Payload tidak lengkap (kurang field 'unit')
    res = client.post('/master/raw_material', headers=headers, json={'name': 'Material Tanpa Unit'})
    assert res.status_code == 400
    assert "Field wajib tidak ditemukan" in res.get_json()['error']

# =========================
# 3. TEST EXCEL DATE FILTER
# =========================
def test_export_sales_date_filter(client):
    token = get_admin_token(client)
    headers = {'Authorization': f'Bearer {token}'}

    # Setup Penjualan
    rm_id = client.post('/master/raw_material', headers=headers, json={'name': 'Kopi', 'unit': 'kg'}).get_json()['id']
    p_id = client.post('/master/product', headers=headers, json={'name': 'Espresso', 'price': 20000}).get_json()['id']
    client.post('/master/bom', headers=headers, json={'product_id': p_id, 'raw_material_id': rm_id, 'quantity_needed': 1})
    client.post('/transaction/purchase', headers=headers, json={'raw_material_id': rm_id, 'warehouse_id': 1, 'qty': 10, 'purchase_price': 5000})
    client.post('/transaction/produce', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_produced': 5})
    client.post('/transaction/sell', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_sold': 2})

    # Filter tanggal yang sangat jauh di masa depan (harusnya hasil kosong)
    future_date = (datetime.datetime.now() + datetime.timedelta(days=365)).strftime('%Y-%m-%d')
    res = client.get(f'/admin/export/sales?start={future_date}', headers=headers)
    
    import io
    import pandas as pd
    df = pd.read_excel(io.BytesIO(res.data))
    assert len(df) == 0  # Harus kosong karena filter tanggal

# =========================
# 4. TEST PAGINATION
# =========================
def test_production_history_pagination(client):
    token = get_admin_token(client)
    headers = {'Authorization': f'Bearer {token}'}

    # Setup data material & product
    rm_id = client.post('/master/raw_material', headers=headers, json={'name': 'Air', 'unit': 'L'}).get_json()['id']
    p_id = client.post('/master/product', headers=headers, json={'name': 'Air Gelas', 'price': 500}).get_json()['id']
    client.post('/master/bom', headers=headers, json={'product_id': p_id, 'raw_material_id': rm_id, 'quantity_needed': 0.1})
    client.post('/transaction/purchase', headers=headers, json={'raw_material_id': rm_id, 'warehouse_id': 1, 'qty': 100, 'purchase_price': 10})

    # Lakukan 12 kali produksi (per_page default = 10)
    for _ in range(12):
        client.post('/transaction/produce', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_produced': 1})

    # Cek halaman 1 (Harus ada 10 items)
    res1 = client.get('/report/productions?page=1', headers=headers)
    assert len(res1.get_json()['items']) == 10
    
    # Cek halaman 2 (Harus ada 2 items sisanya)
    res2 = client.get('/report/productions?page=2', headers=headers)
    assert len(res2.get_json()['items']) == 2
