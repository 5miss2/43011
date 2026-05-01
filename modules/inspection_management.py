from datetime import datetime
from sqlalchemy.orm import Session
from database.models import InspectionRecord, WorkOrder

class InspectionManager:
    def __init__(self, db: Session):
        self.db = db
    
    def create_inspection_record(self, inspection_data: dict) -> InspectionRecord:
        total_checked = inspection_data.get('total_checked', 0)
        passed = inspection_data.get('passed', 0)
        failed = inspection_data.get('failed', 0)
        
        if total_checked == 0:
            total_checked = passed + failed
        
        result = '合格' if (failed == 0 and total_checked > 0) else '不合格' if failed > 0 else '待检验'
        
        inspection_record = InspectionRecord(
            work_order_id=inspection_data.get('work_order_id'),
            inspection_date=inspection_data.get('inspection_date', datetime.now()),
            inspector=inspection_data.get('inspector'),
            total_checked=total_checked,
            passed=passed,
            failed=failed,
            defect_types=inspection_data.get('defect_types', ''),
            notes=inspection_data.get('notes', ''),
            result=result
        )
        self.db.add(inspection_record)
        
        work_order = self.db.query(WorkOrder).filter(WorkOrder.id == inspection_data.get('work_order_id')).first()
        if work_order and result == '合格':
            work_order.status = '已检验'
            work_order.updated_at = datetime.now()
        
        self.db.commit()
        self.db.refresh(inspection_record)
        return inspection_record
    
    def get_inspection_record_by_id(self, inspection_id: int) -> InspectionRecord:
        return self.db.query(InspectionRecord).filter(InspectionRecord.id == inspection_id).first()
    
    def get_all_inspection_records(self) -> list:
        return self.db.query(InspectionRecord).order_by(
            InspectionRecord.inspection_date.desc()
        ).all()
    
    def get_inspection_records_by_work_order(self, work_order_id: int) -> list:
        return self.db.query(InspectionRecord).filter(
            InspectionRecord.work_order_id == work_order_id
        ).order_by(InspectionRecord.inspection_date.desc()).all()
    
    def update_inspection_record(self, inspection_id: int, update_data: dict) -> InspectionRecord:
        inspection_record = self.get_inspection_record_by_id(inspection_id)
        if not inspection_record:
            return None
        
        total_checked = update_data.get('total_checked', inspection_record.total_checked)
        passed = update_data.get('passed', inspection_record.passed)
        failed = update_data.get('failed', inspection_record.failed)
        
        if 'total_checked' in update_data or 'passed' in update_data or 'failed' in update_data:
            if total_checked == 0:
                total_checked = passed + failed
            
            if failed == 0 and total_checked > 0:
                result = '合格'
            elif failed > 0:
                result = '不合格'
            else:
                result = '待检验'
            
            update_data['result'] = result
            update_data['total_checked'] = total_checked
        
        for key, value in update_data.items():
            if hasattr(inspection_record, key) and value is not None:
                setattr(inspection_record, key, value)
        
        if 'result' in update_data:
            work_order = self.db.query(WorkOrder).filter(WorkOrder.id == inspection_record.work_order_id).first()
            if work_order:
                if update_data['result'] == '合格':
                    work_order.status = '已检验'
                elif update_data['result'] == '不合格':
                    work_order.status = '生产中'
                work_order.updated_at = datetime.now()
        
        self.db.commit()
        self.db.refresh(inspection_record)
        return inspection_record
    
    def delete_inspection_record(self, inspection_id: int) -> bool:
        inspection_record = self.get_inspection_record_by_id(inspection_id)
        if not inspection_record:
            return False
        
        self.db.delete(inspection_record)
        self.db.commit()
        return True
    
    def calculate_quality_rate(self, inspection_record: InspectionRecord) -> dict:
        if inspection_record.total_checked == 0:
            return None
        
        pass_rate = (inspection_record.passed / inspection_record.total_checked) * 100
        fail_rate = (inspection_record.failed / inspection_record.total_checked) * 100
        
        return {
            'inspection_record_id': inspection_record.id,
            'total_checked': inspection_record.total_checked,
            'passed': inspection_record.passed,
            'failed': inspection_record.failed,
            'pass_rate_percent': round(pass_rate, 2),
            'fail_rate_percent': round(fail_rate, 2),
            'result': inspection_record.result
        }
    
    def get_inspection_statistics(self) -> dict:
        total = self.db.query(InspectionRecord).count()
        today = datetime.now().date()
        today_records = self.db.query(InspectionRecord).filter(
            InspectionRecord.inspection_date >= datetime(today.year, today.month, today.day)
        ).count()
        
        total_checked = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(InspectionRecord.total_checked)
        ).scalar() or 0
        
        total_passed = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(InspectionRecord.passed)
        ).scalar() or 0
        
        total_failed = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(InspectionRecord.failed)
        ).scalar() or 0
        
        qualified = self.db.query(InspectionRecord).filter(InspectionRecord.result == '合格').count()
        unqualified = self.db.query(InspectionRecord).filter(InspectionRecord.result == '不合格').count()
        
        overall_pass_rate = (total_passed / total_checked) * 100 if total_checked > 0 else 0
        
        return {
            'total_records': total,
            'today_records': today_records,
            'total_checked': total_checked,
            'total_passed': total_passed,
            'total_failed': total_failed,
            'qualified_records': qualified,
            'unqualified_records': unqualified,
            'overall_pass_rate_percent': round(overall_pass_rate, 2)
        }
    
    def get_defect_types_summary(self) -> dict:
        defect_records = self.db.query(InspectionRecord).filter(
            InspectionRecord.defect_types != '',
            InspectionRecord.defect_types is not None
        ).all()
        
        defect_count = {}
        for record in defect_records:
            if record.defect_types:
                defects = [d.strip() for d in record.defect_types.split(',')]
                for defect in defects:
                    if defect:
                        defect_count[defect] = defect_count.get(defect, 0) + 1
        
        sorted_defects = dict(sorted(defect_count.items(), key=lambda x: x[1], reverse=True))
        
        return {
            'total_defect_records': len(defect_records),
            'defect_types_count': len(defect_count),
            'defect_distribution': sorted_defects
        }
