from flask import Blueprint, request, jsonify
from models import db, RawMaterial, Product, BillOfMaterial, Supplier
from utils import require_fields, role_required
from sqlalchemy.exc import IntegrityError

master_bp = Blueprint('master', __name__)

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
        stock=data.get('stock', 0.0),
        min_stock=data.get('min_stock', 10.0)
    )

    db.session.add(new_product)
    db.session.commit()

    return jsonify({"message": "Product added", "id": new_product.id}), 201


# ================= BOM =================
@master_bp.route('/bom', methods=['POST'])
@role_required('admin')
@require_fields('product_id', 'raw_material_id', 'quantity_needed')
def add_bom():
    data = request.json

    if data['quantity_needed'] <= 0:
        return jsonify({"error": "Quantity must be greater than 0"}), 400

    new_bom = BillOfMaterial(
        product_id=data['product_id'],
        raw_material_id=data['raw_material_id'],
        quantity_needed=data['quantity_needed']
    )

    try:
        db.session.add(new_bom)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "BOM sudah ada"}), 400

    return jsonify({"message": "BOM entry added"}), 201


# ================= SUPPLIER =================
@master_bp.route('/supplier', methods=['POST', 'GET'])
@role_required(['admin', 'gudang'])
def handle_supplier():

    if request.method == 'POST':
        data = request.json

        if not data or 'name' not in data:
            return jsonify({"error": "Nama supplier wajib diisi"}), 400

        new_supplier = Supplier(
            name=data['name'],
            contact=data.get('contact', ''),
            address=data.get('address', '')
        )

        db.session.add(new_supplier)
        db.session.commit()

        return jsonify({
            "message": "Supplier berhasil ditambahkan",
            "id": new_supplier.id
        }), 201

    elif request.method == 'GET':
        suppliers = db.session.query(Supplier).limit(100).all()

        return jsonify([
            {
                "id": s.id,
                "name": s.name,
                "contact": s.contact,
                "address": s.address
            }
            for s in suppliers
        ])