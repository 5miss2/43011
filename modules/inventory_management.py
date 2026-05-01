from datetime import datetime
from sqlalchemy.orm import Session
from database.models import MaterialInventory

class InventoryManager:
    def __init__(self, db: Session):
        self.db = db
    
    def create_material(self, material_data: dict) -> MaterialInventory:
        material = MaterialInventory(
            material_name=material_data.get('material_name'),
            material_type=material_data.get('material_type'),
            specification=material_data.get('specification'),
            unit=material_data.get('unit'),
            quantity=material_data.get('quantity', 0.0),
            min_stock=material_data.get('min_stock', 0.0),
            location=material_data.get('location'),
            supplier=material_data.get('supplier'),
            notes=material_data.get('notes', '')
        )
        self.db.add(material)
        self.db.commit()
        self.db.refresh(material)
        return material
    
    def get_material_by_id(self, material_id: int) -> MaterialInventory:
        return self.db.query(MaterialInventory).filter(MaterialInventory.id == material_id).first()
    
    def get_all_materials(self, material_type: str = None) -> list:
        query = self.db.query(MaterialInventory)
        if material_type:
            query = query.filter(MaterialInventory.material_type == material_type)
        return query.order_by(MaterialInventory.material_name.asc()).all()
    
    def get_materials_by_name(self, name: str) -> list:
        return self.db.query(MaterialInventory).filter(
            MaterialInventory.material_name.like(f'%{name}%')
        ).order_by(MaterialInventory.material_name.asc()).all()
    
    def get_low_stock_materials(self) -> list:
        return self.db.query(MaterialInventory).filter(
            MaterialInventory.quantity <= MaterialInventory.min_stock
        ).order_by(MaterialInventory.quantity.asc()).all()
    
    def update_material(self, material_id: int, update_data: dict) -> MaterialInventory:
        material = self.get_material_by_id(material_id)
        if not material:
            return None
        
        for key, value in update_data.items():
            if hasattr(material, key) and value is not None:
                setattr(material, key, value)
        
        material.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(material)
        return material
    
    def update_quantity(self, material_id: int, quantity_change: float, operation_type: str, notes: str = '') -> MaterialInventory:
        material = self.get_material_by_id(material_id)
        if not material:
            return None
        
        new_quantity = material.quantity + quantity_change
        if new_quantity < 0:
            return None
        
        material.quantity = new_quantity
        material.updated_at = datetime.now()
        
        if notes:
            existing_notes = material.notes or ''
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            new_notes = f"[{timestamp}] {operation_type}: {quantity_change:+.2f} {material.unit} - {notes}"
            material.notes = f"{existing_notes}\n{new_notes}" if existing_notes else new_notes
        
        self.db.commit()
        self.db.refresh(material)
        return material
    
    def add_stock(self, material_id: int, quantity: float, notes: str = '') -> MaterialInventory:
        return self.update_quantity(material_id, quantity, '入库', notes)
    
    def deduct_stock(self, material_id: int, quantity: float, notes: str = '') -> MaterialInventory:
        return self.update_quantity(material_id, -quantity, '出库', notes)
    
    def delete_material(self, material_id: int) -> bool:
        material = self.get_material_by_id(material_id)
        if not material:
            return False
        
        self.db.delete(material)
        self.db.commit()
        return True
    
    def get_inventory_statistics(self) -> dict:
        total = self.db.query(MaterialInventory).count()
        low_stock = len(self.get_low_stock_materials())
        
        total_quantity = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(MaterialInventory.quantity)
        ).scalar() or 0
        
        material_types = self.db.query(MaterialInventory.material_type).distinct().all()
        type_stats = {}
        for mt in material_types:
            if mt[0]:
                count = self.db.query(MaterialInventory).filter(
                    MaterialInventory.material_type == mt[0]
                ).count()
                type_qty = self.db.query(
                    __import__('sqlalchemy', fromlist=['func']).func.sum(MaterialInventory.quantity)
                ).filter(MaterialInventory.material_type == mt[0]).scalar() or 0
                type_stats[mt[0]] = {
                    'count': count,
                    'total_quantity': type_qty
                }
        
        return {
            'total_materials': total,
            'low_stock_count': low_stock,
            'total_quantity': total_quantity,
            'type_statistics': type_stats
        }
    
    def check_availability(self, material_id: int, required_quantity: float) -> dict:
        material = self.get_material_by_id(material_id)
        if not material:
            return {
                'available': False,
                'message': '物料不存在'
            }
        
        available = material.quantity >= required_quantity
        shortage = max(0, required_quantity - material.quantity)
        
        return {
            'available': available,
            'material_name': material.material_name,
            'specification': material.specification,
            'unit': material.unit,
            'current_quantity': material.quantity,
            'required_quantity': required_quantity,
            'shortage': shortage,
            'message': '库存充足' if available else f'库存不足，缺少 {shortage:.2f} {material.unit}'
        }
