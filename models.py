from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import Numeric, func
from sqlalchemy.orm import declared_attr

db = SQLAlchemy()

# =========================
# BASE MIXIN
# =========================
class TimestampMixin:
    @declared_attr
    def created_at(cls):
        return db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    
    @declared_attr
    def updated_at(cls):
        return db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))


# =========================
# USER
# =========================
class User(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='gudang')

    productions = db.relationship('Production', backref='user', lazy='selectin')
    sales = db.relationship('Sale', backref='user', lazy='selectin')
    audit_logs = db.relationship('AuditLog', backref='user_rel', lazy='selectin')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# =========================
# AUDIT LOG
# =========================
class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='SET NULL'), index=True)
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(50))
    user_agent = db.Column(db.String(200))
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)


# =========================
# WAREHOUSE
# =========================
class Warehouse(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True, index=True)
    location = db.Column(db.String(200))

    batches = db.relationship('MaterialBatch', backref='warehouse', lazy='selectin')
    product_stocks = db.relationship('ProductStock', backref='warehouse', lazy='selectin')


# =========================
# SUPPLIER
# =========================
class Supplier(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    contact = db.Column(db.String(100))
    address = db.Column(db.Text)

    batches = db.relationship('MaterialBatch', backref='supplier', lazy='selectin', cascade="all, delete-orphan")


# =========================
# RAW MATERIAL
# =========================
class RawMaterial(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    unit = db.Column(db.String(20), nullable=False)
    min_stock = db.Column(Numeric(12, 2), default=5.0)

    batches = db.relationship('MaterialBatch', backref='material', lazy='selectin', cascade="all, delete-orphan")

    def get_total_stock(self, warehouse_id=None):
        query = db.session.query(func.coalesce(func.sum(MaterialBatch.remaining_qty), 0)) \
            .filter(MaterialBatch.raw_material_id == self.id)
        if warehouse_id:
            query = query.filter(MaterialBatch.warehouse_id == warehouse_id)
        return query.scalar()


# =========================
# MATERIAL BATCH (FIFO CORE)
# =========================
class MaterialBatch(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)

    raw_material_id = db.Column(
        db.Integer,
        db.ForeignKey('raw_material.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )

    warehouse_id = db.Column(
        db.Integer,
        db.ForeignKey('warehouse.id', ondelete='SET NULL'),
        index=True
    )

    supplier_id = db.Column(
        db.Integer,
        db.ForeignKey('supplier.id', ondelete='SET NULL'),
        index=True
    )

    purchase_price = db.Column(Numeric(12, 2), nullable=False)
    initial_qty = db.Column(Numeric(12, 2), nullable=False)
    remaining_qty = db.Column(Numeric(12, 2), nullable=False)

    arrival_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)


# =========================
# PRODUCT
# =========================
class Product(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, index=True)
    price = db.Column(Numeric(12, 2), nullable=False)
    min_stock = db.Column(Numeric(12, 2), default=10.0)

    last_hpp = db.Column(Numeric(12, 2), default=0.0)

    boms = db.relationship('BillOfMaterial', backref='product', lazy='selectin', cascade="all, delete-orphan")
    product_stocks = db.relationship('ProductStock', backref='product', lazy='selectin', cascade="all, delete-orphan")
    productions = db.relationship('Production', back_populates='product', cascade="all, delete-orphan")
    sales = db.relationship('Sale', back_populates='product', cascade="all, delete-orphan")

    def get_total_stock(self, warehouse_id=None):
        query = db.session.query(func.coalesce(func.sum(ProductStock.qty), 0)) \
            .filter(ProductStock.product_id == self.id)
        if warehouse_id:
            query = query.filter(ProductStock.warehouse_id == warehouse_id)
        return query.scalar()


# =========================
# PRODUCT STOCK (PER WAREHOUSE)
# =========================
class ProductStock(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id', ondelete='CASCADE'), nullable=False, index=True)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouse.id', ondelete='CASCADE'), nullable=False, index=True)
    qty = db.Column(Numeric(12, 2), default=0.0)

    __table_args__ = (db.UniqueConstraint('product_id', 'warehouse_id', name='unique_product_warehouse'),)


# =========================
# BILL OF MATERIAL
# =========================
class BillOfMaterial(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    product_id = db.Column(
        db.Integer,
        db.ForeignKey('product.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )

    raw_material_id = db.Column(
        db.Integer,
        db.ForeignKey('raw_material.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )

    quantity_needed = db.Column(Numeric(12, 2), nullable=False)

    __table_args__ = (
        db.UniqueConstraint('product_id', 'raw_material_id', name='unique_bom'),
    )

    raw_material = db.relationship('RawMaterial')


# =========================
# PRODUCTION
# =========================
class Production(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)

    product_id = db.Column(
        db.Integer,
        db.ForeignKey('product.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )

    warehouse_id = db.Column(
        db.Integer,
        db.ForeignKey('warehouse.id', ondelete='SET NULL'),
        index=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id', ondelete='SET NULL'),
        index=True
    )

    quantity_produced = db.Column(Numeric(12, 2), nullable=False)
    total_production_cost = db.Column(Numeric(12, 2), default=0.0)

    date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    product = db.relationship('Product', back_populates='productions')



# =========================
# SALE
# =========================
class Sale(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)

    product_id = db.Column(
        db.Integer,
        db.ForeignKey('product.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )

    warehouse_id = db.Column(
        db.Integer,
        db.ForeignKey('warehouse.id', ondelete='SET NULL'),
        index=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id', ondelete='SET NULL'),
        index=True
    )

    quantity_sold = db.Column(Numeric(12, 2), nullable=False)
    total_price = db.Column(Numeric(12, 2), nullable=False)
    total_cogs = db.Column(Numeric(12, 2), default=0.0)

    date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    product = db.relationship('Product', back_populates='sales')



# =========================
# INVENTORY MOVEMENT (CORE ERP)
# =========================
class InventoryMovement(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouse.id'), index=True)
    material_id = db.Column(db.Integer, db.ForeignKey('raw_material.id'), index=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), index=True)

    movement_type = db.Column(db.String(20))  # IN / OUT / PRODUCTION / SALE
    qty = db.Column(Numeric(12, 2), nullable=False)

    reference = db.Column(db.String(100))  # purchase / production / sale

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
