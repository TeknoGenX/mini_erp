import pytest
from app import app, db


# =========================
# FIXTURE
# =========================
@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['JWT_SECRET_KEY'] = 'test-secret-key'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.session.remove()
            db.drop_all()


# =========================
# HELPER
# =========================
def register(client, username, password, role):
    return client.post('/auth/register', json={
        'username': username,
        'password': password,
        'role': role
    })


def login(client, username, password):
    return client.post('/auth/login', json={
        'username': username,
        'password': password
    })


def get_token(client):
    register(client, 'admin', 'password', 'admin')
    res = login(client, 'admin', 'password')
    return res.get_json()['access_token']


def auth_header(token):
    return {'Authorization': f'Bearer {token}'}


# =========================
# AUTH TEST
# =========================
def test_register_login(client):
    res = register(client, 'user1', 'password', 'gudang')
    assert res.status_code == 201

    res = login(client, 'user1', 'password')
    assert res.status_code == 200
    assert 'access_token' in res.get_json()


# =========================
# BOM + PRODUCTION FLOW
# =========================
def test_bom_flow(client):
    token = get_token(client)
    headers = auth_header(token)

    client.post('/master/raw_material', headers=headers, json={
        'name': 'Sugar', 'unit': 'kg'
    })

    client.post('/transaction/purchase', headers=headers, json={
        'raw_material_id': 1,
        'qty': 10,
        'purchase_price': 5000
    })

    client.post('/master/product', headers=headers, json={
        'name': 'Candy', 'price': 1000
    })

    client.post('/master/bom', headers=headers, json={
        'product_id': 1,
        'raw_material_id': 1,
        'quantity_needed': 0.5
    })

    res = client.post('/transaction/produce', headers=headers, json={
        'product_id': 1,
        'qty_produced': 10
    })

    assert res.status_code == 200

    res = client.get('/report/stock', headers=headers)
    data = res.get_json()

    assert float(data['raw_materials'][0]['total_stock']) == 5.0
    assert float(data['products'][0]['stock']) == 10.0


# =========================
# INSUFFICIENT STOCK
# =========================
def test_insufficient_stock(client):
    token = get_token(client)
    headers = auth_header(token)

    client.post('/master/raw_material', headers=headers, json={
        'name': 'Sugar', 'unit': 'kg'
    })

    client.post('/transaction/purchase', headers=headers, json={
        'raw_material_id': 1,
        'qty': 2,
        'purchase_price': 5000
    })

    client.post('/master/product', headers=headers, json={
        'name': 'Candy', 'price': 1000
    })

    client.post('/master/bom', headers=headers, json={
        'product_id': 1,
        'raw_material_id': 1,
        'quantity_needed': 1
    })

    res = client.post('/transaction/produce', headers=headers, json={
        'product_id': 1,
        'qty_produced': 3
    })

    assert res.status_code == 400
    assert "tidak cukup" in res.get_json()['error'].lower()


# =========================
# RBAC TEST
# =========================
def test_rbac(client):
    register(client, 'staff', 'password', 'gudang')
    res = login(client, 'staff', 'password')

    token = res.get_json()['access_token']
    headers = auth_header(token)

    res = client.post('/master/product', headers=headers, json={
        'name': 'Forbidden', 'price': 999
    })

    assert res.status_code == 403


# =========================
# SUPPLIER
# =========================
def test_supplier(client):
    token = get_token(client)
    headers = auth_header(token)

    res = client.post('/master/supplier', headers=headers, json={
        'name': 'Supplier A',
        'contact': '08123'
    })

    assert res.status_code == 201

    res = client.get('/master/supplier', headers=headers)
    data = res.get_json()

    assert len(data) == 1
    assert data[0]['name'] == 'Supplier A'


# =========================
# FINANCIAL REPORT
# =========================
def test_financial_report(client):
    token = get_token(client)
    headers = auth_header(token)

    client.post('/master/supplier', headers=headers, json={'name': 'Supplier A'})
    client.post('/master/raw_material', headers=headers, json={'name': 'Kopi', 'unit': 'kg'})

    client.post('/transaction/purchase', headers=headers, json={
        'raw_material_id': 1,
        'supplier_id': 1,
        'qty': 10,
        'purchase_price': 5000
    })

    client.post('/master/product', headers=headers, json={
        'name': 'Americano', 'price': 15000
    })

    client.post('/master/bom', headers=headers, json={
        'product_id': 1,
        'raw_material_id': 1,
        'quantity_needed': 0.1
    })

    client.post('/transaction/produce', headers=headers, json={
        'product_id': 1,
        'qty_produced': 20
    })

    client.post('/transaction/sell', headers=headers, json={
        'product_id': 1,
        'qty_sold': 5
    })

    res = client.get('/report/summary', headers=headers)
    data = res.get_json()['financial_summary']

    assert float(data['total_purchase_cost']) == 50000.0
    assert float(data['total_production_hpp']) == 10000.0
    assert float(data['total_sales_revenue']) == 75000.0
    assert float(data['estimated_gross_profit']) == 65000.0