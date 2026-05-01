from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker

Base = declarative_base()

class Order(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer, primary_key=True)
    order_number = Column(String(50), unique=True, nullable=False)
    customer_name = Column(String(100), nullable=False)
    customer_contact = Column(String(50))
    order_date = Column(DateTime, default=datetime.now)
    delivery_date = Column(DateTime)
    status = Column(String(20), default='待处理')
    total_amount = Column(Float, default=0.0)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    work_orders = relationship('WorkOrder', back_populates='order', cascade='all, delete-orphan')

class WorkOrder(Base):
    __tablename__ = 'work_orders'
    
    id = Column(Integer, primary_key=True)
    work_order_number = Column(String(50), unique=True, nullable=False)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=True)
    product_name = Column(String(100), nullable=False)
    quantity = Column(Integer, nullable=False)
    paper_type = Column(String(50))
    paper_size = Column(String(50))
    color_mode = Column(String(20))
    binding_type = Column(String(50))
    status = Column(String(20), default='待生产')
    priority = Column(Integer, default=1)
    estimated_hours = Column(Float, default=0.0)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    approval_status = Column(String(20), default='无需审批')
    approved_by = Column(String(50))
    approved_at = Column(DateTime)
    approval_comments = Column(Text)
    
    warning_status = Column(String(20), default='正常')
    last_warning_at = Column(DateTime)
    estimated_completion_at = Column(DateTime)
    
    order = relationship('Order', back_populates='work_orders')
    cutting_records = relationship('CuttingRecord', back_populates='work_order', cascade='all, delete-orphan')
    printing_records = relationship('PrintingRecord', back_populates='work_order', cascade='all, delete-orphan')
    inspection_records = relationship('InspectionRecord', back_populates='work_order', cascade='all, delete-orphan')
    wip_trackings = relationship('WIPTracking', back_populates='work_order', cascade='all, delete-orphan')
    attachments = relationship('WorkOrderAttachment', back_populates='work_order', cascade='all, delete-orphan')
    approval_history = relationship('WorkOrderApproval', back_populates='work_order', cascade='all, delete-orphan')

class CuttingRecord(Base):
    __tablename__ = 'cutting_records'
    
    id = Column(Integer, primary_key=True)
    work_order_id = Column(Integer, ForeignKey('work_orders.id'), nullable=False)
    paper_type = Column(String(50))
    paper_size = Column(String(50))
    cut_size = Column(String(50))
    quantity = Column(Integer, default=0)
    operator = Column(String(50))
    cutting_time = Column(DateTime, default=datetime.now)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    
    work_order = relationship('WorkOrder', back_populates='cutting_records')

class PrintingRecord(Base):
    __tablename__ = 'printing_records'
    
    id = Column(Integer, primary_key=True)
    work_order_id = Column(Integer, ForeignKey('work_orders.id'), nullable=False)
    machine_number = Column(String(50))
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    sheets_printed = Column(Integer, default=0)
    waste_sheets = Column(Integer, default=0)
    operator = Column(String(50))
    ink_type = Column(String(50))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    
    work_order = relationship('WorkOrder', back_populates='printing_records')

class InspectionRecord(Base):
    __tablename__ = 'inspection_records'
    
    id = Column(Integer, primary_key=True)
    work_order_id = Column(Integer, ForeignKey('work_orders.id'), nullable=False)
    inspection_date = Column(DateTime, default=datetime.now)
    inspector = Column(String(50))
    total_checked = Column(Integer, default=0)
    passed = Column(Integer, default=0)
    failed = Column(Integer, default=0)
    defect_types = Column(Text)
    notes = Column(Text)
    result = Column(String(20), default='待检验')
    created_at = Column(DateTime, default=datetime.now)
    
    work_order = relationship('WorkOrder', back_populates='inspection_records')

class ShippingRecord(Base):
    __tablename__ = 'shipping_records'
    
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    shipping_number = Column(String(50), unique=True, nullable=False)
    shipping_date = Column(DateTime, default=datetime.now)
    shipping_method = Column(String(50))
    tracking_number = Column(String(100))
    receiver_name = Column(String(100))
    receiver_address = Column(Text)
    receiver_contact = Column(String(50))
    packages = Column(Integer, default=0)
    weight = Column(Float, default=0.0)
    shipping_fee = Column(Float, default=0.0)
    status = Column(String(20), default='待发货')
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class WIPTracking(Base):
    __tablename__ = 'wip_trackings'
    
    id = Column(Integer, primary_key=True)
    work_order_id = Column(Integer, ForeignKey('work_orders.id'), nullable=False)
    process_stage = Column(String(50), nullable=False)
    quantity_in = Column(Integer, default=0)
    quantity_out = Column(Integer, default=0)
    quantity_wip = Column(Integer, default=0)
    start_time = Column(DateTime, default=datetime.now)
    end_time = Column(DateTime)
    operator = Column(String(50))
    status = Column(String(20), default='进行中')
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    work_order = relationship('WorkOrder', back_populates='wip_trackings')

class MaterialInventory(Base):
    __tablename__ = 'material_inventories'
    
    id = Column(Integer, primary_key=True)
    material_name = Column(String(100), nullable=False)
    material_type = Column(String(50))
    specification = Column(String(100))
    unit = Column(String(20))
    quantity = Column(Float, default=0.0)
    min_stock = Column(Float, default=0.0)
    location = Column(String(100))
    supplier = Column(String(100))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

class WorkOrderAttachment(Base):
    __tablename__ = 'work_order_attachments'
    
    id = Column(Integer, primary_key=True)
    work_order_id = Column(Integer, ForeignKey('work_orders.id'), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50))
    file_size = Column(Integer, default=0)
    description = Column(String(255))
    uploaded_by = Column(String(50))
    uploaded_at = Column(DateTime, default=datetime.now)
    created_at = Column(DateTime, default=datetime.now)
    
    work_order = relationship('WorkOrder', back_populates='attachments')

class WorkOrderApproval(Base):
    __tablename__ = 'work_order_approvals'
    
    id = Column(Integer, primary_key=True)
    work_order_id = Column(Integer, ForeignKey('work_orders.id'), nullable=False)
    approval_action = Column(String(20), nullable=False)
    approver = Column(String(50), nullable=False)
    approval_time = Column(DateTime, default=datetime.now)
    comments = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    
    work_order = relationship('WorkOrder', back_populates='approval_history')

class OperationLog(Base):
    __tablename__ = 'operation_logs'
    
    id = Column(Integer, primary_key=True)
    module = Column(String(50), nullable=False)
    operation = Column(String(100), nullable=False)
    related_id = Column(Integer)
    related_number = Column(String(100))
    operator = Column(String(50))
    details = Column(Text)
    ip_address = Column(String(50))
    created_at = Column(DateTime, default=datetime.now)

DATABASE_URL = 'sqlite:///printing_factory.db'
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
