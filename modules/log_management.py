from datetime import datetime
from sqlalchemy.orm import Session
from database.models import OperationLog
import json

class LogManager:
    def __init__(self, db: Session):
        self.db = db
    
    def log_operation(self, module: str, operation: str, related_id: int = None, 
                       related_number: str = None, operator: str = None, 
                       details: dict = None, ip_address: str = None) -> OperationLog:
        log = OperationLog(
            module=module,
            operation=operation,
            related_id=related_id,
            related_number=related_number,
            operator=operator,
            details=json.dumps(details, ensure_ascii=False) if details else None,
            ip_address=ip_address,
            created_at=datetime.now()
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log
    
    def get_log_by_id(self, log_id: int) -> OperationLog:
        return self.db.query(OperationLog).filter(OperationLog.id == log_id).first()
    
    def get_all_logs(self, limit: int = 100) -> list:
        return self.db.query(OperationLog).order_by(
            OperationLog.created_at.desc()
        ).limit(limit).all()
    
    def get_logs_by_module(self, module: str, limit: int = 100) -> list:
        return self.db.query(OperationLog).filter(
            OperationLog.module == module
        ).order_by(OperationLog.created_at.desc()).limit(limit).all()
    
    def get_logs_by_operator(self, operator: str, limit: int = 100) -> list:
        return self.db.query(OperationLog).filter(
            OperationLog.operator == operator
        ).order_by(OperationLog.created_at.desc()).limit(limit).all()
    
    def get_logs_by_related_id(self, related_id: int, limit: int = 100) -> list:
        return self.db.query(OperationLog).filter(
            OperationLog.related_id == related_id
        ).order_by(OperationLog.created_at.desc()).limit(limit).all()
    
    def get_logs_by_date_range(self, start_date: datetime, end_date: datetime, limit: int = 1000) -> list:
        return self.db.query(OperationLog).filter(
            OperationLog.created_at >= start_date,
            OperationLog.created_at <= end_date
        ).order_by(OperationLog.created_at.desc()).limit(limit).all()
    
    def search_logs(self, keyword: str, limit: int = 100) -> list:
        return self.db.query(OperationLog).filter(
            (OperationLog.module.like(f'%{keyword}%')) |
            (OperationLog.operation.like(f'%{keyword}%')) |
            (OperationLog.related_number.like(f'%{keyword}%')) |
            (OperationLog.operator.like(f'%{keyword}%'))
        ).order_by(OperationLog.created_at.desc()).limit(limit).all()
    
    def get_log_statistics(self) -> dict:
        total = self.db.query(OperationLog).count()
        
        today = datetime.now().date()
        today_start = datetime(today.year, today.month, today.day)
        today_logs = self.db.query(OperationLog).filter(
            OperationLog.created_at >= today_start
        ).count()
        
        modules = self.db.query(OperationLog.module).distinct().all()
        module_stats = {}
        for m in modules:
            if m[0]:
                count = self.db.query(OperationLog).filter(
                    OperationLog.module == m[0]
                ).count()
                module_stats[m[0]] = count
        
        operations = self.db.query(OperationLog.operation).distinct().all()
        operation_stats = {}
        for op in operations:
            if op[0]:
                count = self.db.query(OperationLog).filter(
                    OperationLog.operation == op[0]
                ).count()
                operation_stats[op[0]] = count
        
        return {
            'total_logs': total,
            'today_logs': today_logs,
            'module_distribution': module_stats,
            'operation_distribution': operation_stats
        }
    
    def parse_log_details(self, log: OperationLog) -> dict:
        if not log.details:
            return {}
        try:
            return json.loads(log.details)
        except:
            return {'raw': log.details}
    
    def log_order_create(self, order_number: str, customer_name: str, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='订单管理',
            operation='创建订单',
            related_number=order_number,
            operator=operator,
            details={'customer_name': customer_name}
        )
    
    def log_order_update(self, order_number: str, changes: dict, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='订单管理',
            operation='修改订单',
            related_number=order_number,
            operator=operator,
            details=changes
        )
    
    def log_order_delete(self, order_number: str, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='订单管理',
            operation='删除订单',
            related_number=order_number,
            operator=operator
        )
    
    def log_work_order_create(self, work_order_number: str, product_name: str, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='工单管理',
            operation='创建工单',
            related_number=work_order_number,
            operator=operator,
            details={'product_name': product_name}
        )
    
    def log_work_order_split(self, original_number: str, new_numbers: list, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='工单管理',
            operation='拆分工单',
            related_number=original_number,
            operator=operator,
            details={'new_work_orders': new_numbers}
        )
    
    def log_work_order_merge(self, merged_numbers: list, result_number: str, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='工单管理',
            operation='合并工单',
            related_number=result_number,
            operator=operator,
            details={'merged_work_orders': merged_numbers}
        )
    
    def log_work_order_status_change(self, work_order_number: str, old_status: str, new_status: str, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='工单管理',
            operation='状态变更',
            related_number=work_order_number,
            operator=operator,
            details={'old_status': old_status, 'new_status': new_status}
        )
    
    def log_inventory_change(self, material_name: str, change_type: str, quantity: float, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='库存管理',
            operation=change_type,
            related_number=material_name,
            operator=operator,
            details={'quantity': quantity}
        )
    
    def log_production_process(self, work_order_number: str, process_stage: str, action: str, operator: str = None) -> OperationLog:
        return self.log_operation(
            module='生产管理',
            operation=f'{action}工序',
            related_number=work_order_number,
            operator=operator,
            details={'process_stage': process_stage}
        )
