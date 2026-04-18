from flask import Blueprint, jsonify, send_file, request
from models import db, AuditLog, Sale
from utils import role_required
import pandas as pd
from io import BytesIO
from datetime import datetime
from sqlalchemy.orm import joinedload

admin_bp = Blueprint('admin', __name__)

# ================= AUDIT LOG =================
@admin_bp.route('/admin/logs', methods=['GET'])
@role_required('admin')
def get_audit_logs():
    logs = db.session.query(AuditLog) \
        .order_by(AuditLog.timestamp.desc()) \
        .limit(1000) \
        .all()

    return jsonify([{
        "id": l.id,
        "user": l.user_rel.username if l.user_rel else "System",
        "action": l.action,
        "details": l.details,
        "time": l.timestamp.isoformat()
    } for l in logs])


# ================= EXPORT SALES =================
@admin_bp.route('/admin/export/sales', methods=['GET'])
@role_required('admin')
def export_sales_excel():

    start = request.args.get('start')
    end = request.args.get('end')

    query = db.session.query(Sale).options(
        joinedload(Sale.product),
        joinedload(Sale.user)
    )

    if start:
        query = query.filter(Sale.date >= start)
    if end:
        query = query.filter(Sale.date <= end)

    sales = query.all()

    data = [{
        "Tanggal": s.date.strftime('%Y-%m-%d %H:%M'),
        "Produk": s.product.name,
        "Qty": s.quantity_sold,
        "Total Harga": s.total_price,
        "Kasir": s.user.username if s.user else "N/A"
    } for s in sales]

    df = pd.DataFrame(data)

    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Penjualan')

    output.seek(0)

    filename = f"Laporan_Penjualan_{datetime.now().strftime('%Y%m%d')}.xlsx"

    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )