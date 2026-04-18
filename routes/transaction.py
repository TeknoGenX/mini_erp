from flask import Blueprint, request, jsonify
from models import db, RawMaterial, Product, MaterialBatch, Production, Sale, BillOfMaterial, InventoryMovement, ProductStock, Warehouse
from utils import require_fields, role_required, log_activity
from flask_jwt_extended import get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from datetime import datetime, timezone

transaction_bp = Blueprint('transaction', __name__)

# ================= PRODUCTION =================
@transaction_bp.route('/produce', methods=['POST'])
@role_required(['admin', 'gudang'])
@require_fields('product_id', 'qty_produced', 'warehouse_id')
def produce_product():
    data = request.json
    product_id = data['product_id']
    qty_produced = data['qty_produced']
    warehouse_id = data['warehouse_id']
    current_user_id = get_jwt_identity()

    if qty_produced <= 0:
        return jsonify({"error": "Invalid quantity"}), 400

    try:
        warehouse = db.session.get(Warehouse, warehouse_id)
        if not warehouse:
            return jsonify({"error": "Warehouse tidak ditemukan"}), 404

        product = db.session.query(Product).with_for_update().filter_by(id=product_id).first()
        if not product:
            return jsonify({"error": "Product not found"}), 404

        boms = db.session.query(BillOfMaterial).filter_by(product_id=product_id).all()
        if not boms:
            return jsonify({"error": "BOM belum didefinisikan"}), 400

        total_production_cost = 0.0

        for item in boms:
            needed_qty = item.quantity_needed * qty_produced

            # Ambil dari warehouse yang sama
            batches = db.session.query(MaterialBatch).filter(
                MaterialBatch.raw_material_id == item.raw_material_id,
                MaterialBatch.warehouse_id == warehouse_id,
                MaterialBatch.remaining_qty > 0
            ).order_by(MaterialBatch.arrival_date.asc()).with_for_update().all()

            if not batches:
                return jsonify({"error": f"Batch material {item.raw_material_id} tidak tersedia di warehouse ini"}), 400

            temp_needed = needed_qty

            for batch in batches:
                if temp_needed <= 0:
                    break

                take_qty = min(batch.remaining_qty, temp_needed)

                total_production_cost += float(take_qty) * float(batch.purchase_price)
                batch.remaining_qty -= take_qty
                temp_needed -= take_qty

            if temp_needed > 0:
                return jsonify({"error": f"Stock bahan baku {item.raw_material_id} tidak cukup di warehouse ini"}), 400
            
            # LEDGER: Record Raw Material OUT
            move_out = InventoryMovement(
                warehouse_id=warehouse_id,
                material_id=item.raw_material_id,
                movement_type="OUT",
                qty=needed_qty,
                reference=f"production_of_product_{product_id}"
            )
            db.session.add(move_out)

        # Update Product Stock in Warehouse
        p_stock = db.session.query(ProductStock).filter_by(
            product_id=product_id, 
            warehouse_id=warehouse_id
        ).with_for_update().first()
        
        if not p_stock:
            p_stock = ProductStock(product_id=product_id, warehouse_id=warehouse_id, qty=0)
            db.session.add(p_stock)
        
        p_stock.qty += qty_produced
        product.last_hpp = total_production_cost / qty_produced if qty_produced > 0 else 0

        production_log = Production(
            product_id=product_id,
            warehouse_id=warehouse_id,
            quantity_produced=qty_produced,
            total_production_cost=total_production_cost,
            user_id=int(current_user_id) if current_user_id else None
        )
        db.session.add(production_log)

        # LEDGER: Record Product IN
        move_in = InventoryMovement(
            warehouse_id=warehouse_id,
            product_id=product_id,
            movement_type="IN",
            qty=qty_produced,
            reference="production"
        )
        db.session.add(move_in)

        log_activity(
            "PRODUCTION",
            f"Produksi {qty_produced} unit {product.name} di {warehouse.name}",
            user_id=current_user_id
        )

        db.session.commit()

        return jsonify({
            "message": f"Produksi {qty_produced} {product.name} berhasil",
            "cost": total_production_cost
        }), 200

    except SQLAlchemyError as e:
        db.session.rollback()
        return jsonify({"error": "Database transaction error", "details": str(e)}), 500


