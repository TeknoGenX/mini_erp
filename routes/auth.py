from flask import Blueprint, request, jsonify
from models import db, User
from utils import require_fields, log_activity
from flask_jwt_extended import create_access_token
import time

auth_bp = Blueprint('auth', __name__)

# ================= REGISTER =================
@auth_bp.route('/register', methods=['POST'])
@require_fields('username', 'password')
def register():
    data = request.json

    if db.session.query(User).filter_by(username=data['username']).first():
        return jsonify({"error": "Username sudah terdaftar"}), 400

    if len(data['password']) < 6:
        return jsonify({"error": "Password minimal 6 karakter"}), 400

    new_user = User(
        username=data['username'],
        role=data.get('role', 'gudang')
    )

    new_user.set_password(data['password'])

    db.session.add(new_user)
    log_activity("REGISTER", f"User {data['username']} terdaftar")
    db.session.commit()

    return jsonify({"message": "User berhasil didaftarkan"}), 201


# ================= LOGIN =================
@auth_bp.route('/login', methods=['POST'])
@require_fields('username', 'password')
def login():
    data = request.json

    user = db.session.query(User).filter_by(username=data['username']).first()

    time.sleep(1)  # basic anti brute force

    if user and user.check_password(data['password']):
        log_activity("LOGIN", f"User {data['username']} masuk", user_id=user.id)
        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={"role": user.role}
        )

        return jsonify({
            "access_token": access_token,
            "role": user.role
        }), 200

    return jsonify({"error": "Username atau password salah"}), 401