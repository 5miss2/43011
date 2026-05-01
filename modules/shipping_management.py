from datetime import datetime
from sqlalchemy.orm import Session
from database.models import ShippingRecord, Order, WorkOrder

class ShippingManager:
    def __init__(self, db: Session):
        self.db = db
    
    def create_shipping_record(self, shipping_data: dict) -> ShippingRecord:
        shipping_number = self._generate_shipping_number()
        shipping_record = ShippingRecord(
            shipping_number=shipping_number,
            order_id=shipping_data.get('order_id'),
            shipping_date=shipping_data.get('shipping_date', datetime.now()),
            shipping_method=shipping_data.get('shipping_method'),
            tracking_number=shipping_data.get('tracking_number', ''),
            receiver_name=shipping_data.get('receiver_name'),
            receiver_address=shipping_data.get('receiver_address'),
            receiver_contact=shipping_data.get('receiver_contact'),
            packages=shipping_data.get('packages', 0),
            weight=shipping_data.get('weight', 0.0),
            shipping_fee=shipping_data.get('shipping_fee', 0.0),
            status='待发货',
            notes=shipping_data.get('notes', '')
        )
        self.db.add(shipping_record)
        self.db.commit()
        self.db.refresh(shipping_record)
        return shipping_record
    
    def _generate_shipping_number(self) -> str:
        today = datetime.now()
        date_str = today.strftime('%Y%m%d')
        count = self.db.query(ShippingRecord).filter(
            ShippingRecord.shipping_number.like(f'SH{date_str}%')
        ).count() + 1
        return f'SH{date_str}{count:03d}'
    
    def get_shipping_record_by_number(self, shipping_number: str) -> ShippingRecord:
        return self.db.query(ShippingRecord).filter(
            ShippingRecord.shipping_number == shipping_number
        ).first()
    
    def get_shipping_record_by_id(self, shipping_id: int) -> ShippingRecord:
        return self.db.query(ShippingRecord).filter(ShippingRecord.id == shipping_id).first()
    
    def get_all_shipping_records(self, status: str = None) -> list:
        query = self.db.query(ShippingRecord)
        if status:
            query = query.filter(ShippingRecord.status == status)
        return query.order_by(ShippingRecord.shipping_date.desc()).all()
    
    def get_shipping_records_by_order(self, order_id: int) -> list:
        return self.db.query(ShippingRecord).filter(
            ShippingRecord.order_id == order_id
        ).order_by(ShippingRecord.shipping_date.desc()).all()
    
    def update_shipping_record(self, shipping_id: int, update_data: dict) -> ShippingRecord:
        shipping_record = self.get_shipping_record_by_id(shipping_id)
        if not shipping_record:
            return None
        
        for key, value in update_data.items():
            if hasattr(shipping_record, key) and value is not None:
                setattr(shipping_record, key, value)
        
        shipping_record.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(shipping_record)
        return shipping_record
    
    def ship_order(self, shipping_id: int, tracking_number: str = '') -> ShippingRecord:
        update_data = {
            'status': '已发货',
            'shipping_date': datetime.now()
        }
        if tracking_number:
            update_data['tracking_number'] = tracking_number
        
        shipping_record = self.update_shipping_record(shipping_id, update_data)
        
        if shipping_record:
            order = self.db.query(Order).filter(Order.id == shipping_record.order_id).first()
            if order:
                order.status = '已发货'
                order.updated_at = datetime.now()
                
                work_orders = self.db.query(WorkOrder).filter(WorkOrder.order_id == order.id
                ).all()
                for wo in work_orders:
                    wo.status = '已发货'
                    wo.updated_at = datetime.now()
                
                self.db.commit()
        
        return shipping_record
    
    def receive_order(self, shipping_id: int) -> ShippingRecord:
        return self.update_shipping_record(shipping_id, {'status': '已签收'})
    
    def delete_shipping_record(self, shipping_id: int) -> bool:
        shipping_record = self.get_shipping_record_by_id(shipping_id)
        if not shipping_record:
            return False
        
        self.db.delete(shipping_record)
        self.db.commit()
        return True
    
    def search_shipping_records(self, keyword: str) -> list:
        return self.db.query(ShippingRecord).filter(
            (ShippingRecord.shipping_number.like(f'%{keyword}%')) |
            (ShippingRecord.receiver_name.like(f'%{keyword}%')) |
            (ShippingRecord.tracking_number.like(f'%{keyword}%'))
        ).order_by(ShippingRecord.shipping_date.desc()).all()
    
    def get_shipping_statistics(self) -> dict:
        total = self.db.query(ShippingRecord).count()
        pending = self.db.query(ShippingRecord).filter(ShippingRecord.status == '待发货').count()
        shipped = self.db.query(ShippingRecord).filter(ShippingRecord.status == '已发货').count()
        delivered = self.db.query(ShippingRecord).filter(ShippingRecord.status == '已签收').count()
        
        today = datetime.now().date()
        today_shipped = self.db.query(ShippingRecord).filter(
            ShippingRecord.shipping_date >= datetime(today.year, today.month, today.day),
            ShippingRecord.status == '已发货'
        ).count()
        
        total_fee = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(ShippingRecord.shipping_fee)
        ).scalar() or 0
        
        return {
            'total_records': total,
            'pending_shipping': pending,
            'shipped': shipped,
            'delivered': delivered,
            'today_shipped': today_shipped,
            'total_shipping_fee': round(total_fee, 2)
        }
    
    def calculate_shipping_estimate(self, weight: float, packages: int, shipping_method: str) -> dict:
        base_rates = {
            '顺丰速运': {'base': 20, 'per_kg': 8, 'per_package': 5},
            '京东物流': {'base': 15, 'per_kg': 6, 'per_package': 4},
            '德邦快递': {'base': 12, 'per_kg': 5, 'per_package': 3},
            '普通物流': {'base': 8, 'per_kg': 3, 'per_package': 2}
        }
        
        if shipping_method not in base_rates:
            return None
        
        rate = base_rates[shipping_method]
        estimated_fee = rate['base'] + (weight * rate['per_kg']) + (packages * rate['per_package'])
        
        return {
            'shipping_method': shipping_method,
            'weight_kg': weight,
            'packages': packages,
            'base_fee': rate['base'],
            'weight_fee': round(weight * rate['per_kg'], 2),
            'package_fee': round(packages * rate['per_package'], 2),
            'estimated_total': round(estimated_fee, 2)
        }
