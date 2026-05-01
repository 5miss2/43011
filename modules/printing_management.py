from datetime import datetime
from sqlalchemy.orm import Session
from database.models import PrintingRecord, WorkOrder

class PrintingManager:
    def __init__(self, db: Session):
        self.db = db
    
    def create_printing_record(self, printing_data: dict) -> PrintingRecord:
        printing_record = PrintingRecord(
            work_order_id=printing_data.get('work_order_id'),
            machine_number=printing_data.get('machine_number'),
            start_time=printing_data.get('start_time', datetime.now()),
            end_time=printing_data.get('end_time'),
            sheets_printed=printing_data.get('sheets_printed', 0),
            waste_sheets=printing_data.get('waste_sheets', 0),
            operator=printing_data.get('operator'),
            ink_type=printing_data.get('ink_type'),
            notes=printing_data.get('notes', '')
        )
        self.db.add(printing_record)
        self.db.commit()
        self.db.refresh(printing_record)
        return printing_record
    
    def get_printing_record_by_id(self, printing_id: int) -> PrintingRecord:
        return self.db.query(PrintingRecord).filter(PrintingRecord.id == printing_id).first()
    
    def get_all_printing_records(self) -> list:
        return self.db.query(PrintingRecord).order_by(
            PrintingRecord.start_time.desc()
        ).all()
    
    def get_printing_records_by_work_order(self, work_order_id: int) -> list:
        return self.db.query(PrintingRecord).filter(
            PrintingRecord.work_order_id == work_order_id
        ).order_by(PrintingRecord.start_time.desc()).all()
    
    def update_printing_record(self, printing_id: int, update_data: dict) -> PrintingRecord:
        printing_record = self.get_printing_record_by_id(printing_id)
        if not printing_record:
            return None
        
        for key, value in update_data.items():
            if hasattr(printing_record, key) and value is not None:
                setattr(printing_record, key, value)
        
        self.db.commit()
        self.db.refresh(printing_record)
        return printing_record
    
    def start_printing(self, work_order_id: int, machine_number: str, operator: str) -> PrintingRecord:
        printing_data = {
            'work_order_id': work_order_id,
            'machine_number': machine_number,
            'operator': operator,
            'start_time': datetime.now()
        }
        return self.create_printing_record(printing_data)
    
    def end_printing(self, printing_id: int, sheets_printed: int, waste_sheets: int, notes: str = '') -> PrintingRecord:
        update_data = {
            'end_time': datetime.now(),
            'sheets_printed': sheets_printed,
            'waste_sheets': waste_sheets,
            'notes': notes
        }
        return self.update_printing_record(printing_id, update_data)
    
    def delete_printing_record(self, printing_id: int) -> bool:
        printing_record = self.get_printing_record_by_id(printing_id)
        if not printing_record:
            return False
        
        self.db.delete(printing_record)
        self.db.commit()
        return True
    
    def calculate_printing_efficiency(self, printing_record: PrintingRecord) -> dict:
        if not printing_record.start_time or not printing_record.end_time:
            return None
        
        duration = (printing_record.end_time - printing_record.start_time).total_seconds() / 3600
        
        if duration <= 0:
            return None
        
        sheets_per_hour = printing_record.sheets_printed / duration if duration > 0 else 0
        waste_rate = (printing_record.waste_sheets / (printing_record.sheets_printed + printing_record.waste_sheets)) * 100 if (printing_record.sheets_printed + printing_record.waste_sheets) > 0 else 0
        
        return {
            'printing_record_id': printing_record.id,
            'machine_number': printing_record.machine_number,
            'duration_hours': round(duration, 2),
            'sheets_printed': printing_record.sheets_printed,
            'waste_sheets': printing_record.waste_sheets,
            'sheets_per_hour': round(sheets_per_hour, 2),
            'waste_rate_percent': round(waste_rate, 2)
        }
    
    def get_printing_statistics(self) -> dict:
        total = self.db.query(PrintingRecord).count()
        today = datetime.now().date()
        today_records = self.db.query(PrintingRecord).filter(
            PrintingRecord.start_time >= datetime(today.year, today.month, today.day)
        ).count()
        
        total_sheets = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(PrintingRecord.sheets_printed)
        ).scalar() or 0
        
        total_waste = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(PrintingRecord.waste_sheets)
        ).scalar() or 0
        
        waste_rate = (total_waste / (total_sheets + total_waste)) * 100 if (total_sheets + total_waste) > 0 else 0
        
        return {
            'total_records': total,
            'today_records': today_records,
            'total_sheets_printed': total_sheets,
            'total_waste_sheets': total_waste,
            'overall_waste_rate_percent': round(waste_rate, 2)
        }
