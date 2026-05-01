from datetime import datetime
from sqlalchemy.orm import Session
from database.models import WorkOrder, Order

class WorkOrderManager:
    def __init__(self, db: Session):
        self.db = db
    
    def create_work_order(self, work_order_data: dict) -> WorkOrder:
        work_order_number = self._generate_work_order_number()
        work_order = WorkOrder(
            work_order_number=work_order_number,
            order_id=work_order_data.get('order_id'),
            product_name=work_order_data.get('product_name'),
            quantity=work_order_data.get('quantity', 0),
            paper_type=work_order_data.get('paper_type'),
            paper_size=work_order_data.get('paper_size'),
            color_mode=work_order_data.get('color_mode'),
            binding_type=work_order_data.get('binding_type'),
            status='待生产',
            priority=work_order_data.get('priority', 1),
            estimated_hours=work_order_data.get('estimated_hours', 0.0),
            notes=work_order_data.get('notes', '')
        )
        self.db.add(work_order)
        
        order = self.db.query(Order).filter(Order.id == work_order_data.get('order_id')).first()
        if order:
            order.status = '生产中'
        
        self.db.commit()
        self.db.refresh(work_order)
        return work_order
    
    def _generate_work_order_number(self) -> str:
        today = datetime.now()
        date_str = today.strftime('%Y%m%d')
        count = self.db.query(WorkOrder).filter(
            WorkOrder.work_order_number.like(f'WO{date_str}%')
        ).count() + 1
        return f'WO{date_str}{count:03d}'
    
    def get_work_order_by_number(self, work_order_number: str) -> WorkOrder:
        return self.db.query(WorkOrder).filter(
            WorkOrder.work_order_number == work_order_number
        ).first()
    
    def get_work_order_by_id(self, work_order_id: int) -> WorkOrder:
        return self.db.query(WorkOrder).filter(WorkOrder.id == work_order_id).first()
    
    def get_all_work_orders(self, status: str = None) -> list:
        query = self.db.query(WorkOrder)
        if status:
            query = query.filter(WorkOrder.status == status)
        return query.order_by(WorkOrder.priority.desc(), WorkOrder.created_at.desc()).all()
    
    def get_work_orders_by_order(self, order_id: int) -> list:
        return self.db.query(WorkOrder).filter(
            WorkOrder.order_id == order_id
        ).order_by(WorkOrder.created_at.desc()).all()
    
    def update_work_order(self, work_order_id: int, update_data: dict) -> WorkOrder:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return None
        
        for key, value in update_data.items():
            if hasattr(work_order, key) and value is not None:
                setattr(work_order, key, value)
        
        work_order.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(work_order)
        return work_order
    
    def update_work_order_status(self, work_order_id: int, status: str) -> WorkOrder:
        valid_statuses = ['待生产', '生产中', '已完成', '已检验', '已发货', '已取消']
        if status not in valid_statuses:
            return None
        
        work_order = self.update_work_order(work_order_id, {'status': status})
        
        if work_order:
            order = self.db.query(Order).filter(Order.id == work_order.order_id).first()
            if order:
                work_orders = self.get_work_orders_by_order(order.id)
                all_completed = all(wo.status in ['已完成', '已检验', '已发货'] for wo in work_orders)
                if all_completed:
                    order.status = '已完成'
                    self.db.commit()
        
        return work_order
    
    def delete_work_order(self, work_order_id: int) -> bool:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return False
        
        self.db.delete(work_order)
        self.db.commit()
        return True
    
    def search_work_orders(self, keyword: str) -> list:
        return self.db.query(WorkOrder).filter(
            (WorkOrder.work_order_number.like(f'%{keyword}%')) |
            (WorkOrder.product_name.like(f'%{keyword}%'))
        ).order_by(WorkOrder.created_at.desc()).all()
    
    def get_work_order_statistics(self) -> dict:
        total = self.db.query(WorkOrder).count()
        pending = self.db.query(WorkOrder).filter(WorkOrder.status == '待生产').count()
        in_production = self.db.query(WorkOrder).filter(WorkOrder.status == '生产中').count()
        completed = self.db.query(WorkOrder).filter(WorkOrder.status == '已完成').count()
        inspected = self.db.query(WorkOrder).filter(WorkOrder.status == '已检验').count()
        shipped = self.db.query(WorkOrder).filter(WorkOrder.status == '已发货').count()
        
        return {
            'total': total,
            'pending': pending,
            'in_production': in_production,
            'completed': completed,
            'inspected': inspected,
            'shipped': shipped
        }
    
    def split_work_order(self, work_order_id: int, split_quantities: list) -> list:
        original_work_order = self.get_work_order_by_id(work_order_id)
        if not original_work_order:
            return None
        
        total_quantity = sum(split_quantities)
        if total_quantity != original_work_order.quantity:
            return None
        
        new_work_orders = []
        remaining_quantity = original_work_order.quantity
        
        for i, quantity in enumerate(split_quantities):
            if i == 0:
                original_work_order.quantity = quantity
                original_work_order.updated_at = datetime.now()
                new_work_orders.append(original_work_order)
            else:
                work_order_data = {
                    'order_id': original_work_order.order_id,
                    'product_name': f'{original_work_order.product_name} (拆分{i+1})',
                    'quantity': quantity,
                    'paper_type': original_work_order.paper_type,
                    'paper_size': original_work_order.paper_size,
                    'color_mode': original_work_order.color_mode,
                    'binding_type': original_work_order.binding_type,
                    'priority': original_work_order.priority,
                    'estimated_hours': original_work_order.estimated_hours * (quantity / original_work_order.quantity),
                    'notes': f'从工单 {original_work_order.work_order_number} 拆分'
                }
                new_work_order = self.create_work_order(work_order_data)
                new_work_orders.append(new_work_order)
        
        self.db.commit()
        return new_work_orders
