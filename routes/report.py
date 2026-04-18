from flask import Blueprint, request, jsonify
from models import db, RawMaterial, Product, Production, MaterialBatch, Sale
from utils import role_required
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from sqlalchemy.orm import joinedload
from sqlalchemy.exc import SQLAlchemyError

report_bp = Blueprint('report', __name__)

# ================= STOCK =================
@report_bp.route('/stock', methods=['GET'])
@jwt_required()
def get_stock():
    warehouse_id = request.args.get('warehouse_id', type=int)
    
    materials = db.session.query(RawMaterial).limit(100).all()
    products = db.session.query(Product).limit(100).all()

    return jsonify({
        "raw_materials": [
            {
                "id": m.id,
                "name": m.name,
                "total_stock": m.get_total_stock(warehouse_id),
                "unit": m.unit
            } for m in materials
        ],
        "products": [
            {
                "id": p.id,
                "name": p.name,
                "stock": p.get_total_stock(warehouse_id)
            } for p in products
        ]
    })


# ================= PRODUCTION =================
@report_bp.route('/productions', methods=['GET'])
@jwt_required()
def get_productions():
    page = request.args.get('page', 1, type=int)

    pagination = db.session.query(Production) \
        .options(joinedload(Production.product)) \
        .order_by(Production.date.desc()) \
        .paginate(page=page, per_page=10, error_out=False)

    return jsonify({
        "items": [
            {
                "id": p.id,
                "product_name": p.product.name,
                "quantity": p.quantity_produced,
                "total_hpp": p.total_production_cost,
                "date": p.date.isoformat()
            }
            for p in pagination.items
        ],
        "total": pagination.total
    })


# ================= SUMMARY =================
@report_bp.route('/summary', methods=['GET'])
@jwt_required()
@role_required(['admin'])
def get_summary_report():
    try:
        total_purchase = db.session.query(
            func.sum(MaterialBatch.purchase_price * MaterialBatch.initial_qty)
        ).scalar() or 0.0

        total_hpp_production = db.session.query(
            func.sum(Production.total_production_cost)
        ).scalar() or 0.0

        total_sales = db.session.query(
            func.sum(Sale.total_price)
        ).scalar() or 0.0

        total_cogs_sold = db.session.query(
            func.sum(Sale.total_cogs)
        ).scalar() or 0.0

        gross_profit = float(total_sales) - float(total_cogs_sold)

        return jsonify({
            "financial_summary": {
                "total_purchase_cost": float(total_purchase),
                "total_production_hpp": float(total_hpp_production),
                "total_sales_revenue": float(total_sales),
                "total_cogs_sold": float(total_cogs_sold),
                "estimated_gross_profit": float(gross_profit)
            },
            "status": "success"
        }), 200

    except SQLAlchemyError as e:
        return jsonify({
            "error": "Database error",
            "details": str(e)
        }), 500
