from flask import Flask, jsonify
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
import os

from models import db
import models  # WAJIB load semua model

migrate = Migrate()
jwt = JWTManager()

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # ================= CONFIG =================
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = \
        'sqlite:///' + os.path.join(app.instance_path, 'erp.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # JWT config
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'default-super-secret-key-erp-32-characters-long')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = 3600  # 1 jam

    os.makedirs(app.instance_path, exist_ok=True)

    # ================= INIT =================
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # ================= ROUTES =================
    from routes.auth import auth_bp
    from routes.master import master_bp
    from routes.transaction import transaction_bp
    from routes.report import report_bp

    # optional (kalau kamu punya admin_bp)
    try:
        from routes.admin import admin_bp
        app.register_blueprint(admin_bp)
    except:
        pass

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(master_bp, url_prefix='/master')
    app.register_blueprint(transaction_bp, url_prefix='/transaction')
    app.register_blueprint(report_bp, url_prefix='/report')

    # ================= ERROR HANDLER =================
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Endpoint tidak ditemukan"}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Internal server error"}), 500

    return app

app = create_app()