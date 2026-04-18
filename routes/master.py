from flask import Blueprint, request, jsonify
from models import db, RawMaterial, Product, BillOfMaterial, Supplier, Warehouse
from utils import require_fields, role_required, log_activity
from sqlalchemy.exc import IntegrityError

master_bp = Blueprint('master', __name__)

# ================= WAREHOUSE =================
@master_bp.route('/warehouse', methods=['POST'])
@role_required('admin')
@require_fields('name')
def add_warehouse():
    data = request.json
    if db.session.query(Warehouse).filter_by(name=data['name']).first():
        return jsonify({"error": "Warehouse sudah ada"}), 400
    
    new_wh = Warehouse(name=data['name'], location=data.get('location'))
    db.session.add(new_wh)
    log_activity("CREATE_WAREHOUSE", f"Menambah gudang: {data['name']}")
    db.session.commit()
    return jsonify({"message": "Warehouse added", "id": new_wh.id}), 201

# ================= RAW MATERIAL =================
@master_bp.route('/raw_material', methods=['POST'])
@role_required(['admin', 'gudang'])
@require_fields('name', 'unit')
def add_raw_material():
    data = request.json

    if db.session.query(RawMaterial).filter_by(name=data['name']).first():
        return jsonify({"error": "Material sudah ada"}), 400

    new_material = RawMaterial(
        name=data['name'],
        unit=data['unit'],
        min_stock=data.get('min_stock', 5.0)
    )

    db.session.add(new_material)
    log_activity("CREATE_MATERIAL", f"Menambah material: {data['name']}")
    db.session.commit()

    return jsonify({"message": "Raw Material added", "id": new_material.id}), 201


# ================= PRODUCT =================
@master_bp.route('/product', methods=['POST'])
@role_required('admin')
@require_fields('name', 'price')
def add_product():
    data = request.json

    if db.session.query(Product).filter_by(name=data['name']).first():
        return jsonify({"error": "Product sudah ada"}), 400

    new_product = Product(
        name=data['name'],
        price=data['price'],
        min_stock=data.get('min_stock', 10.0)
    )

    db.session.add(new_product)
    log_activity("CREATE_PRODUCT", f"Menambah produk: {data['name']}")
    db.session.commit()

    return jsonify({"message": "Product added", "id": new_product.id}), 201


# ================= BOM =================
@master_bp.route('/bom', methods=['POST'])
@role_required('admin')
@require_fields('product_id', 'raw_material_id', 'quantity_needed')
def add_bom():
    data = request.json

    if data['quantity_needed'] <= 0:
        return jsonify({"error": "Quantity must be positive"}), 400

    new_bom = BillOfMaterial(
        product_id=data['product_id'],
        raw_material_id=data['raw_material_id'],
        quantity_needed=data['quantity_needed']
    )

    try:
        db.session.add(new_bom)
        db.session.commit()
        return jsonify({"message": "BOM added"}), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "BOM already exists"}), 400

# ================= SUPPLIER =================
@master_bp.route('/supplier', methods=['POST'])
@role_required(['admin', 'gudang'])
@require_fields('name')
def add_supplier():
    data = request.json
    new_supplier = Supplier(
        name=data['name'],
        contact=data.get('contact'),
        address=data.get('address')
    )
    db.session.add(new_supplier)
    db.session.commit()
    return jsonify({"message": "Supplier added", "id": new_supplier.id}), 201

@master_bp.route('/supplier', methods=['GET'])
@role_required(['admin', 'gudang', 'sales'])
def get_suppliers():
    suppliers = db.session.query(Supplier).all()
    return jsonify([{"id": s.id, "name": s.name, "contact": s.contact} for s in suppliers]), 200
