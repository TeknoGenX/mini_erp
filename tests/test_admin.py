import pytest
from app import create_app
from models import db, Warehouse, RawMaterial, Product, BillOfMaterial
import io
import pandas as pd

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
# TEST AUDIT LOGS
# =========================
def test_audit_logs(client):
    token = get_admin_token(client)
    headers = {'Authorization': f'Bearer {token}'}

    # Lakukan aksi yang memicu log (misal: tambah raw material)
    client.post('/master/raw_material', headers=headers, json={'name': 'Biji Kopi', 'unit': 'kg'})

    # Ambil log
    res = client.get('/admin/logs', headers=headers)
    assert res.status_code == 200
    logs = res.get_json()
    
    # Harus ada minimal 1 log (registrasi admin atau tambah material)
    assert len(logs) > 0
    assert any(log['action'] == "PURCHASE" or "RAW_MATERIAL" or "REGISTER" in log['action'] for log in logs)

# =========================
# TEST EXCEL EXPORT
# =========================
def test_export_sales_excel(client):
    token = get_admin_token(client)
    headers = {'Authorization': f'Bearer {token}'}

    # Setup 1 penjualan agar excel tidak kosong
    res_rm = client.post('/master/raw_material', headers=headers, json={'name': 'Kopi', 'unit': 'kg'})
    rm_id = res_rm.get_json()['id']
    res_p = client.post('/master/product', headers=headers, json={'name': 'Espresso', 'price': 20000})
    p_id = res_p.get_json()['id']
    client.post('/master/bom', headers=headers, json={'product_id': p_id, 'raw_material_id': rm_id, 'quantity_needed': 1})
    client.post('/transaction/purchase', headers=headers, json={'raw_material_id': rm_id, 'warehouse_id': 1, 'qty': 10, 'purchase_price': 5000})
    client.post('/transaction/produce', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_produced': 5})
    client.post('/transaction/sell', headers=headers, json={'product_id': p_id, 'warehouse_id': 1, 'qty_sold': 2})

    # Export Excel
    res = client.get('/admin/export/sales', headers=headers)
    assert res.status_code == 200
    assert res.mimetype == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    
    # Verifikasi isi Excel menggunakan pandas
    excel_data = io.BytesIO(res.data)
    df = pd.read_excel(excel_data)
    assert len(df) == 1
    assert df.iloc[0]['Produk'] == 'Espresso'
    assert df.iloc[0]['Qty'] == 2

# =========================
# TEST GLOBAL ERROR HANDLERS
# =========================
def test_error_handlers(client):
    # 404
    res = client.get('/endpoint/yang/tidak/ada')
    assert res.status_code == 404
    assert res.get_json()['error'] == "Endpoint tidak ditemukan"