# ================= PURCHASE =================
@transaction_bp.route('/purchase', methods=['POST'])
@role_required(['admin', 'gudang'])
@require_fields('raw_material_id', 'qty', 'purchase_price', 'warehouse_id')
def purchase_material():
    data = request.json
    raw_material_id = data['raw_material_id']
    qty = data['qty']
    purchase_price = data['purchase_price']
    warehouse_id = data['warehouse_id']
    supplier_id = data.get('supplier_id')
    current_user_id = get_jwt_identity()

    try:
        warehouse = db.session.get(Warehouse, warehouse_id)
        if not warehouse:
            return jsonify({"error": "Warehouse tidak ditemukan"}), 404

        material = db.session.get(RawMaterial, raw_material_id)
        if not material:
            return jsonify({"error": "Material tidak ditemukan"}), 404

        batch = MaterialBatch(
            raw_material_id=raw_material_id,
            warehouse_id=warehouse_id,
            supplier_id=supplier_id,
            initial_qty=qty,
            remaining_qty=qty,
            purchase_price=purchase_price,
            arrival_date=datetime.now(timezone.utc)
        )
        db.session.add(batch)

        # LEDGER: Record Raw Material IN
        movement = InventoryMovement(
            warehouse_id=warehouse_id,
            material_id=raw_material_id,
            movement_type="IN",
            qty=qty,
            reference="purchase"
        )
        db.session.add(movement)

        db.session.commit()

        log_activity(
            "PURCHASE",
            f"Pembelian {qty} {material.unit} {material.name} ke {warehouse.name}",
            user_id=current_user_id
        )

        return jsonify({"message": "Pembelian berhasil dicatat"}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ================= SELL =================
@transaction_bp.route('/sell', methods=['POST'])
@role_required(['admin', 'sales'])
@require_fields('product_id', 'qty_sold', 'warehouse_id')
def sell_product():
    data = request.json
    product_id = data['product_id']
    qty_sold = data['qty_sold']
    warehouse_id = data['warehouse_id']
    current_user_id = get_jwt_identity()

    try:
        warehouse = db.session.get(Warehouse, warehouse_id)
        if not warehouse:
            return jsonify({"error": "Warehouse tidak ditemukan"}), 404

        product = db.session.query(Product).filter_by(id=product_id).first()
        if not product:
            return jsonify({"error": "Produk tidak ditemukan"}), 404

        p_stock = db.session.query(ProductStock).filter_by(
            product_id=product_id, 
            warehouse_id=warehouse_id
        ).with_for_update().first()

        if not p_stock or p_stock.qty < qty_sold:
            return jsonify({"error": f"Stok tidak mencukupi di warehouse {warehouse.name}"}), 400

        total_price = float(product.price) * float(qty_sold)
        total_cogs = float(product.last_hpp) * float(qty_sold)
        
        p_stock.qty -= qty_sold
        
        sale = Sale(
            product_id=product_id,
            warehouse_id=warehouse_id,
            user_id=int(current_user_id) if current_user_id else None,
            quantity_sold=qty_sold,
            total_price=total_price,
            total_cogs=total_cogs
        )
        db.session.add(sale)

        # LEDGER: Record Product OUT
        movement = InventoryMovement(
            warehouse_id=warehouse_id,
            product_id=product_id,
            movement_type="OUT",
            qty=qty_sold,
            reference="sale"
        )
        db.session.add(movement)

        db.session.commit()

        log_activity(
            "SALE",
            f"Penjualan {qty_sold} unit {product.name} dari {warehouse.name}",
            user_id=current_user_id
        )

        return jsonify({"message": "Penjualan berhasil", "total_price": total_price}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
