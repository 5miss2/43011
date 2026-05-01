from datetime import datetime
from sqlalchemy.orm import Session
from database.models import CuttingRecord, WorkOrder

class CuttingManager:
    def __init__(self, db: Session):
        self.db = db
    
    def create_cutting_record(self, cutting_data: dict) -> CuttingRecord:
        cutting_record = CuttingRecord(
            work_order_id=cutting_data.get('work_order_id'),
            paper_type=cutting_data.get('paper_type'),
            paper_size=cutting_data.get('paper_size'),
            cut_size=cutting_data.get('cut_size'),
            quantity=cutting_data.get('quantity', 0),
            operator=cutting_data.get('operator'),
            cutting_time=datetime.now(),
            notes=cutting_data.get('notes', '')
        )
        self.db.add(cutting_record)
        self.db.commit()
        self.db.refresh(cutting_record)
        return cutting_record
    
    def get_cutting_record_by_id(self, cutting_id: int) -> CuttingRecord:
        return self.db.query(CuttingRecord).filter(CuttingRecord.id == cutting_id).first()
    
    def get_all_cutting_records(self) -> list:
        return self.db.query(CuttingRecord).order_by(
            CuttingRecord.cutting_time.desc()
        ).all()
    
    def get_cutting_records_by_work_order(self, work_order_id: int) -> list:
        return self.db.query(CuttingRecord).filter(
            CuttingRecord.work_order_id == work_order_id
        ).order_by(CuttingRecord.cutting_time.desc()).all()
    
    def update_cutting_record(self, cutting_id: int, update_data: dict) -> CuttingRecord:
        cutting_record = self.get_cutting_record_by_id(cutting_id)
        if not cutting_record:
            return None
        
        for key, value in update_data.items():
            if hasattr(cutting_record, key) and value is not None:
                setattr(cutting_record, key, value)
        
        self.db.commit()
        self.db.refresh(cutting_record)
        return cutting_record
    
    def delete_cutting_record(self, cutting_id: int) -> bool:
        cutting_record = self.get_cutting_record_by_id(cutting_id)
        if not cutting_record:
            return False
        
        self.db.delete(cutting_record)
        self.db.commit()
        return True
    
    def calculate_cutting_plan(self, paper_size: str, cut_size: str, quantity: int) -> dict:
        paper_sizes = {
            '大度': {'width': 889, 'height': 1194},
            '正度': {'width': 787, 'height': 1092},
            'A0': {'width': 841, 'height': 1189},
            'A1': {'width': 594, 'height': 841},
            'A2': {'width': 420, 'height': 594},
            'A3': {'width': 297, 'height': 420},
            'A4': {'width': 210, 'height': 297},
            'A5': {'width': 148, 'height': 210},
            '16开': {'width': 210, 'height': 285},
            '32开': {'width': 140, 'height': 203}
        }
        
        cut_sizes = {
            '16开': {'width': 210, 'height': 285},
            '32开': {'width': 140, 'height': 203},
            'A4': {'width': 210, 'height': 297},
            'A5': {'width': 148, 'height': 210},
            'A6': {'width': 105, 'height': 148},
            '名片': {'width': 90, 'height': 54}
        }
        
        if paper_size not in paper_sizes or cut_size not in cut_sizes:
            return None
        
        paper = paper_sizes[paper_size]
        cut = cut_sizes[cut_size]
        
        horizontal = paper['width'] // cut['width']
        vertical = paper['height'] // cut['height']
        
        per_sheet = horizontal * vertical
        
        if per_sheet == 0:
            horizontal = paper['width'] // cut['height']
            vertical = paper['height'] // cut['width']
            per_sheet = horizontal * vertical
        
        sheets_needed = (quantity + per_sheet - 1) // per_sheet
        
        return {
            'paper_size': paper_size,
            'paper_dimensions': f"{paper['width']}mm x {paper['height']}mm",
            'cut_size': cut_size,
            'cut_dimensions': f"{cut['width']}mm x {cut['height']}mm",
            'per_sheet': per_sheet,
            'layout': f"{horizontal} x {vertical}",
            'total_quantity': quantity,
            'sheets_needed': sheets_needed,
            'waste_per_sheet': per_sheet * sheets_needed - quantity
        }
    
    def get_cutting_statistics(self) -> dict:
        total = self.db.query(CuttingRecord).count()
        today = datetime.now().date()
        today_records = self.db.query(CuttingRecord).filter(
            CuttingRecord.cutting_time >= datetime(today.year, today.month, today.day)
        ).count()
        
        total_quantity = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(CuttingRecord.quantity)
        ).scalar() or 0
        
        return {
            'total_records': total,
            'today_records': today_records,
            'total_quantity_cut': total_quantity
        }
