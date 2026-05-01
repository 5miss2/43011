import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database.models import WorkOrder, Order, WorkOrderAttachment, WorkOrderApproval
from modules.log_management import LogManager

class WorkOrderManager:
    def __init__(self, db: Session):
        self.db = db
        self.log_manager = LogManager(db)
    
    def create_work_order(self, work_order_data: dict, operator: str = None) -> WorkOrder:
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
        
        order_id = work_order_data.get('order_id')
        if order_id:
            order = self.db.query(Order).filter(Order.id == order_id).first()
            if order and order.status == '待处理':
                order.status = '生产中'
                order.updated_at = datetime.now()
        
        self.db.commit()
        self.db.refresh(work_order)
        
        self.log_manager.log_work_order_create(
            work_order_number,
            work_order.product_name,
            operator
        )
        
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
    
    def get_all_work_orders(self, status: str = None, order_by: str = 'priority') -> list:
        query = self.db.query(WorkOrder)
        if status:
            query = query.filter(WorkOrder.status == status)
        
        if order_by == 'priority':
            query = query.order_by(WorkOrder.priority.desc(), WorkOrder.created_at.desc())
        elif order_by == 'created_at':
            query = query.order_by(WorkOrder.created_at.desc())
        elif order_by == 'quantity':
            query = query.order_by(WorkOrder.quantity.desc())
        
        return query.all()
    
    def get_work_orders_by_order(self, order_id: int) -> list:
        return self.db.query(WorkOrder).filter(
            WorkOrder.order_id == order_id
        ).order_by(WorkOrder.created_at.desc()).all()
    
    def get_work_orders_by_priority(self, priority: int) -> list:
        return self.db.query(WorkOrder).filter(
            WorkOrder.priority == priority
        ).order_by(WorkOrder.created_at.desc()).all()
    
    def update_work_order(self, work_order_id: int, update_data: dict, operator: str = None) -> WorkOrder:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return None
        
        changes = {}
        for key, value in update_data.items():
            if hasattr(work_order, key) and value is not None:
                old_value = getattr(work_order, key)
                if old_value != value:
                    changes[key] = {'old': old_value, 'new': value}
                    setattr(work_order, key, value)
        
        work_order.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(work_order)
        
        if changes and operator:
            self.log_manager.log_work_order_update(
                work_order.work_order_number,
                changes,
                operator
            )
        
        return work_order
    
    def update_work_order_status(self, work_order_id: int, status: str, operator: str = None) -> WorkOrder:
        valid_statuses = ['待生产', '生产中', '已完成', '已检验', '已发货', '已取消']
        if status not in valid_statuses:
            return None
        
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return None
        
        old_status = work_order.status
        work_order = self.update_work_order(work_order_id, {'status': status}, operator)
        
        if work_order:
            if operator:
                self.log_manager.log_work_order_status_change(
                    work_order.work_order_number,
                    old_status,
                    status,
                    operator
                )
            
            order = self.db.query(Order).filter(Order.id == work_order.order_id).first()
            if order:
                work_orders = self.get_work_orders_by_order(order.id)
                all_completed = all(wo.status in ['已完成', '已检验', '已发货'] for wo in work_orders)
                if all_completed:
                    order.status = '已完成'
                    order.updated_at = datetime.now()
                    self.db.commit()
        
        return work_order
    
    def batch_update_status(self, work_order_ids: list, status: str, operator: str = None) -> list:
        valid_statuses = ['待生产', '生产中', '已完成', '已检验', '已发货', '已取消']
        if status not in valid_statuses:
            return []
        
        updated_orders = []
        for wo_id in work_order_ids:
            work_order = self.update_work_order_status(wo_id, status, operator)
            if work_order:
                updated_orders.append(work_order)
        
        return updated_orders
    
    def batch_update_priority(self, work_order_ids: list, priority: int, operator: str = None) -> list:
        if priority < 1 or priority > 5:
            return []
        
        updated_orders = []
        for wo_id in work_order_ids:
            work_order = self.update_work_order(wo_id, {'priority': priority}, operator)
            if work_order:
                updated_orders.append(work_order)
        
        return updated_orders
    
    def delete_work_order(self, work_order_id: int, operator: str = None) -> bool:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return False
        
        work_order_number = work_order.work_order_number
        self.db.delete(work_order)
        self.db.commit()
        
        return True
    
    def search_work_orders(self, keyword: str) -> list:
        return self.db.query(WorkOrder).filter(
            (WorkOrder.work_order_number.like(f'%{keyword}%')) |
            (WorkOrder.product_name.like(f'%{keyword}%')) |
            (WorkOrder.paper_type.like(f'%{keyword}%'))
        ).order_by(WorkOrder.created_at.desc()).all()
    
    def get_work_order_statistics(self) -> dict:
        total = self.db.query(WorkOrder).count()
        pending = self.db.query(WorkOrder).filter(WorkOrder.status == '待生产').count()
        in_production = self.db.query(WorkOrder).filter(WorkOrder.status == '生产中').count()
        completed = self.db.query(WorkOrder).filter(WorkOrder.status == '已完成').count()
        inspected = self.db.query(WorkOrder).filter(WorkOrder.status == '已检验').count()
        shipped = self.db.query(WorkOrder).filter(WorkOrder.status == '已发货').count()
        cancelled = self.db.query(WorkOrder).filter(WorkOrder.status == '已取消').count()
        
        total_quantity = self.db.query(
            __import__('sqlalchemy', fromlist=['func']).func.sum(WorkOrder.quantity)
        ).scalar() or 0
        
        priority_stats = {}
        for p in range(1, 6):
            count = self.db.query(WorkOrder).filter(WorkOrder.priority == p).count()
            priority_stats[p] = count
        
        return {
            'total': total,
            'pending': pending,
            'in_production': in_production,
            'completed': completed,
            'inspected': inspected,
            'shipped': shipped,
            'cancelled': cancelled,
            'total_quantity': total_quantity,
            'priority_distribution': priority_stats
        }
    
    def split_work_order(self, work_order_id: int, split_quantities: list, operator: str = None) -> list:
        original_work_order = self.get_work_order_by_id(work_order_id)
        if not original_work_order:
            return None
        
        total_quantity = sum(split_quantities)
        if total_quantity != original_work_order.quantity:
            return None
        
        new_work_orders = []
        new_work_order_numbers = []
        
        for i, quantity in enumerate(split_quantities):
            if i == 0:
                original_work_order.quantity = quantity
                original_work_order.updated_at = datetime.now()
                new_work_orders.append(original_work_order)
                new_work_order_numbers.append(original_work_order.work_order_number)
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
                    'estimated_hours': original_work_order.estimated_hours * (quantity / original_work_order.quantity) if original_work_order.quantity > 0 else 0,
                    'notes': f'从工单 {original_work_order.work_order_number} 拆分\n{original_work_order.notes or ""}'
                }
                
                new_work_order = WorkOrder(
                    work_order_number=self._generate_work_order_number(),
                    order_id=work_order_data['order_id'],
                    product_name=work_order_data['product_name'],
                    quantity=work_order_data['quantity'],
                    paper_type=work_order_data['paper_type'],
                    paper_size=work_order_data['paper_size'],
                    color_mode=work_order_data['color_mode'],
                    binding_type=work_order_data['binding_type'],
                    status='待生产',
                    priority=work_order_data['priority'],
                    estimated_hours=work_order_data['estimated_hours'],
                    notes=work_order_data['notes']
                )
                
                self.db.add(new_work_order)
                self.db.flush()
                self.db.refresh(new_work_order)
                new_work_orders.append(new_work_order)
                new_work_order_numbers.append(new_work_order.work_order_number)
        
        self.db.commit()
        
        for wo in new_work_orders:
            self.db.refresh(wo)
        
        if operator:
            self.log_manager.log_work_order_split(
                original_work_order.work_order_number,
                new_work_order_numbers,
                operator
            )
        
        return new_work_orders
    
    def merge_work_orders(self, work_order_ids: list, operator: str = None) -> WorkOrder:
        if len(work_order_ids) < 2:
            return None
        
        work_orders = []
        for wo_id in work_order_ids:
            wo = self.get_work_order_by_id(wo_id)
            if wo:
                work_orders.append(wo)
        
        if len(work_orders) < 2:
            return None
        
        reference_wo = work_orders[0]
        merged_numbers = [wo.work_order_number for wo in work_orders]
        
        total_quantity = sum(wo.quantity for wo in work_orders)
        total_estimated_hours = sum(wo.estimated_hours for wo in work_orders)
        
        merged_notes_parts = [f"合并自以下工单: {', '.join(merged_numbers)}"]
        for wo in work_orders:
            if wo.notes:
                merged_notes_parts.append(f"\n--- {wo.work_order_number} ---\n{wo.notes}")
        
        merged_work_order_data = {
            'order_id': reference_wo.order_id,
            'product_name': f'{reference_wo.product_name} (合并)',
            'quantity': total_quantity,
            'paper_type': reference_wo.paper_type,
            'paper_size': reference_wo.paper_size,
            'color_mode': reference_wo.color_mode,
            'binding_type': reference_wo.binding_type,
            'priority': max(wo.priority for wo in work_orders),
            'estimated_hours': total_estimated_hours,
            'notes': ''.join(merged_notes_parts)
        }
        
        merged_work_order = self.create_work_order(merged_work_order_data, operator)
        
        if merged_work_order:
            for wo in work_orders:
                wo.status = '已取消'
                wo.notes = f"{wo.notes or ''}\n已合并到工单: {merged_work_order.work_order_number}"
                wo.updated_at = datetime.now()
            
            self.db.commit()
            
            if operator:
                self.log_manager.log_work_order_merge(
                    merged_numbers,
                    merged_work_order.work_order_number,
                    operator
                )
        
        return merged_work_order
    
    def get_work_orders_by_date_range(self, start_date: datetime, end_date: datetime) -> list:
        return self.db.query(WorkOrder).filter(
            WorkOrder.created_at >= start_date,
            WorkOrder.created_at <= end_date
        ).order_by(WorkOrder.created_at.desc()).all()
    
    def get_urgent_work_orders(self) -> list:
        return self.db.query(WorkOrder).filter(
            WorkOrder.priority >= 4,
            WorkOrder.status.in_(['待生产', '生产中'])
        ).order_by(WorkOrder.priority.desc(), WorkOrder.created_at.desc()).all()
    
    def get_overdue_work_orders(self) -> list:
        from sqlalchemy.orm import aliased
        OrderAlias = aliased(Order)
        
        today = datetime.now().date()
        today_dt = datetime(today.year, today.month, today.day)
        
        return self.db.query(WorkOrder).join(
            OrderAlias, WorkOrder.order_id == OrderAlias.id
        ).filter(
            OrderAlias.delivery_date < today_dt,
            WorkOrder.status.notin_(['已发货', '已取消'])
        ).order_by(OrderAlias.delivery_date.asc()).all()
    
    def copy_work_order(self, work_order_id: int, operator: str = None) -> WorkOrder:
        original_work_order = self.get_work_order_by_id(work_order_id)
        if not original_work_order:
            return None
        
        new_work_order_data = {
            'order_id': original_work_order.order_id,
            'product_name': f'{original_work_order.product_name} (复制)',
            'quantity': original_work_order.quantity,
            'paper_type': original_work_order.paper_type,
            'paper_size': original_work_order.paper_size,
            'color_mode': original_work_order.color_mode,
            'binding_type': original_work_order.binding_type,
            'priority': original_work_order.priority,
            'estimated_hours': original_work_order.estimated_hours,
            'notes': f'复制自工单: {original_work_order.work_order_number}\n{original_work_order.notes or ""}'
        }
        
        return self.create_work_order(new_work_order_data, operator)
    
    def submit_for_approval(self, work_order_id: int, operator: str = None) -> WorkOrder:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return None
        
        if work_order.approval_status == '已审批':
            return work_order
        
        work_order.approval_status = '待审批'
        work_order.updated_at = datetime.now()
        
        approval = WorkOrderApproval(
            work_order_id=work_order_id,
            approval_action='提交审批',
            approver=operator or '系统',
            comments='工单提交审批'
        )
        self.db.add(approval)
        self.db.commit()
        self.db.refresh(work_order)
        
        if operator:
            self.log_manager.log_operation(
                module='工单管理',
                operation='提交审批',
                related_id=work_order_id,
                related_number=work_order.work_order_number,
                operator=operator,
                details=f'工单 {work_order.work_order_number} 提交审批'
            )
        
        return work_order
    
    def approve_work_order(self, work_order_id: int, approver: str, comments: str = '') -> WorkOrder:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return None
        
        if work_order.approval_status != '待审批':
            return None
        
        work_order.approval_status = '已审批'
        work_order.approved_by = approver
        work_order.approved_at = datetime.now()
        work_order.approval_comments = comments
        work_order.updated_at = datetime.now()
        
        approval = WorkOrderApproval(
            work_order_id=work_order_id,
            approval_action='审批通过',
            approver=approver,
            comments=comments
        )
        self.db.add(approval)
        self.db.commit()
        self.db.refresh(work_order)
        
        self.log_manager.log_operation(
            module='工单管理',
            operation='审批通过',
            related_id=work_order_id,
            related_number=work_order.work_order_number,
            operator=approver,
            details=f'工单 {work_order.work_order_number} 审批通过，备注: {comments}'
        )
        
        return work_order
    
    def reject_work_order(self, work_order_id: int, approver: str, comments: str = '') -> WorkOrder:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return None
        
        if work_order.approval_status != '待审批':
            return None
        
        work_order.approval_status = '已拒绝'
        work_order.approved_by = approver
        work_order.approved_at = datetime.now()
        work_order.approval_comments = comments
        work_order.updated_at = datetime.now()
        
        approval = WorkOrderApproval(
            work_order_id=work_order_id,
            approval_action='审批拒绝',
            approver=approver,
            comments=comments
        )
        self.db.add(approval)
        self.db.commit()
        self.db.refresh(work_order)
        
        self.log_manager.log_operation(
            module='工单管理',
            operation='审批拒绝',
            related_id=work_order_id,
            related_number=work_order.work_order_number,
            operator=approver,
            details=f'工单 {work_order.work_order_number} 审批拒绝，原因: {comments}'
        )
        
        return work_order
    
    def get_approval_history(self, work_order_id: int) -> list:
        return self.db.query(WorkOrderApproval).filter(
            WorkOrderApproval.work_order_id == work_order_id
        ).order_by(WorkOrderApproval.approval_time.desc()).all()
    
    def get_work_orders_awaiting_approval(self) -> list:
        return self.db.query(WorkOrder).filter(
            WorkOrder.approval_status == '待审批'
        ).order_by(WorkOrder.created_at.desc()).all()
    
    def add_attachment(self, work_order_id: int, file_name: str, file_path: str, 
                       file_type: str = None, file_size: int = 0, 
                       description: str = '', uploaded_by: str = None) -> WorkOrderAttachment:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return None
        
        if file_type is None:
            _, ext = os.path.splitext(file_name)
            file_type = ext[1:].lower() if ext else 'unknown'
        
        attachment = WorkOrderAttachment(
            work_order_id=work_order_id,
            file_name=file_name,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            description=description,
            uploaded_by=uploaded_by,
            uploaded_at=datetime.now()
        )
        
        self.db.add(attachment)
        self.db.commit()
        self.db.refresh(attachment)
        
        if uploaded_by:
            self.log_manager.log_operation(
                module='工单管理',
                operation='添加附件',
                related_id=work_order_id,
                related_number=work_order.work_order_number,
                operator=uploaded_by,
                details=f'添加工单附件: {file_name}'
            )
        
        return attachment
    
    def get_attachments(self, work_order_id: int) -> list:
        return self.db.query(WorkOrderAttachment).filter(
            WorkOrderAttachment.work_order_id == work_order_id
        ).order_by(WorkOrderAttachment.uploaded_at.desc()).all()
    
    def delete_attachment(self, attachment_id: int, operator: str = None) -> bool:
        attachment = self.db.query(WorkOrderAttachment).filter(
            WorkOrderAttachment.id == attachment_id
        ).first()
        
        if not attachment:
            return False
        
        work_order = self.get_work_order_by_id(attachment.work_order_id)
        work_order_number = work_order.work_order_number if work_order else None
        
        self.db.delete(attachment)
        self.db.commit()
        
        if operator and work_order_number:
            self.log_manager.log_operation(
                module='工单管理',
                operation='删除附件',
                related_id=attachment.work_order_id,
                related_number=work_order_number,
                operator=operator,
                details=f'删除工单附件: {attachment.file_name}'
            )
        
        return True
    
    def get_advanced_work_orders(self, filters: dict = None, order_by: str = 'priority', 
                                  order_direction: str = 'desc') -> list:
        query = self.db.query(WorkOrder)
        
        if filters:
            if filters.get('status'):
                query = query.filter(WorkOrder.status == filters['status'])
            if filters.get('approval_status'):
                query = query.filter(WorkOrder.approval_status == filters['approval_status'])
            if filters.get('priority') is not None:
                query = query.filter(WorkOrder.priority == filters['priority'])
            if filters.get('priority_min') is not None:
                query = query.filter(WorkOrder.priority >= filters['priority_min'])
            if filters.get('keyword'):
                keyword = filters['keyword']
                query = query.filter(
                    (WorkOrder.work_order_number.like(f'%{keyword}%')) |
                    (WorkOrder.product_name.like(f'%{keyword}%')) |
                    (WorkOrder.paper_type.like(f'%{keyword}%'))
                )
            if filters.get('warning_status'):
                query = query.filter(WorkOrder.warning_status == filters['warning_status'])
            if filters.get('created_at_start'):
                query = query.filter(WorkOrder.created_at >= filters['created_at_start'])
            if filters.get('created_at_end'):
                query = query.filter(WorkOrder.created_at <= filters['created_at_end'])
        
        if order_by == 'priority':
            if order_direction == 'desc':
                query = query.order_by(WorkOrder.priority.desc(), WorkOrder.created_at.desc())
            else:
                query = query.order_by(WorkOrder.priority.asc(), WorkOrder.created_at.asc())
        elif order_by == 'created_at':
            if order_direction == 'desc':
                query = query.order_by(WorkOrder.created_at.desc())
            else:
                query = query.order_by(WorkOrder.created_at.asc())
        elif order_by == 'quantity':
            if order_direction == 'desc':
                query = query.order_by(WorkOrder.quantity.desc())
            else:
                query = query.order_by(WorkOrder.quantity.asc())
        elif order_by == 'updated_at':
            if order_direction == 'desc':
                query = query.order_by(WorkOrder.updated_at.desc())
            else:
                query = query.order_by(WorkOrder.updated_at.asc())
        
        return query.all()
    
    def check_and_update_warnings(self) -> dict:
        from sqlalchemy.orm import aliased
        OrderAlias = aliased(Order)
        
        today = datetime.now().date()
        today_dt = datetime(today.year, today.month, today.day)
        three_days_later = today_dt + timedelta(days=3)
        
        urgent_query = self.db.query(WorkOrder).filter(
            WorkOrder.priority >= 4,
            WorkOrder.status.in_(['待生产', '生产中'])
        )
        
        pending_approval_query = self.db.query(WorkOrder).filter(
            WorkOrder.approval_status == '待审批'
        )
        
        soon_due_query = self.db.query(WorkOrder).join(
            OrderAlias, WorkOrder.order_id == OrderAlias.id
        ).filter(
            OrderAlias.delivery_date >= today_dt,
            OrderAlias.delivery_date <= three_days_later,
            WorkOrder.status.notin_(['已发货', '已取消'])
        )
        
        overdue_query = self.db.query(WorkOrder).join(
            OrderAlias, WorkOrder.order_id == OrderAlias.id
        ).filter(
            OrderAlias.delivery_date < today_dt,
            WorkOrder.status.notin_(['已发货', '已取消'])
        )
        
        urgent_wo = urgent_query.all()
        pending_approval_wo = pending_approval_query.all()
        soon_due_wo = soon_due_query.all()
        overdue_wo = overdue_query.all()
        
        for wo in urgent_wo:
            if wo.warning_status != '高优先级':
                wo.warning_status = '高优先级'
                wo.last_warning_at = datetime.now()
        
        for wo in pending_approval_wo:
            if wo.warning_status == '正常':
                wo.warning_status = '待审批'
                wo.last_warning_at = datetime.now()
        
        for wo in soon_due_wo:
            if wo.warning_status == '正常':
                wo.warning_status = '即将逾期'
                wo.last_warning_at = datetime.now()
        
        for wo in overdue_wo:
            wo.warning_status = '已逾期'
            wo.last_warning_at = datetime.now()
        
        self.db.commit()
        
        return {
            'urgent_count': len(urgent_wo),
            'pending_approval_count': len(pending_approval_wo),
            'soon_due_count': len(soon_due_wo),
            'overdue_count': len(overdue_wo),
            'urgent_work_orders': urgent_wo,
            'pending_approval_work_orders': pending_approval_wo,
            'soon_due_work_orders': soon_due_wo,
            'overdue_work_orders': overdue_wo
        }
    
    def get_soon_due_work_orders(self, days: int = 3) -> list:
        from sqlalchemy.orm import aliased
        OrderAlias = aliased(Order)
        
        today = datetime.now().date()
        today_dt = datetime(today.year, today.month, today.day)
        due_date = today_dt + timedelta(days=days)
        
        return self.db.query(WorkOrder).join(
            OrderAlias, WorkOrder.order_id == OrderAlias.id
        ).filter(
            OrderAlias.delivery_date >= today_dt,
            OrderAlias.delivery_date <= due_date,
            WorkOrder.status.notin_(['已发货', '已取消'])
        ).order_by(OrderAlias.delivery_date.asc()).all()
    
    def get_work_orders_by_warning_status(self, warning_status: str) -> list:
        return self.db.query(WorkOrder).filter(
            WorkOrder.warning_status == warning_status
        ).order_by(WorkOrder.priority.desc(), WorkOrder.created_at.desc()).all()
    
    def get_work_orders_by_approval_status(self, approval_status: str) -> list:
        return self.db.query(WorkOrder).filter(
            WorkOrder.approval_status == approval_status
        ).order_by(WorkOrder.created_at.desc()).all()
    
    def set_estimated_completion(self, work_order_id: int, estimated_completion_at: datetime, operator: str = None) -> WorkOrder:
        work_order = self.get_work_order_by_id(work_order_id)
        if not work_order:
            return None
        
        work_order.estimated_completion_at = estimated_completion_at
        work_order.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(work_order)
        
        if operator:
            self.log_manager.log_operation(
                module='工单管理',
                operation='设置预计完成时间',
                related_id=work_order_id,
                related_number=work_order.work_order_number,
                operator=operator,
                details=f'设置工单预计完成时间: {estimated_completion_at.strftime("%Y-%m-%d %H:%M")}'
            )
        
        return work_order
    
    def get_enhanced_statistics(self) -> dict:
        base_stats = self.get_work_order_statistics()
        
        approval_stats = {
            '无需审批': self.db.query(WorkOrder).filter(WorkOrder.approval_status == '无需审批').count(),
            '待审批': self.db.query(WorkOrder).filter(WorkOrder.approval_status == '待审批').count(),
            '已审批': self.db.query(WorkOrder).filter(WorkOrder.approval_status == '已审批').count(),
            '已拒绝': self.db.query(WorkOrder).filter(WorkOrder.approval_status == '已拒绝').count()
        }
        
        warning_stats = {
            '正常': self.db.query(WorkOrder).filter(WorkOrder.warning_status == '正常').count(),
            '高优先级': self.db.query(WorkOrder).filter(WorkOrder.warning_status == '高优先级').count(),
            '待审批': self.db.query(WorkOrder).filter(WorkOrder.warning_status == '待审批').count(),
            '即将逾期': self.db.query(WorkOrder).filter(WorkOrder.warning_status == '即将逾期').count(),
            '已逾期': self.db.query(WorkOrder).filter(WorkOrder.warning_status == '已逾期').count()
        }
        
        warnings = self.check_and_update_warnings()
        
        base_stats['approval_distribution'] = approval_stats
        base_stats['warning_distribution'] = warning_stats
        base_stats['warnings'] = {
            'urgent_count': warnings['urgent_count'],
            'pending_approval_count': warnings['pending_approval_count'],
            'soon_due_count': warnings['soon_due_count'],
            'overdue_count': warnings['overdue_count']
        }
        
        return base_stats
