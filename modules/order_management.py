from datetime import datetime
from sqlalchemy.orm import Session
from database.models import Order, WorkOrder

class OrderManager:
    def __init__(self, db: Session):
        self.db = db
    
    def create_order(self, order_data: dict) -> Order:
        order_number = self._generate_order_number()
        order = Order(
            order_number=order_number,
            customer_name=order_data.get('customer_name'),
            customer_contact=order_data.get('customer_contact'),
            order_date=datetime.now(),
            delivery_date=order_data.get('delivery_date'),
            status='待处理',
            total_amount=order_data.get('total_amount', 0.0),
            notes=order_data.get('notes', '')
        )
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def _generate_order_number(self) -> str:
        today = datetime.now()
        date_str = today.strftime('%Y%m%d')
        count = self.db.query(Order).filter(
            Order.order_number.like(f'ORD{date_str}%')
        ).count() + 1
        return f'ORD{date_str}{count:03d}'
    
    def get_order_by_number(self, order_number: str) -> Order:
        return self.db.query(Order).filter(
            Order.order_number == order_number
        ).first()
    
    def get_order_by_id(self, order_id: int) -> Order:
        return self.db.query(Order).filter(Order.id == order_id).first()
    
    def get_all_orders(self, status: str = None) -> list:
        query = self.db.query(Order)
        if status:
            query = query.filter(Order.status == status)
        return query.order_by(Order.created_at.desc()).all()
    
    def update_order(self, order_id: int, update_data: dict) -> Order:
        order = self.get_order_by_id(order_id)
        if not order:
            return None
        
        for key, value in update_data.items():
            if hasattr(order, key) and value is not None:
                setattr(order, key, value)
        
        order.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(order)
        return order
    
    def update_order_status(self, order_id: int, status: str) -> Order:
        valid_statuses = ['待处理', '生产中', '已完成', '已发货', '已取消']
        if status not in valid_statuses:
            return None
        
        return self.update_order(order_id, {'status': status})
    
    def delete_order(self, order_id: int) -> bool:
        order = self.get_order_by_id(order_id)
        if not order:
            return False
        
        self.db.delete(order)
        self.db.commit()
        return True
    
    def search_orders(self, keyword: str) -> list:
        return self.db.query(Order).filter(
            (Order.order_number.like(f'%{keyword}%')) |
            (Order.customer_name.like(f'%{keyword}%'))
        ).order_by(Order.created_at.desc()).all()
    
    def get_order_statistics(self) -> dict:
        total = self.db.query(Order).count()
        pending = self.db.query(Order).filter(Order.status == '待处理').count()
        in_production = self.db.query(Order).filter(Order.status == '生产中').count()
        completed = self.db.query(Order).filter(Order.status == '已完成').count()
        shipped = self.db.query(Order).filter(Order.status == '已发货').count()
        cancelled = self.db.query(Order).filter(Order.status == '已取消').count()
        
        return {
            'total': total,
            'pending': pending,
            'in_production': in_production,
            'completed': completed,
            'shipped': shipped,
            'cancelled': cancelled
        }
    
    def get_orders_by_date_range(self, start_date: datetime, end_date: datetime) -> list:
        return self.db.query(Order).filter(
            Order.order_date >= start_date,
            Order.order_date <= end_date
        ).order_by(Order.order_date.desc()).all()
