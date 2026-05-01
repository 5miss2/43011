from datetime import datetime
from sqlalchemy.orm import Session
from database.models import WIPTracking, WorkOrder

class WIPTrackingManager:
    def __init__(self, db: Session):
        self.db = db
    
    def create_wip_tracking(self, wip_data: dict) -> WIPTracking:
        wip_tracking = WIPTracking(
            work_order_id=wip_data.get('work_order_id'),
            process_stage=wip_data.get('process_stage'),
            quantity_in=wip_data.get('quantity_in', 0),
            quantity_out=wip_data.get('quantity_out', 0),
            quantity_wip=wip_data.get('quantity_in', 0) - wip_data.get('quantity_out', 0),
            start_time=wip_data.get('start_time', datetime.now()),
            end_time=wip_data.get('end_time'),
            operator=wip_data.get('operator'),
            status='进行中',
            notes=wip_data.get('notes', '')
        )
        self.db.add(wip_tracking)
        self.db.commit()
        self.db.refresh(wip_tracking)
        return wip_tracking
    
    def get_wip_tracking_by_id(self, wip_id: int) -> WIPTracking:
        return self.db.query(WIPTracking).filter(WIPTracking.id == wip_id).first()
    
    def get_all_wip_trackings(self, status: str = None) -> list:
        query = self.db.query(WIPTracking)
        if status:
            query = query.filter(WIPTracking.status == status)
        return query.order_by(WIPTracking.start_time.desc()).all()
    
    def get_wip_trackings_by_work_order(self, work_order_id: int) -> list:
        return self.db.query(WIPTracking).filter(
            WIPTracking.work_order_id == work_order_id
        ).order_by(WIPTracking.start_time.desc()).all()
    
    def get_active_wip_by_stage(self, process_stage: str) -> list:
        return self.db.query(WIPTracking).filter(
            WIPTracking.process_stage == process_stage,
            WIPTracking.status == '进行中'
        ).order_by(WIPTracking.start_time.desc()).all()
    
    def update_wip_tracking(self, wip_id: int, update_data: dict) -> WIPTracking:
        wip_tracking = self.get_wip_tracking_by_id(wip_id)
        if not wip_tracking:
            return None
        
        quantity_in = update_data.get('quantity_in', wip_tracking.quantity_in)
        quantity_out = update_data.get('quantity_out', wip_tracking.quantity_out)
        
        if 'quantity_in' in update_data or 'quantity_out' in update_data:
            update_data['quantity_wip'] = quantity_in - quantity_out
        
        for key, value in update_data.items():
            if hasattr(wip_tracking, key) and value is not None:
                setattr(wip_tracking, key, value)
        
        wip_tracking.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(wip_tracking)
        return wip_tracking
    
    def start_process(self, work_order_id: int, process_stage: str, quantity_in: int, operator: str) -> WIPTracking:
        wip_data = {
            'work_order_id': work_order_id,
            'process_stage': process_stage,
            'quantity_in': quantity_in,
            'quantity_out': 0,
            'operator': operator,
            'status': '进行中'
        }
        return self.create_wip_tracking(wip_data)
    
    def complete_process(self, wip_id: int, quantity_out: int, notes: str = '') -> WIPTracking:
        update_data = {
            'quantity_out': quantity_out,
            'end_time': datetime.now(),
            'status': '已完成',
            'notes': notes
        }
        return self.update_wip_tracking(wip_id, update_data)
    
    def hold_process(self, wip_id: int, reason: str = '') -> WIPTracking:
        update_data = {
            'status': '暂停',
            'notes': reason
        }
        return self.update_wip_tracking(wip_id, update_data)
    
    def resume_process(self, wip_id: int) -> WIPTracking:
        update_data = {
            'status': '进行中'
        }
        return self.update_wip_tracking(wip_id, update_data)
    
    def delete_wip_tracking(self, wip_id: int) -> bool:
        wip_tracking = self.get_wip_tracking_by_id(wip_id)
        if not wip_tracking:
            return False
        
        self.db.delete(wip_tracking)
        self.db.commit()
        return True
    
    def get_wip_statistics(self) -> dict:
        total = self.db.query(WIPTracking).count()
        active = self.db.query(WIPTracking).filter(WIPTracking.status == '进行中').count()
        completed = self.db.query(WIPTracking).filter(WIPTracking.status == '已完成').count()
        on_hold = self.db.query(WIPTracking).filter(WIPTracking.status == '暂停').count()
        
        total_wip_quantity = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(WIPTracking.quantity_wip)
        ).filter(WIPTracking.status == '进行中').scalar() or 0
        
        stages = self.db.query(WIPTracking.process_stage).distinct().all()
        stage_stats = {}
        for stage in stages:
            stage_name = stage[0]
            stage_count = self.db.query(WIPTracking).filter(
                WIPTracking.process_stage == stage_name,
                WIPTracking.status == '进行中'
            ).count()
            stage_quantity = self.db.query(
                __import__('sqlalchemy', fromlist=['func']).func.sum(WIPTracking.quantity_wip)
            ).filter(
                WIPTracking.process_stage == stage_name,
                WIPTracking.status == '进行中'
            ).scalar() or 0
            stage_stats[stage_name] = {
                'count': stage_count,
                'wip_quantity': stage_quantity
            }
        
        return {
            'total_records': total,
            'active_processes': active,
            'completed_processes': completed,
            'on_hold_processes': on_hold,
            'total_wip_quantity': total_wip_quantity,
            'stage_statistics': stage_stats
        }
    
    def get_work_order_progress(self, work_order_id: int) -> dict:
        work_order = self.db.query(WorkOrder).filter(WorkOrder.id == work_order_id).first()
        if not work_order:
            return None
        
        wip_trackings = self.get_wip_trackings_by_work_order(work_order_id)
        
        stages = []
        total_quantity_in = 0
        total_quantity_out = 0
        
        for wip in wip_trackings:
            stage_info = {
                'process_stage': wip.process_stage,
                'quantity_in': wip.quantity_in,
                'quantity_out': wip.quantity_out,
                'quantity_wip': wip.quantity_wip,
                'status': wip.status,
                'operator': wip.operator,
                'start_time': wip.start_time,
                'end_time': wip.end_time
            }
            stages.append(stage_info)
            total_quantity_in += wip.quantity_in
            total_quantity_out += wip.quantity_out
        
        progress = (total_quantity_out / work_order.quantity) * 100 if work_order.quantity > 0 else 0
        
        return {
            'work_order_id': work_order.id,
            'work_order_number': work_order.work_order_number,
            'product_name': work_order.product_name,
            'total_quantity': work_order.quantity,
            'status': work_order.status,
            'stages': stages,
            'total_quantity_in': total_quantity_in,
            'total_quantity_out': total_quantity_out,
            'progress_percent': round(progress, 2)
        }
