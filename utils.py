from flask import request, jsonify
from functools import wraps
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import SQLAlchemyError
from models import db, User, AuditLog, MaterialBatch
from datetime import datetime, timezone


# =========================
# VALIDATION DECORATOR
# =========================
def require_fields(*fields):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            data = request.get_json(silent=True)

            if not data:
                return jsonify({"error": "Payload JSON diperlukan"}), 400

            missing = [f for f in fields if f not in data]
            if missing:
                return jsonify({
                    "error": f"Field wajib tidak ditemukan: {', '.join(missing)}"
                }), 400

            return fn(*args, **kwargs)
        return decorator
    return wrapper


# =========================
# ROLE BASED ACCESS CONTROL
# =========================
def role_required(role_names):
    if isinstance(role_names, str):
        role_names = [role_names]

    def wrapper(fn):
        @wraps(fn)
        @jwt_required()
        def decorator(*args, **kwargs):
            try:
                current_user_id = get_jwt_identity()
                # Use db.session.get for modern SQLAlchemy
                user = db.session.get(User, int(current_user_id))

                if not user:
                    return jsonify({"error": "User tidak ditemukan"}), 401

                if user.role not in role_names:
                    return jsonify({
                        "error": f"Akses ditolak. Dibutuhkan role: {role_names}"
                    }), 403

                return fn(*args, **kwargs)

            except (ValueError, TypeError):
                return jsonify({"error": "Invalid user identity"}), 401
            except Exception as e:
                return jsonify({"error": f"Internal error: {str(e)}"}), 500

        return decorator
    return wrapper


# =========================
# AUDIT LOG
# =========================
def log_activity(action, details=None, user_id=None):
    """
    Logging aktivitas sistem (tidak commit, ikut transaksi utama)
    """
    try:
        if not user_id:
            try:
                user_id = get_jwt_identity()
            except:
                user_id = None

        log = AuditLog(
            user_id=int(user_id) if user_id else None,
            action=action,
            details=details,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent'),
            timestamp=datetime.now(timezone.utc)
        )

        db.session.add(log)

    except Exception as e:
        print(f"[WARNING] Audit log gagal: {e}")


# =========================
# FIFO CONSUMPTION (CORE ERP)
# =========================
class InsufficientStockError(Exception):
    pass


def consume_material_fifo(material_id, qty_needed):
    """
    FIFO consumption untuk bahan baku
    RETURN: total_cost
    """

    try:
        batches = (
            db.session.query(MaterialBatch)
            .filter(
                MaterialBatch.raw_material_id == material_id,
                MaterialBatch.remaining_qty > 0
            )
            .order_by(MaterialBatch.arrival_date.asc())
            .with_for_update()
            .all()
        )

        if not batches:
            raise InsufficientStockError("Batch tidak tersedia")

        total_cost = 0
        remaining = qty_needed

        for batch in batches:
            if remaining <= 0:
                break

            take_qty = min(batch.remaining_qty, remaining)

            batch.remaining_qty -= take_qty
            remaining -= take_qty

            total_cost += float(take_qty) * float(batch.purchase_price)

        if remaining > 0:
            raise InsufficientStockError("Stock bahan baku tidak cukup")

        return total_cost

    except SQLAlchemyError as e:
        raise Exception(f"Database error: {str(e)}")