import sys
import os
from datetime import datetime, timedelta
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, IntPrompt, FloatPrompt
from rich.progress import Progress
from rich import print as rprint

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, init_db
from database.init_db import initialize_database
from modules import (
    OrderManager,
    WorkOrderManager,
    CuttingManager,
    PrintingManager,
    InspectionManager,
    ShippingManager,
    WIPTrackingManager,
    InventoryManager,
    LogManager
)

console = Console()

class PrintingFactorySystem:
    def __init__(self):
        self.db = SessionLocal()
        self.order_manager = OrderManager(self.db)
        self.work_order_manager = WorkOrderManager(self.db)
        self.cutting_manager = CuttingManager(self.db)
        self.printing_manager = PrintingManager(self.db)
        self.inspection_manager = InspectionManager(self.db)
        self.shipping_manager = ShippingManager(self.db)
        self.wip_manager = WIPTrackingManager(self.db)
        self.inventory_manager = InventoryManager(self.db)
        self.log_manager = LogManager(self.db)
    
    def close(self):
        self.db.close()
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def show_main_menu(self):
        self.clear_screen()
        console.print(Panel.fit(
            "[bold blue]印刷厂订单生产系统[/bold blue]\n"
            "[cyan]Printing Factory Order Production System[/cyan]\n\n"
            "[yellow]版本: 1.0.0[/yellow] | [green]日期: 2026-05-01[/green]",
            title="系统主菜单",
            border_style="blue"
        ))
        
        table = Table(show_header=False, box=None)
        table.add_column("选项", style="cyan", width=5)
        table.add_column("功能", style="white", width=30)
        
        menu_items = [
            ("1", "订单管理 - 接单、查询、修改、删除"),
            ("2", "工单管理 - 拆解、合并、批量操作"),
            ("3", "纸张切割 - 切割计划、记录管理"),
            ("4", "印刷记录 - 印刷进度、效率统计"),
            ("5", "成品检验 - 质量检验、缺陷记录"),
            ("6", "发货登记 - 发货安排、物流跟踪"),
            ("7", "在制品跟踪 - 生产进度、工序监控"),
            ("8", "物料库存 - 入库、出库、库存查询"),
            ("9", "操作日志 - 操作记录、查询分析"),
            ("10", "统计报表 - 生产数据、业绩统计"),
            ("11", "系统初始化 - 初始化数据库"),
            ("0", "退出系统")
        ]
        
        for option, desc in menu_items:
            table.add_row(f"[{option}]", desc)
        
        console.print(table)
        console.print("\n[bold yellow]请选择功能选项 (0-11):[/bold yellow] ", end="")
    
    def order_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]订单管理[/bold blue]\n"
                "Order Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "新建订单"),
                ("2", "查询所有订单"),
                ("3", "按订单号查询"),
                ("4", "搜索订单"),
                ("5", "修改订单"),
                ("6", "删除订单"),
                ("7", "订单统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5","6","7"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.create_order()
            elif choice == "2":
                self.list_all_orders()
            elif choice == "3":
                self.get_order_by_number()
            elif choice == "4":
                self.search_orders()
            elif choice == "5":
                self.update_order()
            elif choice == "6":
                self.delete_order()
            elif choice == "7":
                self.show_order_statistics()
    
    def create_order(self):
        console.print(Panel("[bold cyan]新建订单[/bold cyan]", border_style="cyan"))
        
        customer_name = Prompt.ask("客户名称")
        customer_contact = Prompt.ask("联系方式 (可选)", default="")
        total_amount = FloatPrompt.ask("订单金额 (元)", default=0.0)
        
        delivery_days = IntPrompt.ask("交货天数 (默认7天)", default=7)
        delivery_date = datetime.now() + timedelta(days=delivery_days)
        
        notes = Prompt.ask("备注 (可选)", default="")
        
        order_data = {
            'customer_name': customer_name,
            'customer_contact': customer_contact,
            'total_amount': total_amount,
            'delivery_date': delivery_date,
            'notes': notes
        }
        
        order = self.order_manager.create_order(order_data)
        
        if order:
            console.print(f"\n[bold green]订单创建成功！[/bold green]")
            console.print(f"订单号: {order.order_number}")
            console.print(f"客户: {order.customer_name}")
            console.print(f"金额: ¥{order.total_amount:.2f}")
            console.print(f"交货日期: {order.delivery_date.strftime('%Y-%m-%d')}")
        else:
            console.print("\n[bold red]订单创建失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def list_all_orders(self):
        console.print(Panel("[bold cyan]订单列表[/bold cyan]", border_style="cyan"))
        
        status = Prompt.ask("筛选状态 (可选: 待处理/生产中/已完成/已发货/已取消，直接回车显示全部)", default="")
        
        orders = self.order_manager.get_all_orders(status if status else None)
        
        if not orders:
            console.print("[yellow]暂无订单数据[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("订单号", style="cyan")
        table.add_column("客户名称", style="green")
        table.add_column("金额", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("下单日期", style="blue")
        table.add_column("交货日期", style="blue")
        
        status_colors = {
            '待处理': 'yellow',
            '生产中': 'cyan',
            '已完成': 'green',
            '已发货': 'blue',
            '已取消': 'red'
        }
        
        for order in orders:
            status_color = status_colors.get(order.status, 'white')
            table.add_row(
                order.order_number,
                order.customer_name,
                f"¥{order.total_amount:.2f}",
                f"[{status_color}]{order.status}[/{status_color}]",
                order.order_date.strftime('%Y-%m-%d') if order.order_date else "-",
                order.delivery_date.strftime('%Y-%m-%d') if order.delivery_date else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(orders)} 条订单记录")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_order_by_number(self):
        console.print(Panel("[bold cyan]按订单号查询[/bold cyan]", border_style="cyan"))
        
        order_number = Prompt.ask("请输入订单号")
        order = self.order_manager.get_order_by_number(order_number)
        
        if not order:
            console.print(f"[red]未找到订单号为 {order_number} 的订单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_order_details(order)
        Prompt.ask("\n按回车键继续...")
    
    def display_order_details(self, order):
        table = Table(show_header=False, box=None)
        table.add_column("字段", style="cyan", width=15)
        table.add_column("值", style="white")
        
        status_colors = {
            '待处理': 'yellow',
            '生产中': 'cyan',
            '已完成': 'green',
            '已发货': 'blue',
            '已取消': 'red'
        }
        
        table.add_row("订单号", order.order_number)
        table.add_row("客户名称", order.customer_name)
        table.add_row("联系方式", order.customer_contact or "-")
        table.add_row("订单金额", f"¥{order.total_amount:.2f}")
        table.add_row("状态", f"[{status_colors.get(order.status, 'white')}]{order.status}[/{status_colors.get(order.status, 'white')}]")
        table.add_row("下单日期", order.order_date.strftime('%Y-%m-%d %H:%M:%S') if order.order_date else "-")
        table.add_row("交货日期", order.delivery_date.strftime('%Y-%m-%d') if order.delivery_date else "-")
        table.add_row("备注", order.notes or "-")
        
        console.print(Panel(table, title="订单详情", border_style="cyan"))
        
        work_orders = self.work_order_manager.get_work_orders_by_order(order.id)
        if work_orders:
            console.print("\n[bold magenta]关联工单:[/bold magenta]")
            wo_table = Table(show_header=True, header_style="bold magenta")
            wo_table.add_column("工单号", style="cyan")
            wo_table.add_column("产品名称", style="green")
            wo_table.add_column("数量", style="yellow")
            wo_table.add_column("状态", style="bold")
            
            for wo in work_orders:
                wo_table.add_row(wo.work_order_number, wo.product_name, str(wo.quantity), wo.status)
            
            console.print(wo_table)
    
    def search_orders(self):
        console.print(Panel("[bold cyan]搜索订单[/bold cyan]", border_style="cyan"))
        
        keyword = Prompt.ask("请输入搜索关键词 (订单号或客户名称)")
        orders = self.order_manager.search_orders(keyword)
        
        if not orders:
            console.print(f"[yellow]未找到包含 '{keyword}' 的订单[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]找到 {len(orders)} 条匹配的订单:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("订单号", style="cyan")
        table.add_column("客户名称", style="green")
        table.add_column("金额", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("下单日期", style="blue")
        
        for order in orders:
            table.add_row(
                order.order_number,
                order.customer_name,
                f"¥{order.total_amount:.2f}",
                order.status,
                order.order_date.strftime('%Y-%m-%d') if order.order_date else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def update_order(self):
        console.print(Panel("[bold cyan]修改订单[/bold cyan]", border_style="cyan"))
        
        order_number = Prompt.ask("请输入要修改的订单号")
        order = self.order_manager.get_order_by_number(order_number)
        
        if not order:
            console.print(f"[red]未找到订单号为 {order_number} 的订单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_order_details(order)
        
        console.print("\n[bold yellow]请输入新的信息 (直接回车保持不变):[/bold yellow]")
        
        customer_name = Prompt.ask(f"客户名称 ({order.customer_name})", default=order.customer_name)
        customer_contact = Prompt.ask(f"联系方式 ({order.customer_contact or '-'})", default=order.customer_contact or "")
        total_amount = FloatPrompt.ask(f"订单金额 ({order.total_amount:.2f})", default=order.total_amount)
        
        update_data = {
            'customer_name': customer_name,
            'customer_contact': customer_contact,
            'total_amount': total_amount
        }
        
        updated_order = self.order_manager.update_order(order.id, update_data)
        
        if updated_order:
            console.print(f"\n[bold green]订单修改成功！[/bold green]")
            self.display_order_details(updated_order)
        else:
            console.print(f"\n[bold red]订单修改失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def delete_order(self):
        console.print(Panel("[bold cyan]删除订单[/bold cyan]", border_style="cyan"))
        
        order_number = Prompt.ask("请输入要删除的订单号")
        order = self.order_manager.get_order_by_number(order_number)
        
        if not order:
            console.print(f"[red]未找到订单号为 {order_number} 的订单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_order_details(order)
        
        confirm = Prompt.ask("\n[bold red]确定要删除此订单吗？(yes/no)[/bold red]", choices=["yes", "no"])
        
        if confirm == "yes":
            success = self.order_manager.delete_order(order.id)
            if success:
                console.print(f"\n[bold green]订单删除成功！[/bold green]")
            else:
                console.print(f"\n[bold red]订单删除失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消删除操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def show_order_statistics(self):
        console.print(Panel("[bold cyan]订单统计[/bold cyan]", border_style="cyan"))
        
        stats = self.order_manager.get_order_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数量", style="yellow")
        
        table.add_row("总订单数", str(stats['total']))
        table.add_row("[yellow]待处理[/yellow]", str(stats['pending']))
        table.add_row("[cyan]生产中[/cyan]", str(stats['in_production']))
        table.add_row("[green]已完成[/green]", str(stats['completed']))
        table.add_row("[blue]已发货[/blue]", str(stats['shipped']))
        table.add_row("[red]已取消[/red]", str(stats['cancelled']))
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def work_order_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]工单管理[/bold blue]\n"
                "Work Order Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=30)
            
            menu_items = [
                ("1", "新建工单"),
                ("2", "查询所有工单"),
                ("3", "按工单号查询"),
                ("4", "高级筛选工单"),
                ("5", "修改工单"),
                ("6", "更新工单状态"),
                ("7", "拆分工单"),
                ("8", "合并工单"),
                ("9", "复制工单"),
                ("10", "批量更新状态"),
                ("11", "批量更新优先级"),
                ("12", "提交审批"),
                ("13", "待审批工单"),
                ("14", "审批操作"),
                ("15", "附件管理"),
                ("16", "预警提醒"),
                ("17", "工单统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5","6","7","8","9","10","11","12","13","14","15","16","17"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.create_work_order()
            elif choice == "2":
                self.list_all_work_orders()
            elif choice == "3":
                self.get_work_order_by_number()
            elif choice == "4":
                self.advanced_filter_work_orders()
            elif choice == "5":
                self.update_work_order()
            elif choice == "6":
                self.update_work_order_status()
            elif choice == "7":
                self.split_work_order()
            elif choice == "8":
                self.merge_work_orders()
            elif choice == "9":
                self.copy_work_order()
            elif choice == "10":
                self.batch_update_work_order_status()
            elif choice == "11":
                self.batch_update_work_order_priority()
            elif choice == "12":
                self.submit_work_order_for_approval()
            elif choice == "13":
                self.get_work_orders_awaiting_approval()
            elif choice == "14":
                self.approval_operations()
            elif choice == "15":
                self.attachment_management()
            elif choice == "16":
                self.warning_management()
            elif choice == "17":
                self.show_work_order_statistics()
    
    def create_work_order(self):
        console.print(Panel("[bold cyan]新建工单[/bold cyan]", border_style="cyan"))
        
        order_number = Prompt.ask("关联订单号 (可选，直接回车跳过)")
        order_id = None
        
        if order_number:
            order = self.order_manager.get_order_by_number(order_number)
            if order:
                order_id = order.id
                console.print(f"[green]已关联订单: {order.customer_name}[/green]")
            else:
                console.print(f"[yellow]未找到订单号 {order_number}，工单将不关联订单[/yellow]")
        
        product_name = Prompt.ask("产品名称")
        quantity = IntPrompt.ask("生产数量", default=0)
        paper_type = Prompt.ask("纸张类型 (可选)", default="")
        paper_size = Prompt.ask("纸张尺寸 (可选: 大度/正度/A4/A3/16开/32开)", default="")
        color_mode = Prompt.ask("印刷方式 (可选: 黑白/彩色)", default="")
        binding_type = Prompt.ask("装订方式 (可选: 骑马钉/胶装/精装)", default="")
        priority = IntPrompt.ask("优先级 (1-5，数字越大越紧急)", default=1)
        estimated_hours = FloatPrompt.ask("预计工时 (小时)", default=0.0)
        notes = Prompt.ask("备注 (可选)", default="")
        
        work_order_data = {
            'order_id': order_id,
            'product_name': product_name,
            'quantity': quantity,
            'paper_type': paper_type,
            'paper_size': paper_size,
            'color_mode': color_mode,
            'binding_type': binding_type,
            'priority': priority,
            'estimated_hours': estimated_hours,
            'notes': notes
        }
        
        work_order = self.work_order_manager.create_work_order(work_order_data)
        
        if work_order:
            console.print(f"\n[bold green]工单创建成功！[/bold green]")
            console.print(f"工单号: {work_order.work_order_number}")
            console.print(f"产品: {work_order.product_name}")
            console.print(f"数量: {work_order.quantity}")
            console.print(f"状态: {work_order.status}")
        else:
            console.print("\n[bold red]工单创建失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def list_all_work_orders(self):
        console.print(Panel("[bold cyan]工单列表[/bold cyan]", border_style="cyan"))
        
        status = Prompt.ask("筛选状态 (可选: 待生产/生产中/已完成/已检验/已发货/已取消，直接回车显示全部)", default="")
        
        work_orders = self.work_order_manager.get_all_work_orders(status if status else None)
        
        if not work_orders:
            console.print("[yellow]暂无工单数据[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("工单号", style="cyan")
        table.add_column("产品名称", style="green")
        table.add_column("数量", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("优先级", style="red")
        table.add_column("创建日期", style="blue")
        
        status_colors = {
            '待生产': 'yellow',
            '生产中': 'cyan',
            '已完成': 'green',
            '已检验': 'blue',
            '已发货': 'magenta',
            '已取消': 'red'
        }
        
        for wo in work_orders:
            priority_str = "★" * wo.priority + "☆" * (5 - wo.priority)
            status_color = status_colors.get(wo.status, 'white')
            table.add_row(
                wo.work_order_number,
                wo.product_name,
                str(wo.quantity),
                f"[{status_color}]{wo.status}[/{status_color}]",
                f"[red]{priority_str}[/red]",
                wo.created_at.strftime('%Y-%m-%d') if wo.created_at else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(work_orders)} 条工单记录")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_work_order_by_number(self):
        console.print(Panel("[bold cyan]按工单号查询[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_work_order_details(work_order)
        Prompt.ask("\n按回车键继续...")
    
    def display_work_order_details(self, work_order):
        table = Table(show_header=False, box=None)
        table.add_column("字段", style="cyan", width=15)
        table.add_column("值", style="white")
        
        status_colors = {
            '待生产': 'yellow',
            '生产中': 'cyan',
            '已完成': 'green',
            '已检验': 'blue',
            '已发货': 'magenta',
            '已取消': 'red'
        }
        
        table.add_row("工单号", work_order.work_order_number)
        table.add_row("产品名称", work_order.product_name)
        table.add_row("生产数量", str(work_order.quantity))
        table.add_row("纸张类型", work_order.paper_type or "-")
        table.add_row("纸张尺寸", work_order.paper_size or "-")
        table.add_row("印刷方式", work_order.color_mode or "-")
        table.add_row("装订方式", work_order.binding_type or "-")
        table.add_row("优先级", "★" * work_order.priority + "☆" * (5 - work_order.priority))
        table.add_row("预计工时", f"{work_order.estimated_hours:.1f} 小时")
        table.add_row("状态", f"[{status_colors.get(work_order.status, 'white')}]{work_order.status}[/{status_colors.get(work_order.status, 'white')}]")
        table.add_row("创建日期", work_order.created_at.strftime('%Y-%m-%d %H:%M:%S') if work_order.created_at else "-")
        table.add_row("备注", work_order.notes or "-")
        
        console.print(Panel(table, title="工单详情", border_style="cyan"))
    
    def search_work_orders(self):
        console.print(Panel("[bold cyan]搜索工单[/bold cyan]", border_style="cyan"))
        
        keyword = Prompt.ask("请输入搜索关键词 (工单号或产品名称)")
        work_orders = self.work_order_manager.search_work_orders(keyword)
        
        if not work_orders:
            console.print(f"[yellow]未找到包含 '{keyword}' 的工单[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]找到 {len(work_orders)} 条匹配的工单:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("工单号", style="cyan")
        table.add_column("产品名称", style="green")
        table.add_column("数量", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("创建日期", style="blue")
        
        for wo in work_orders:
            table.add_row(
                wo.work_order_number,
                wo.product_name,
                str(wo.quantity),
                wo.status,
                wo.created_at.strftime('%Y-%m-%d') if wo.created_at else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def update_work_order(self):
        console.print(Panel("[bold cyan]修改工单[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入要修改的工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_work_order_details(work_order)
        
        console.print("\n[bold yellow]请输入新的信息 (直接回车保持不变):[/bold yellow]")
        
        product_name = Prompt.ask(f"产品名称 ({work_order.product_name})", default=work_order.product_name)
        quantity = IntPrompt.ask(f"生产数量 ({work_order.quantity})", default=work_order.quantity)
        paper_type = Prompt.ask(f"纸张类型 ({work_order.paper_type or '-'})", default=work_order.paper_type or "")
        paper_size = Prompt.ask(f"纸张尺寸 ({work_order.paper_size or '-'})", default=work_order.paper_size or "")
        color_mode = Prompt.ask(f"印刷方式 ({work_order.color_mode or '-'})", default=work_order.color_mode or "")
        binding_type = Prompt.ask(f"装订方式 ({work_order.binding_type or '-'})", default=work_order.binding_type or "")
        priority = IntPrompt.ask(f"优先级 ({work_order.priority})", default=work_order.priority)
        estimated_hours = FloatPrompt.ask(f"预计工时 ({work_order.estimated_hours:.1f})", default=work_order.estimated_hours)
        
        update_data = {
            'product_name': product_name,
            'quantity': quantity,
            'paper_type': paper_type,
            'paper_size': paper_size,
            'color_mode': color_mode,
            'binding_type': binding_type,
            'priority': priority,
            'estimated_hours': estimated_hours
        }
        
        updated_wo = self.work_order_manager.update_work_order(work_order.id, update_data)
        
        if updated_wo:
            console.print(f"\n[bold green]工单修改成功！[/bold green]")
            self.display_work_order_details(updated_wo)
        else:
            console.print(f"\n[bold red]工单修改失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def update_work_order_status(self):
        console.print(Panel("[bold cyan]更新工单状态[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n当前状态: [bold]{work_order.status}[/bold]")
        
        status_choices = ['待生产', '生产中', '已完成', '已检验', '已发货', '已取消']
        new_status = Prompt.ask(
            "请选择新状态",
            choices=status_choices,
            default=work_order.status
        )
        
        updated_wo = self.work_order_manager.update_work_order_status(work_order.id, new_status)
        
        if updated_wo:
            console.print(f"\n[bold green]工单状态更新成功！[/bold green]")
            console.print(f"新状态: {updated_wo.status}")
        else:
            console.print(f"\n[bold red]工单状态更新失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def split_work_order(self):
        console.print(Panel("[bold cyan]拆分工单[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入要拆分的工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n原工单信息:")
        console.print(f"工单号: {work_order.work_order_number}")
        console.print(f"产品: {work_order.product_name}")
        console.print(f"总数: {work_order.quantity}")
        
        split_count = IntPrompt.ask("请输入拆分数量 (拆分为几个工单)", default=2)
        
        split_quantities = []
        remaining = work_order.quantity
        
        for i in range(split_count):
            if i == split_count - 1:
                qty = remaining
                console.print(f"第 {i+1} 个工单数量 (剩余): {qty}")
            else:
                qty = IntPrompt.ask(f"请输入第 {i+1} 个工单的数量 (剩余 {remaining})", default=remaining // (split_count - i))
                if qty > remaining:
                    console.print(f"[red]数量不能超过剩余数量 {remaining}[/red]")
                    qty = remaining
            split_quantities.append(qty)
            remaining -= qty
        
        confirm = Prompt.ask(f"\n确认拆分数量: {split_quantities} (yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            new_work_orders = self.work_order_manager.split_work_order(work_order.id, split_quantities)
            
            if new_work_orders:
                console.print(f"\n[bold green]工单拆分成功！[/bold green]")
                console.print("\n拆分后的工单:")
                
                for wo in new_work_orders:
                    console.print(f"  - {wo.work_order_number}: {wo.product_name} x {wo.quantity}")
            else:
                console.print(f"\n[bold red]工单拆分失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消拆分操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def show_work_order_statistics(self):
        console.print(Panel("[bold cyan]工单统计[/bold cyan]", border_style="cyan"))
        
        stats = self.work_order_manager.get_work_order_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数量", style="yellow")
        
        table.add_row("总工单数", str(stats['total']))
        table.add_row("总生产数量", str(stats['total_quantity']))
        table.add_row("[yellow]待生产[/yellow]", str(stats['pending']))
        table.add_row("[cyan]生产中[/cyan]", str(stats['in_production']))
        table.add_row("[green]已完成[/green]", str(stats['completed']))
        table.add_row("[blue]已检验[/blue]", str(stats['inspected']))
        table.add_row("[magenta]已发货[/magenta]", str(stats['shipped']))
        table.add_row("[red]已取消[/red]", str(stats['cancelled']))
        
        console.print(table)
        
        if 'priority_distribution' in stats:
            console.print("\n[bold magenta]优先级分布:[/bold magenta]")
            priority_table = Table(show_header=True, header_style="bold magenta")
            priority_table.add_column("优先级", style="cyan")
            priority_table.add_column("数量", style="yellow")
            priority_table.add_column("优先级标识", style="red")
            
            for p, count in stats['priority_distribution'].items():
                priority_str = "★" * p + "☆" * (5 - p)
                priority_table.add_row(str(p), str(count), priority_str)
            
            console.print(priority_table)
        
        Prompt.ask("\n按回车键继续...")
    
    def merge_work_orders(self):
        console.print(Panel("[bold cyan]合并工单[/bold cyan]", border_style="cyan"))
        
        console.print("\n[yellow]提示: 请输入要合并的工单号，用逗号分隔 (例如: WO001,WO002,WO003)[/yellow]")
        
        work_order_numbers_input = Prompt.ask("请输入工单号列表")
        work_order_numbers = [num.strip() for num in work_order_numbers_input.split(',') if num.strip()]
        
        if len(work_order_numbers) < 2:
            console.print("\n[red]请至少输入2个工单号进行合并[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        work_order_ids = []
        work_orders_info = []
        
        for num in work_order_numbers:
            wo = self.work_order_manager.get_work_order_by_number(num)
            if wo:
                work_order_ids.append(wo.id)
                work_orders_info.append(f"{wo.work_order_number}: {wo.product_name} x {wo.quantity}")
            else:
                console.print(f"[yellow]未找到工单号: {num}，将跳过[/yellow]")
        
        if len(work_order_ids) < 2:
            console.print("\n[red]有效的工单号不足2个，无法合并[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print("\n[bold magenta]以下工单将被合并:[/bold magenta]")
        for info in work_orders_info:
            console.print(f"  - {info}")
        
        confirm = Prompt.ask("\n确认合并这些工单吗？(yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            merged_wo = self.work_order_manager.merge_work_orders(work_order_ids)
            
            if merged_wo:
                console.print(f"\n[bold green]工单合并成功！[/bold green]")
                console.print(f"新工单号: {merged_wo.work_order_number}")
                console.print(f"产品名称: {merged_wo.product_name}")
                console.print(f"总数量: {merged_wo.quantity}")
            else:
                console.print(f"\n[bold red]工单合并失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消合并操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def copy_work_order(self):
        console.print(Panel("[bold cyan]复制工单[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入要复制的工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_work_order_details(work_order)
        
        confirm = Prompt.ask("\n确认复制此工单吗？(yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            copied_wo = self.work_order_manager.copy_work_order(work_order.id)
            
            if copied_wo:
                console.print(f"\n[bold green]工单复制成功！[/bold green]")
                console.print(f"新工单号: {copied_wo.work_order_number}")
                console.print(f"产品名称: {copied_wo.product_name}")
                console.print(f"数量: {copied_wo.quantity}")
            else:
                console.print(f"\n[bold red]工单复制失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消复制操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def batch_update_work_order_status(self):
        console.print(Panel("[bold cyan]批量更新工单状态[/bold cyan]", border_style="cyan"))
        
        console.print("\n[yellow]提示: 请输入要更新的工单号，用逗号分隔 (例如: WO001,WO002,WO003)[/yellow]")
        
        work_order_numbers_input = Prompt.ask("请输入工单号列表")
        work_order_numbers = [num.strip() for num in work_order_numbers_input.split(',') if num.strip()]
        
        if len(work_order_numbers) < 1:
            console.print("\n[red]请至少输入1个工单号[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        work_order_ids = []
        for num in work_order_numbers:
            wo = self.work_order_manager.get_work_order_by_number(num)
            if wo:
                work_order_ids.append(wo.id)
            else:
                console.print(f"[yellow]未找到工单号: {num}，将跳过[/yellow]")
        
        if not work_order_ids:
            console.print("\n[red]没有有效的工单号[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        status_choices = ['待生产', '生产中', '已完成', '已检验', '已发货', '已取消']
        new_status = Prompt.ask("请选择新状态", choices=status_choices)
        
        confirm = Prompt.ask(f"\n确认将 {len(work_order_ids)} 个工单状态更新为 '{new_status}' 吗？(yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            updated_orders = self.work_order_manager.batch_update_status(work_order_ids, new_status)
            
            if updated_orders:
                console.print(f"\n[bold green]批量更新成功！[/bold green]")
                console.print(f"成功更新了 {len(updated_orders)} 个工单的状态")
            else:
                console.print(f"\n[bold red]批量更新失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消批量更新操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def batch_update_work_order_priority(self):
        console.print(Panel("[bold cyan]批量更新工单优先级[/bold cyan]", border_style="cyan"))
        
        console.print("\n[yellow]提示: 请输入要更新的工单号，用逗号分隔 (例如: WO001,WO002,WO003)[/yellow]")
        
        work_order_numbers_input = Prompt.ask("请输入工单号列表")
        work_order_numbers = [num.strip() for num in work_order_numbers_input.split(',') if num.strip()]
        
        if len(work_order_numbers) < 1:
            console.print("\n[red]请至少输入1个工单号[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        work_order_ids = []
        for num in work_order_numbers:
            wo = self.work_order_manager.get_work_order_by_number(num)
            if wo:
                work_order_ids.append(wo.id)
            else:
                console.print(f"[yellow]未找到工单号: {num}，将跳过[/yellow]")
        
        if not work_order_ids:
            console.print("\n[red]没有有效的工单号[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        new_priority = IntPrompt.ask("请输入新优先级 (1-5，数字越大越紧急)", default=1)
        if new_priority < 1 or new_priority > 5:
            console.print("\n[red]优先级必须在1-5之间[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        priority_str = "★" * new_priority + "☆" * (5 - new_priority)
        
        confirm = Prompt.ask(f"\n确认将 {len(work_order_ids)} 个工单优先级更新为 '{priority_str}' 吗？(yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            updated_orders = self.work_order_manager.batch_update_priority(work_order_ids, new_priority)
            
            if updated_orders:
                console.print(f"\n[bold green]批量更新成功！[/bold green]")
                console.print(f"成功更新了 {len(updated_orders)} 个工单的优先级")
            else:
                console.print(f"\n[bold red]批量更新失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消批量更新操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_urgent_work_orders(self):
        console.print(Panel("[bold cyan]紧急工单查询[/bold cyan]", border_style="cyan"))
        
        work_orders = self.work_order_manager.get_urgent_work_orders()
        
        if not work_orders:
            console.print("[yellow]暂无紧急工单 (优先级 >= 4)[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold red]找到 {len(work_orders)} 个紧急工单 (优先级 >= 4):[/bold red]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("工单号", style="cyan")
        table.add_column("产品名称", style="green")
        table.add_column("数量", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("优先级", style="red")
        
        for wo in work_orders:
            priority_str = "★" * wo.priority + "☆" * (5 - wo.priority)
            table.add_row(
                wo.work_order_number,
                wo.product_name,
                str(wo.quantity),
                wo.status,
                f"[red]{priority_str}[/red]"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def get_overdue_work_orders(self):
        console.print(Panel("[bold cyan]逾期工单查询[/bold cyan]", border_style="cyan"))
        
        work_orders = self.work_order_manager.get_overdue_work_orders()
        
        if not work_orders:
            console.print("[yellow]暂无逾期工单[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold red]找到 {len(work_orders)} 个逾期工单:[/bold red]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("工单号", style="cyan")
        table.add_column("产品名称", style="green")
        table.add_column("数量", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("优先级", style="red")
        
        for wo in work_orders:
            priority_str = "★" * wo.priority + "☆" * (5 - wo.priority)
            table.add_row(
                wo.work_order_number,
                wo.product_name,
                str(wo.quantity),
                wo.status,
                f"[red]{priority_str}[/red]"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def advanced_filter_work_orders(self):
        console.print(Panel("[bold cyan]高级筛选工单[/bold cyan]", border_style="cyan"))
        
        filters = {}
        
        status_choices = ['待生产', '生产中', '已完成', '已检验', '已发货', '已取消', '']
        status = Prompt.ask("筛选状态 (可选，直接回车跳过)", choices=status_choices, default="")
        if status:
            filters['status'] = status
        
        approval_choices = ['无需审批', '待审批', '已审批', '已拒绝', '']
        approval_status = Prompt.ask("筛选审批状态 (可选，直接回车跳过)", choices=approval_choices, default="")
        if approval_status:
            filters['approval_status'] = approval_status
        
        priority = IntPrompt.ask("筛选优先级 (1-5，输入0跳过)", default=0)
        if priority >= 1 and priority <= 5:
            filters['priority'] = priority
        
        priority_min = IntPrompt.ask("最低优先级筛选 (1-5，输入0跳过)", default=0)
        if priority_min >= 1 and priority_min <= 5:
            filters['priority_min'] = priority_min
        
        keyword = Prompt.ask("关键词搜索 (可选，直接回车跳过)", default="")
        if keyword:
            filters['keyword'] = keyword
        
        warning_choices = ['正常', '高优先级', '待审批', '即将逾期', '已逾期', '']
        warning_status = Prompt.ask("筛选预警状态 (可选，直接回车跳过)", choices=warning_choices, default="")
        if warning_status:
            filters['warning_status'] = warning_status
        
        order_by_choices = ['priority', 'created_at', 'updated_at', 'quantity']
        order_by = Prompt.ask("排序方式", choices=order_by_choices, default="priority")
        
        order_direction_choices = ['desc', 'asc']
        order_direction = Prompt.ask("排序方向", choices=order_direction_choices, default="desc")
        
        work_orders = self.work_order_manager.get_advanced_work_orders(
            filters=filters if filters else None,
            order_by=order_by,
            order_direction=order_direction
        )
        
        if not work_orders:
            console.print("[yellow]没有找到匹配的工单[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_work_order_table(work_orders, show_approval=True, show_warning=True)
        console.print(f"\n共 {len(work_orders)} 条工单记录")
        Prompt.ask("\n按回车键继续...")
    
    def display_work_order_table(self, work_orders, show_approval=False, show_warning=False):
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("工单号", style="cyan")
        table.add_column("产品名称", style="green")
        table.add_column("数量", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("优先级", style="red")
        
        if show_approval:
            table.add_column("审批状态", style="magenta")
        if show_warning:
            table.add_column("预警状态", style="bold red")
        
        status_colors = {
            '待生产': 'yellow',
            '生产中': 'cyan',
            '已完成': 'green',
            '已检验': 'blue',
            '已发货': 'magenta',
            '已取消': 'red'
        }
        
        approval_colors = {
            '无需审批': 'white',
            '待审批': 'yellow',
            '已审批': 'green',
            '已拒绝': 'red'
        }
        
        warning_colors = {
            '正常': 'white',
            '高优先级': 'yellow',
            '待审批': 'cyan',
            '即将逾期': 'magenta',
            '已逾期': 'red'
        }
        
        for wo in work_orders:
            priority_str = "★" * wo.priority + "☆" * (5 - wo.priority)
            status_color = status_colors.get(wo.status, 'white')
            
            row_data = [
                wo.work_order_number,
                wo.product_name,
                str(wo.quantity),
                f"[{status_color}]{wo.status}[/{status_color}]",
                f"[red]{priority_str}[/red]"
            ]
            
            if show_approval:
                approval_color = approval_colors.get(wo.approval_status, 'white')
                row_data.append(f"[{approval_color}]{wo.approval_status}[/{approval_color}]")
            
            if show_warning:
                warning_color = warning_colors.get(wo.warning_status, 'white')
                row_data.append(f"[{warning_color}]{wo.warning_status}[/{warning_color}]")
            
            table.add_row(*row_data)
        
        console.print(table)
    
    def submit_work_order_for_approval(self):
        console.print(Panel("[bold cyan]提交工单审批[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_work_order_details(work_order)
        
        if work_order.approval_status == '已审批':
            console.print("[yellow]该工单已审批通过，无需再次提交[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        operator = Prompt.ask("操作人 (可选)", default="")
        
        confirm = Prompt.ask(f"\n确认提交工单 {work_order_number} 审批吗？(yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            updated_wo = self.work_order_manager.submit_for_approval(
                work_order.id,
                operator if operator else None
            )
            
            if updated_wo:
                console.print(f"\n[bold green]工单提交审批成功！[/bold green]")
                console.print(f"当前审批状态: {updated_wo.approval_status}")
            else:
                console.print(f"\n[bold red]工单提交审批失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_work_orders_awaiting_approval(self):
        console.print(Panel("[bold cyan]待审批工单列表[/bold cyan]", border_style="cyan"))
        
        work_orders = self.work_order_manager.get_work_orders_awaiting_approval()
        
        if not work_orders:
            console.print("[green]没有待审批的工单[/green]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold yellow]找到 {len(work_orders)} 个待审批工单:[/bold yellow]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("工单号", style="cyan")
        table.add_column("产品名称", style="green")
        table.add_column("数量", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("优先级", style="red")
        table.add_column("创建时间", style="blue")
        
        for wo in work_orders:
            priority_str = "★" * wo.priority + "☆" * (5 - wo.priority)
            table.add_row(
                wo.work_order_number,
                wo.product_name,
                str(wo.quantity),
                wo.status,
                f"[red]{priority_str}[/red]",
                wo.created_at.strftime('%Y-%m-%d %H:%M') if wo.created_at else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def approval_operations(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]审批操作[/bold blue]\n"
                "Approval Operations",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "审批通过"),
                ("2", "审批拒绝"),
                ("3", "查看审批历史"),
                ("0", "返回上级菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.approve_work_order()
            elif choice == "2":
                self.reject_work_order()
            elif choice == "3":
                self.view_approval_history()
    
    def approve_work_order(self):
        console.print(Panel("[bold cyan]审批通过[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        if work_order.approval_status != '待审批':
            console.print(f"[yellow]该工单当前状态为 '{work_order.approval_status}'，无法审批[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_work_order_details(work_order)
        
        approver = Prompt.ask("审批人", default="")
        comments = Prompt.ask("审批备注 (可选)", default="")
        
        confirm = Prompt.ask(f"\n确认审批通过工单 {work_order_number} 吗？(yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            updated_wo = self.work_order_manager.approve_work_order(
                work_order.id,
                approver if approver else "系统",
                comments
            )
            
            if updated_wo:
                console.print(f"\n[bold green]工单审批通过成功！[/bold green]")
                console.print(f"审批人: {updated_wo.approved_by}")
                console.print(f"审批时间: {updated_wo.approved_at.strftime('%Y-%m-%d %H:%M') if updated_wo.approved_at else '-'}")
            else:
                console.print(f"\n[bold red]工单审批失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def reject_work_order(self):
        console.print(Panel("[bold cyan]审批拒绝[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        if work_order.approval_status != '待审批':
            console.print(f"[yellow]该工单当前状态为 '{work_order.approval_status}'，无法审批[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        self.display_work_order_details(work_order)
        
        approver = Prompt.ask("审批人", default="")
        comments = Prompt.ask("拒绝原因 (必填)", default="")
        
        if not comments:
            console.print("[red]请输入拒绝原因[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        confirm = Prompt.ask(f"\n确认审批拒绝工单 {work_order_number} 吗？(yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            updated_wo = self.work_order_manager.reject_work_order(
                work_order.id,
                approver if approver else "系统",
                comments
            )
            
            if updated_wo:
                console.print(f"\n[bold green]工单审批拒绝成功！[/bold green]")
                console.print(f"审批人: {updated_wo.approved_by}")
                console.print(f"拒绝原因: {updated_wo.approval_comments}")
            else:
                console.print(f"\n[bold red]工单审批失败！[/bold red]")
        else:
            console.print("\n[yellow]已取消操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def view_approval_history(self):
        console.print(Panel("[bold cyan]查看审批历史[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        history = self.work_order_manager.get_approval_history(work_order.id)
        
        if not history:
            console.print("[yellow]该工单暂无审批历史记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n工单 {work_order_number} 审批历史:")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("操作", style="cyan")
        table.add_column("审批人", style="green")
        table.add_column("时间", style="blue")
        table.add_column("备注", style="white")
        
        for record in history:
            table.add_row(
                record.approval_action,
                record.approver,
                record.approval_time.strftime('%Y-%m-%d %H:%M') if record.approval_time else "-",
                record.comments or "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def attachment_management(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]附件管理[/bold blue]\n"
                "Attachment Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "查看工单附件"),
                ("2", "添加附件"),
                ("3", "删除附件"),
                ("0", "返回上级菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.view_attachments()
            elif choice == "2":
                self.add_attachment()
            elif choice == "3":
                self.delete_attachment()
    
    def view_attachments(self):
        console.print(Panel("[bold cyan]查看工单附件[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        attachments = self.work_order_manager.get_attachments(work_order.id)
        
        if not attachments:
            console.print("[yellow]该工单暂无附件[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n工单 {work_order_number} 附件列表:")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("文件名", style="green")
        table.add_column("类型", style="yellow")
        table.add_column("大小", style="bold")
        table.add_column("上传人", style="white")
        table.add_column("上传时间", style="blue")
        
        for att in attachments:
            size_str = f"{att.file_size} bytes"
            if att.file_size > 1024:
                size_str = f"{att.file_size / 1024:.1f} KB"
            if att.file_size > 1024 * 1024:
                size_str = f"{att.file_size / (1024 * 1024):.1f} MB"
            
            table.add_row(
                str(att.id),
                att.file_name,
                att.file_type or "-",
                size_str,
                att.uploaded_by or "-",
                att.uploaded_at.strftime('%Y-%m-%d %H:%M') if att.uploaded_at else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def add_attachment(self):
        console.print(Panel("[bold cyan]添加附件[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        file_name = Prompt.ask("文件名")
        file_path = Prompt.ask("文件路径 (可选)", default="")
        file_type = Prompt.ask("文件类型 (例如: pdf, jpg, png, doc)", default="")
        description = Prompt.ask("文件描述 (可选)", default="")
        uploaded_by = Prompt.ask("上传人 (可选)", default="")
        
        if not file_path:
            file_path = f"./attachments/{work_order_number}/{file_name}"
        
        attachment = self.work_order_manager.add_attachment(
            work_order_id=work_order.id,
            file_name=file_name,
            file_path=file_path,
            file_type=file_type if file_type else None,
            description=description,
            uploaded_by=uploaded_by if uploaded_by else None
        )
        
        if attachment:
            console.print(f"\n[bold green]附件添加成功！[/bold green]")
            console.print(f"文件名: {attachment.file_name}")
            console.print(f"文件类型: {attachment.file_type or '-'}")
        else:
            console.print(f"\n[bold red]附件添加失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def delete_attachment(self):
        console.print(Panel("[bold cyan]删除附件[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        attachments = self.work_order_manager.get_attachments(work_order.id)
        
        if not attachments:
            console.print("[yellow]该工单暂无附件[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n工单 {work_order_number} 附件列表:")
        for att in attachments:
            console.print(f"  [{att.id}] {att.file_name}")
        
        attachment_id = IntPrompt.ask("请输入要删除的附件ID", default=0)
        if attachment_id <= 0:
            console.print("[red]请输入有效的附件ID[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        operator = Prompt.ask("操作人 (可选)", default="")
        
        confirm = Prompt.ask(f"\n确认删除附件 ID {attachment_id} 吗？(yes/no)", choices=["yes", "no"])
        
        if confirm == "yes":
            success = self.work_order_manager.delete_attachment(
                attachment_id,
                operator if operator else None
            )
            
            if success:
                console.print(f"\n[bold green]附件删除成功！[/bold green]")
            else:
                console.print(f"\n[bold red]附件删除失败！可能是附件不存在[/bold red]")
        else:
            console.print("\n[yellow]已取消操作[/yellow]")
        
        Prompt.ask("\n按回车键继续...")
    
    def warning_management(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]预警提醒[/bold blue]\n"
                "Warning Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "检查所有预警"),
                ("2", "高优先级工单"),
                ("3", "即将逾期工单"),
                ("4", "已逾期工单"),
                ("5", "待审批预警"),
                ("0", "返回上级菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.check_all_warnings()
            elif choice == "2":
                self.get_high_priority_warnings()
            elif choice == "3":
                self.get_soon_due_warnings()
            elif choice == "4":
                self.get_overdue_warnings()
            elif choice == "5":
                self.get_pending_approval_warnings()
    
    def check_all_warnings(self):
        console.print(Panel("[bold cyan]检查所有预警[/bold cyan]", border_style="cyan"))
        
        warnings = self.work_order_manager.check_and_update_warnings()
        
        console.print("\n[bold magenta]预警检查结果:[/bold magenta]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("预警类型", style="cyan")
        table.add_column("数量", style="yellow")
        
        table.add_row("高优先级工单", f"[yellow]{warnings['urgent_count']}[/yellow]")
        table.add_row("待审批工单", f"[cyan]{warnings['pending_approval_count']}[/cyan]")
        table.add_row("即将逾期工单", f"[magenta]{warnings['soon_due_count']}[/magenta]")
        table.add_row("已逾期工单", f"[red]{warnings['overdue_count']}[/red]")
        
        console.print(table)
        
        total_warnings = (warnings['urgent_count'] + 
                         warnings['pending_approval_count'] + 
                         warnings['soon_due_count'] + 
                         warnings['overdue_count'])
        
        if total_warnings > 0:
            console.print(f"\n[bold red]共 {total_warnings} 个预警需要关注！[/bold red]")
        else:
            console.print(f"\n[bold green]系统运行正常，无预警！[/bold green]")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_high_priority_warnings(self):
        console.print(Panel("[bold cyan]高优先级工单[/bold cyan]", border_style="cyan"))
        
        work_orders = self.work_order_manager.get_work_orders_by_warning_status('高优先级')
        
        if not work_orders:
            console.print("[green]没有高优先级预警工单[/green]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold yellow]找到 {len(work_orders)} 个高优先级工单:[/bold yellow]")
        self.display_work_order_table(work_orders, show_warning=True)
        Prompt.ask("\n按回车键继续...")
    
    def get_soon_due_warnings(self):
        console.print(Panel("[bold cyan]即将逾期工单[/bold cyan]", border_style="cyan"))
        
        days = IntPrompt.ask("请输入天数 (默认3天内)", default=3)
        
        work_orders = self.work_order_manager.get_soon_due_work_orders(days)
        
        if not work_orders:
            console.print(f"[green]未来 {days} 天内没有即将逾期的工单[/green]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold magenta]找到 {len(work_orders)} 个未来 {days} 天内即将逾期的工单:[/bold magenta]")
        self.display_work_order_table(work_orders, show_warning=True)
        Prompt.ask("\n按回车键继续...")
    
    def get_overdue_warnings(self):
        console.print(Panel("[bold cyan]已逾期工单[/bold cyan]", border_style="cyan"))
        
        work_orders = self.work_order_manager.get_work_orders_by_warning_status('已逾期')
        
        if not work_orders:
            console.print("[green]没有已逾期的工单[/green]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold red]找到 {len(work_orders)} 个已逾期工单:[/bold red]")
        self.display_work_order_table(work_orders, show_warning=True)
        Prompt.ask("\n按回车键继续...")
    
    def get_pending_approval_warnings(self):
        console.print(Panel("[bold cyan]待审批预警[/bold cyan]", border_style="cyan"))
        
        work_orders = self.work_order_manager.get_work_orders_by_warning_status('待审批')
        
        if not work_orders:
            console.print("[green]没有待审批预警工单[/green]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold cyan]找到 {len(work_orders)} 个待审批预警工单:[/bold cyan]")
        self.display_work_order_table(work_orders, show_approval=True, show_warning=True)
        Prompt.ask("\n按回车键继续...")
    
    def statistics_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]统计报表[/bold blue]\n"
                "Statistics & Reports",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "订单统计"),
                ("2", "工单统计"),
                ("3", "印刷统计"),
                ("4", "检验统计"),
                ("5", "发货统计"),
                ("6", "在制品统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5","6"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.show_order_statistics()
            elif choice == "2":
                self.show_work_order_statistics()
            elif choice == "3":
                self.show_printing_statistics()
            elif choice == "4":
                self.show_inspection_statistics()
            elif choice == "5":
                self.show_shipping_statistics()
            elif choice == "6":
                self.show_wip_statistics()
    
    def show_printing_statistics(self):
        console.print(Panel("[bold cyan]印刷统计[/bold cyan]", border_style="cyan"))
        
        stats = self.printing_manager.get_printing_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数值", style="yellow")
        
        table.add_row("总印刷记录", str(stats['total_records']))
        table.add_row("今日印刷记录", str(stats['today_records']))
        table.add_row("总印刷张数", str(stats['total_sheets_printed']))
        table.add_row("总浪费张数", str(stats['total_waste_sheets']))
        table.add_row("整体浪费率", f"{stats['overall_waste_rate_percent']}%")
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def show_inspection_statistics(self):
        console.print(Panel("[bold cyan]检验统计[/bold cyan]", border_style="cyan"))
        
        stats = self.inspection_manager.get_inspection_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数值", style="yellow")
        
        table.add_row("总检验记录", str(stats['total_records']))
        table.add_row("今日检验记录", str(stats['today_records']))
        table.add_row("总检验数量", str(stats['total_checked']))
        table.add_row("合格数量", str(stats['total_passed']))
        table.add_row("不合格数量", str(stats['total_failed']))
        table.add_row("合格记录数", str(stats['qualified_records']))
        table.add_row("不合格记录数", str(stats['unqualified_records']))
        table.add_row("整体合格率", f"{stats['overall_pass_rate_percent']}%")
        
        console.print(table)
        
        defect_summary = self.inspection_manager.get_defect_types_summary()
        if defect_summary['defect_types_count'] > 0:
            console.print("\n[bold magenta]缺陷类型分布:[/bold magenta]")
            defect_table = Table(show_header=True, header_style="bold magenta")
            defect_table.add_column("缺陷类型", style="cyan")
            defect_table.add_column("出现次数", style="yellow")
            
            for defect, count in defect_summary['defect_distribution'].items():
                defect_table.add_row(defect, str(count))
            
            console.print(defect_table)
        
        Prompt.ask("\n按回车键继续...")
    
    def show_shipping_statistics(self):
        console.print(Panel("[bold cyan]发货统计[/bold cyan]", border_style="cyan"))
        
        stats = self.shipping_manager.get_shipping_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数值", style="yellow")
        
        table.add_row("总发货记录", str(stats['total_records']))
        table.add_row("待发货", str(stats['pending_shipping']))
        table.add_row("已发货", str(stats['shipped']))
        table.add_row("已签收", str(stats['delivered']))
        table.add_row("今日发货", str(stats['today_shipped']))
        table.add_row("总运费", f"¥{stats['total_shipping_fee']:.2f}")
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def show_wip_statistics(self):
        console.print(Panel("[bold cyan]在制品统计[/bold cyan]", border_style="cyan"))
        
        stats = self.wip_manager.get_wip_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数值", style="yellow")
        
        table.add_row("总WIP记录", str(stats['total_records']))
        table.add_row("进行中", str(stats['active_processes']))
        table.add_row("已完成", str(stats['completed_processes']))
        table.add_row("暂停", str(stats['on_hold_processes']))
        table.add_row("在制品总数量", str(stats['total_wip_quantity']))
        
        console.print(table)
        
        if stats['stage_statistics']:
            console.print("\n[bold magenta]各工序在制品情况:[/bold magenta]")
            stage_table = Table(show_header=True, header_style="bold magenta")
            stage_table.add_column("工序", style="cyan")
            stage_table.add_column("进行中任务数", style="yellow")
            stage_table.add_column("在制品数量", style="green")
            
            for stage, data in stats['stage_statistics'].items():
                stage_table.add_row(stage, str(data['count']), str(data['wip_quantity']))
            
            console.print(stage_table)
        
        Prompt.ask("\n按回车键继续...")
    
    def run(self):
        while True:
            self.show_main_menu()
            choice = input().strip()
            
            if choice == "0":
                console.print("\n[bold green]感谢使用印刷厂订单生产系统，再见！[/bold green]")
                self.close()
                sys.exit(0)
            elif choice == "1":
                self.order_management_menu()
            elif choice == "2":
                self.work_order_management_menu()
            elif choice == "3":
                self.cutting_management_menu()
            elif choice == "4":
                self.printing_management_menu()
            elif choice == "5":
                self.inspection_management_menu()
            elif choice == "6":
                self.shipping_management_menu()
            elif choice == "7":
                self.wip_management_menu()
            elif choice == "8":
                self.inventory_management_menu()
            elif choice == "9":
                self.log_management_menu()
            elif choice == "10":
                self.statistics_menu()
            elif choice == "11":
                self.initialize_system()
            else:
                console.print("\n[bold red]无效的选项，请重新选择！[/bold red]")
                Prompt.ask("\n按回车键继续...")
    
    def cutting_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]纸张切割管理[/bold blue]\n"
                "Paper Cutting Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "计算切割方案"),
                ("2", "新建切割记录"),
                ("3", "查询所有切割记录"),
                ("4", "按工单查询切割记录"),
                ("5", "切割统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.calculate_cutting_plan()
            elif choice == "2":
                self.create_cutting_record()
            elif choice == "3":
                self.list_all_cutting_records()
            elif choice == "4":
                self.get_cutting_records_by_work_order()
            elif choice == "5":
                self.show_cutting_statistics()
    
    def calculate_cutting_plan(self):
        console.print(Panel("[bold cyan]计算切割方案[/bold cyan]", border_style="cyan"))
        
        paper_sizes = ['大度', '正度', 'A0', 'A1', 'A2', 'A3', 'A4', 'A5', '16开', '32开']
        cut_sizes = ['16开', '32开', 'A4', 'A5', 'A6', '名片']
        
        console.print("\n可用纸张尺寸: " + ", ".join(paper_sizes))
        paper_size = Prompt.ask("请选择纸张尺寸", choices=paper_sizes)
        
        console.print("\n可用成品尺寸: " + ", ".join(cut_sizes))
        cut_size = Prompt.ask("请选择成品尺寸", choices=cut_sizes)
        
        quantity = IntPrompt.ask("请输入需要的成品数量", default=1000)
        
        plan = self.cutting_manager.calculate_cutting_plan(paper_size, cut_size, quantity)
        
        if plan:
            console.print("\n[bold green]切割方案计算结果:[/bold green]")
            
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("项目", style="cyan")
            table.add_column("值", style="yellow")
            
            table.add_row("纸张尺寸", plan['paper_size'])
            table.add_row("纸张规格", plan['paper_dimensions'])
            table.add_row("成品尺寸", plan['cut_size'])
            table.add_row("成品规格", plan['cut_dimensions'])
            table.add_row("每张纸可切数量", str(plan['per_sheet']))
            table.add_row("排版方式", plan['layout'])
            table.add_row("需要的成品数量", str(plan['total_quantity']))
            table.add_row("需要的纸张数", str(plan['sheets_needed']))
            table.add_row("裁切后多余数量", str(plan['waste_per_sheet']))
            
            console.print(table)
        else:
            console.print("\n[bold red]无法计算切割方案，请检查输入参数！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def create_cutting_record(self):
        console.print(Panel("[bold cyan]新建切割记录[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("关联工单号 (可选，直接回车跳过)")
        work_order_id = None
        
        if work_order_number:
            work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
            if work_order:
                work_order_id = work_order.id
                console.print(f"[green]已关联工单: {work_order.product_name}[/green]")
            else:
                console.print(f"[yellow]未找到工单号 {work_order_number}[/yellow]")
        
        paper_type = Prompt.ask("纸张类型 (可选)", default="")
        paper_size = Prompt.ask("纸张尺寸 (可选)", default="")
        cut_size = Prompt.ask("裁切尺寸 (可选)", default="")
        quantity = IntPrompt.ask("裁切数量", default=0)
        operator = Prompt.ask("操作人员 (可选)", default="")
        notes = Prompt.ask("备注 (可选)", default="")
        
        cutting_data = {
            'work_order_id': work_order_id,
            'paper_type': paper_type,
            'paper_size': paper_size,
            'cut_size': cut_size,
            'quantity': quantity,
            'operator': operator,
            'notes': notes
        }
        
        cutting_record = self.cutting_manager.create_cutting_record(cutting_data)
        
        if cutting_record:
            console.print(f"\n[bold green]切割记录创建成功！[/bold green]")
            console.print(f"记录ID: {cutting_record.id}")
            console.print(f"裁切数量: {cutting_record.quantity}")
        else:
            console.print("\n[bold red]切割记录创建失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def list_all_cutting_records(self):
        console.print(Panel("[bold cyan]切割记录列表[/bold cyan]", border_style="cyan"))
        
        records = self.cutting_manager.get_all_cutting_records()
        
        if not records:
            console.print("[yellow]暂无切割记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("纸张类型", style="green")
        table.add_column("裁切尺寸", style="yellow")
        table.add_column("数量", style="yellow")
        table.add_column("操作人员", style="white")
        table.add_column("裁切时间", style="blue")
        
        for record in records:
            table.add_row(
                str(record.id),
                record.paper_type or "-",
                record.cut_size or "-",
                str(record.quantity),
                record.operator or "-",
                record.cutting_time.strftime('%Y-%m-%d %H:%M') if record.cutting_time else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(records)} 条切割记录")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_cutting_records_by_work_order(self):
        console.print(Panel("[bold cyan]按工单查询切割记录[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        records = self.cutting_manager.get_cutting_records_by_work_order(work_order.id)
        
        if not records:
            console.print(f"[yellow]工单 {work_order_number} 暂无切割记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]工单 {work_order_number} 的切割记录:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("纸张类型", style="green")
        table.add_column("裁切尺寸", style="yellow")
        table.add_column("数量", style="yellow")
        table.add_column("操作人员", style="white")
        table.add_column("裁切时间", style="blue")
        
        for record in records:
            table.add_row(
                str(record.id),
                record.paper_type or "-",
                record.cut_size or "-",
                str(record.quantity),
                record.operator or "-",
                record.cutting_time.strftime('%Y-%m-%d %H:%M') if record.cutting_time else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def show_cutting_statistics(self):
        console.print(Panel("[bold cyan]切割统计[/bold cyan]", border_style="cyan"))
        
        stats = self.cutting_manager.get_cutting_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数值", style="yellow")
        
        table.add_row("总切割记录", str(stats['total_records']))
        table.add_row("今日切割记录", str(stats['today_records']))
        table.add_row("总裁切数量", str(stats['total_quantity_cut']))
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def printing_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]印刷记录管理[/bold blue]\n"
                "Printing Record Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "开始印刷"),
                ("2", "结束印刷"),
                ("3", "新建印刷记录"),
                ("4", "查询所有印刷记录"),
                ("5", "按工单查询印刷记录"),
                ("6", "印刷统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5","6"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.start_printing()
            elif choice == "2":
                self.end_printing()
            elif choice == "3":
                self.create_printing_record()
            elif choice == "4":
                self.list_all_printing_records()
            elif choice == "5":
                self.get_printing_records_by_work_order()
            elif choice == "6":
                self.show_printing_statistics()
    
    def start_printing(self):
        console.print(Panel("[bold cyan]开始印刷[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        machine_number = Prompt.ask("请输入机台号")
        operator = Prompt.ask("请输入操作人员")
        
        printing_record = self.printing_manager.start_printing(work_order.id, machine_number, operator)
        
        if printing_record:
            console.print(f"\n[bold green]印刷已开始！[/bold green]")
            console.print(f"记录ID: {printing_record.id}")
            console.print(f"机台号: {printing_record.machine_number}")
            console.print(f"开始时间: {printing_record.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        else:
            console.print("\n[bold red]开始印刷失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def end_printing(self):
        console.print(Panel("[bold cyan]结束印刷[/bold cyan]", border_style="cyan"))
        
        printing_id = IntPrompt.ask("请输入印刷记录ID")
        printing_record = self.printing_manager.get_printing_record_by_id(printing_id)
        
        if not printing_record:
            console.print(f"[red]未找到ID为 {printing_id} 的印刷记录[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        if printing_record.end_time:
            console.print(f"[yellow]该印刷记录已结束，结束时间: {printing_record.end_time}[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        sheets_printed = IntPrompt.ask("请输入印刷张数 (含废张)", default=0)
        waste_sheets = IntPrompt.ask("请输入废张数量", default=0)
        notes = Prompt.ask("备注 (可选)", default="")
        
        updated_record = self.printing_manager.end_printing(printing_id, sheets_printed, waste_sheets, notes)
        
        if updated_record:
            console.print(f"\n[bold green]印刷已结束！[/bold green]")
            
            efficiency = self.printing_manager.calculate_printing_efficiency(updated_record)
            if efficiency:
                console.print("\n[bold magenta]印刷效率统计:[/bold magenta]")
                table = Table(show_header=True, header_style="bold magenta")
                table.add_column("项目", style="cyan")
                table.add_column("值", style="yellow")
                
                table.add_row("印刷时长", f"{efficiency['duration_hours']} 小时")
                table.add_row("印刷张数", str(efficiency['sheets_printed']))
                table.add_row("浪费张数", str(efficiency['waste_sheets']))
                table.add_row("印刷效率", f"{efficiency['sheets_per_hour']} 张/小时")
                table.add_row("浪费率", f"{efficiency['waste_rate_percent']}%")
                
                console.print(table)
        else:
            console.print("\n[bold red]结束印刷失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def create_printing_record(self):
        console.print(Panel("[bold cyan]新建印刷记录[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("关联工单号 (可选，直接回车跳过)")
        work_order_id = None
        
        if work_order_number:
            work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
            if work_order:
                work_order_id = work_order.id
                console.print(f"[green]已关联工单: {work_order.product_name}[/green]")
        
        machine_number = Prompt.ask("机台号 (可选)", default="")
        sheets_printed = IntPrompt.ask("印刷张数", default=0)
        waste_sheets = IntPrompt.ask("废张数量", default=0)
        operator = Prompt.ask("操作人员 (可选)", default="")
        ink_type = Prompt.ask("油墨类型 (可选)", default="")
        notes = Prompt.ask("备注 (可选)", default="")
        
        printing_data = {
            'work_order_id': work_order_id,
            'machine_number': machine_number,
            'sheets_printed': sheets_printed,
            'waste_sheets': waste_sheets,
            'operator': operator,
            'ink_type': ink_type,
            'notes': notes,
            'start_time': datetime.now(),
            'end_time': datetime.now()
        }
        
        printing_record = self.printing_manager.create_printing_record(printing_data)
        
        if printing_record:
            console.print(f"\n[bold green]印刷记录创建成功！[/bold green]")
            console.print(f"记录ID: {printing_record.id}")
        else:
            console.print("\n[bold red]印刷记录创建失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def list_all_printing_records(self):
        console.print(Panel("[bold cyan]印刷记录列表[/bold cyan]", border_style="cyan"))
        
        records = self.printing_manager.get_all_printing_records()
        
        if not records:
            console.print("[yellow]暂无印刷记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("机台号", style="green")
        table.add_column("印刷张数", style="yellow")
        table.add_column("废张", style="red")
        table.add_column("操作人员", style="white")
        table.add_column("状态", style="bold")
        table.add_column("开始时间", style="blue")
        
        for record in records:
            status = "进行中" if not record.end_time else "已完成"
            status_color = "cyan" if not record.end_time else "green"
            table.add_row(
                str(record.id),
                record.machine_number or "-",
                str(record.sheets_printed),
                str(record.waste_sheets),
                record.operator or "-",
                f"[{status_color}]{status}[/{status_color}]",
                record.start_time.strftime('%Y-%m-%d %H:%M') if record.start_time else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(records)} 条印刷记录")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_printing_records_by_work_order(self):
        console.print(Panel("[bold cyan]按工单查询印刷记录[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        records = self.printing_manager.get_printing_records_by_work_order(work_order.id)
        
        if not records:
            console.print(f"[yellow]工单 {work_order_number} 暂无印刷记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]工单 {work_order_number} 的印刷记录:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("机台号", style="green")
        table.add_column("印刷张数", style="yellow")
        table.add_column("废张", style="red")
        table.add_column("状态", style="bold")
        table.add_column("开始时间", style="blue")
        
        for record in records:
            status = "进行中" if not record.end_time else "已完成"
            status_color = "cyan" if not record.end_time else "green"
            table.add_row(
                str(record.id),
                record.machine_number or "-",
                str(record.sheets_printed),
                str(record.waste_sheets),
                f"[{status_color}]{status}[/{status_color}]",
                record.start_time.strftime('%Y-%m-%d %H:%M') if record.start_time else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def inspection_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]成品检验管理[/bold blue]\n"
                "Quality Inspection Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "新建检验记录"),
                ("2", "查询所有检验记录"),
                ("3", "按工单查询检验记录"),
                ("4", "检验统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.create_inspection_record()
            elif choice == "2":
                self.list_all_inspection_records()
            elif choice == "3":
                self.get_inspection_records_by_work_order()
            elif choice == "4":
                self.show_inspection_statistics()
    
    def create_inspection_record(self):
        console.print(Panel("[bold cyan]新建检验记录[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("关联工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        inspector = Prompt.ask("检验人员")
        total_checked = IntPrompt.ask("检验数量", default=0)
        passed = IntPrompt.ask("合格数量", default=0)
        failed = IntPrompt.ask("不合格数量", default=0)
        defect_types = Prompt.ask("缺陷类型 (多个用逗号分隔，可选)", default="")
        notes = Prompt.ask("备注 (可选)", default="")
        
        inspection_data = {
            'work_order_id': work_order.id,
            'inspector': inspector,
            'total_checked': total_checked,
            'passed': passed,
            'failed': failed,
            'defect_types': defect_types,
            'notes': notes
        }
        
        inspection_record = self.inspection_manager.create_inspection_record(inspection_data)
        
        if inspection_record:
            console.print(f"\n[bold green]检验记录创建成功！[/bold green]")
            console.print(f"记录ID: {inspection_record.id}")
            console.print(f"检验结果: {inspection_record.result}")
            
            quality = self.inspection_manager.calculate_quality_rate(inspection_record)
            if quality:
                console.print(f"合格率: {quality['pass_rate_percent']}%")
        else:
            console.print("\n[bold red]检验记录创建失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def list_all_inspection_records(self):
        console.print(Panel("[bold cyan]检验记录列表[/bold cyan]", border_style="cyan"))
        
        records = self.inspection_manager.get_all_inspection_records()
        
        if not records:
            console.print("[yellow]暂无检验记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("检验人员", style="green")
        table.add_column("检验数量", style="yellow")
        table.add_column("合格", style="green")
        table.add_column("不合格", style="red")
        table.add_column("结果", style="bold")
        table.add_column("检验日期", style="blue")
        
        for record in records:
            result_color = "green" if record.result == "合格" else "red"
            table.add_row(
                str(record.id),
                record.inspector or "-",
                str(record.total_checked),
                str(record.passed),
                str(record.failed),
                f"[{result_color}]{record.result}[/{result_color}]",
                record.inspection_date.strftime('%Y-%m-%d') if record.inspection_date else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(records)} 条检验记录")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_inspection_records_by_work_order(self):
        console.print(Panel("[bold cyan]按工单查询检验记录[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        records = self.inspection_manager.get_inspection_records_by_work_order(work_order.id)
        
        if not records:
            console.print(f"[yellow]工单 {work_order_number} 暂无检验记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]工单 {work_order_number} 的检验记录:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("检验人员", style="green")
        table.add_column("检验数量", style="yellow")
        table.add_column("合格", style="green")
        table.add_column("不合格", style="red")
        table.add_column("结果", style="bold")
        table.add_column("检验日期", style="blue")
        
        for record in records:
            result_color = "green" if record.result == "合格" else "red"
            table.add_row(
                str(record.id),
                record.inspector or "-",
                str(record.total_checked),
                str(record.passed),
                str(record.failed),
                f"[{result_color}]{record.result}[/{result_color}]",
                record.inspection_date.strftime('%Y-%m-%d') if record.inspection_date else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def shipping_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]发货登记管理[/bold blue]\n"
                "Shipping Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "新建发货记录"),
                ("2", "查询所有发货记录"),
                ("3", "按订单查询发货记录"),
                ("4", "搜索发货记录"),
                ("5", "发货"),
                ("6", "签收确认"),
                ("7", "估算运费"),
                ("8", "发货统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5","6","7","8"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.create_shipping_record()
            elif choice == "2":
                self.list_all_shipping_records()
            elif choice == "3":
                self.get_shipping_records_by_order()
            elif choice == "4":
                self.search_shipping_records()
            elif choice == "5":
                self.ship_order()
            elif choice == "6":
                self.receive_order()
            elif choice == "7":
                self.calculate_shipping_estimate()
            elif choice == "8":
                self.show_shipping_statistics()
    
    def create_shipping_record(self):
        console.print(Panel("[bold cyan]新建发货记录[/bold cyan]", border_style="cyan"))
        
        order_number = Prompt.ask("关联订单号")
        order = self.order_manager.get_order_by_number(order_number)
        
        if not order:
            console.print(f"[red]未找到订单号为 {order_number} 的订单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        shipping_method = Prompt.ask("发货方式 (顺丰速运/京东物流/德邦快递/普通物流)", default="普通物流")
        receiver_name = Prompt.ask("收货人姓名", default=order.customer_name)
        receiver_address = Prompt.ask("收货地址")
        receiver_contact = Prompt.ask("联系电话", default=order.customer_contact or "")
        packages = IntPrompt.ask("包裹数量", default=1)
        weight = FloatPrompt.ask("重量 (kg)", default=0.0)
        shipping_fee = FloatPrompt.ask("运费 (元)", default=0.0)
        notes = Prompt.ask("备注 (可选)", default="")
        
        shipping_data = {
            'order_id': order.id,
            'shipping_method': shipping_method,
            'receiver_name': receiver_name,
            'receiver_address': receiver_address,
            'receiver_contact': receiver_contact,
            'packages': packages,
            'weight': weight,
            'shipping_fee': shipping_fee,
            'notes': notes
        }
        
        shipping_record = self.shipping_manager.create_shipping_record(shipping_data)
        
        if shipping_record:
            console.print(f"\n[bold green]发货记录创建成功！[/bold green]")
            console.print(f"发货单号: {shipping_record.shipping_number}")
        else:
            console.print("\n[bold red]发货记录创建失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def list_all_shipping_records(self):
        console.print(Panel("[bold cyan]发货记录列表[/bold cyan]", border_style="cyan"))
        
        status = Prompt.ask("筛选状态 (可选: 待发货/已发货/已签收，直接回车显示全部)", default="")
        
        records = self.shipping_manager.get_all_shipping_records(status if status else None)
        
        if not records:
            console.print("[yellow]暂无发货记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("发货单号", style="cyan")
        table.add_column("收货人", style="green")
        table.add_column("包裹数", style="yellow")
        table.add_column("重量", style="yellow")
        table.add_column("运费", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("发货日期", style="blue")
        
        status_colors = {
            '待发货': 'yellow',
            '已发货': 'cyan',
            '已签收': 'green'
        }
        
        for record in records:
            status_color = status_colors.get(record.status, 'white')
            table.add_row(
                record.shipping_number,
                record.receiver_name or "-",
                str(record.packages),
                f"{record.weight:.2f}kg",
                f"¥{record.shipping_fee:.2f}",
                f"[{status_color}]{record.status}[/{status_color}]",
                record.shipping_date.strftime('%Y-%m-%d') if record.shipping_date else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(records)} 条发货记录")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_shipping_records_by_order(self):
        console.print(Panel("[bold cyan]按订单查询发货记录[/bold cyan]", border_style="cyan"))
        
        order_number = Prompt.ask("请输入订单号")
        order = self.order_manager.get_order_by_number(order_number)
        
        if not order:
            console.print(f"[red]未找到订单号为 {order_number} 的订单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        records = self.shipping_manager.get_shipping_records_by_order(order.id)
        
        if not records:
            console.print(f"[yellow]订单 {order_number} 暂无发货记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]订单 {order_number} 的发货记录:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("发货单号", style="cyan")
        table.add_column("收货人", style="green")
        table.add_column("包裹数", style="yellow")
        table.add_column("重量", style="yellow")
        table.add_column("运费", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("发货日期", style="blue")
        
        for record in records:
            table.add_row(
                record.shipping_number,
                record.receiver_name or "-",
                str(record.packages),
                f"{record.weight:.2f}kg",
                f"¥{record.shipping_fee:.2f}",
                record.status,
                record.shipping_date.strftime('%Y-%m-%d') if record.shipping_date else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def search_shipping_records(self):
        console.print(Panel("[bold cyan]搜索发货记录[/bold cyan]", border_style="cyan"))
        
        keyword = Prompt.ask("请输入搜索关键词 (发货单号/收货人/物流单号)")
        records = self.shipping_manager.search_shipping_records(keyword)
        
        if not records:
            console.print(f"[yellow]未找到包含 '{keyword}' 的发货记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]找到 {len(records)} 条匹配的发货记录:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("发货单号", style="cyan")
        table.add_column("收货人", style="green")
        table.add_column("包裹数", style="yellow")
        table.add_column("重量", style="yellow")
        table.add_column("状态", style="bold")
        table.add_column("发货日期", style="blue")
        
        for record in records:
            table.add_row(
                record.shipping_number,
                record.receiver_name or "-",
                str(record.packages),
                f"{record.weight:.2f}kg",
                record.status,
                record.shipping_date.strftime('%Y-%m-%d') if record.shipping_date else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def ship_order(self):
        console.print(Panel("[bold cyan]发货[/bold cyan]", border_style="cyan"))
        
        shipping_number = Prompt.ask("请输入发货单号")
        shipping_record = self.shipping_manager.get_shipping_record_by_number(shipping_number)
        
        if not shipping_record:
            console.print(f"[red]未找到发货单号为 {shipping_number} 的发货记录[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        if shipping_record.status != '待发货':
            console.print(f"[yellow]该发货记录状态为 '{shipping_record.status}'，无法重复发货[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        tracking_number = Prompt.ask("物流单号 (可选)", default="")
        
        updated_record = self.shipping_manager.ship_order(shipping_record.id, tracking_number)
        
        if updated_record:
            console.print(f"\n[bold green]发货成功！[/bold green]")
            console.print(f"发货单号: {updated_record.shipping_number}")
            console.print(f"状态: {updated_record.status}")
            if tracking_number:
                console.print(f"物流单号: {tracking_number}")
        else:
            console.print("\n[bold red]发货失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def receive_order(self):
        console.print(Panel("[bold cyan]签收确认[/bold cyan]", border_style="cyan"))
        
        shipping_number = Prompt.ask("请输入发货单号")
        shipping_record = self.shipping_manager.get_shipping_record_by_number(shipping_number)
        
        if not shipping_record:
            console.print(f"[red]未找到发货单号为 {shipping_number} 的发货记录[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        if shipping_record.status != '已发货':
            console.print(f"[yellow]该发货记录状态为 '{shipping_record.status}'，无法签收[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        updated_record = self.shipping_manager.receive_order(shipping_record.id)
        
        if updated_record:
            console.print(f"\n[bold green]签收成功！[/bold green]")
            console.print(f"发货单号: {updated_record.shipping_number}")
            console.print(f"状态: {updated_record.status}")
        else:
            console.print("\n[bold red]签收失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def calculate_shipping_estimate(self):
        console.print(Panel("[bold cyan]估算运费[/bold cyan]", border_style="cyan"))
        
        shipping_methods = ['顺丰速运', '京东物流', '德邦快递', '普通物流']
        
        console.print("\n可用发货方式: " + ", ".join(shipping_methods))
        shipping_method = Prompt.ask("请选择发货方式", choices=shipping_methods)
        
        weight = FloatPrompt.ask("请输入重量 (kg)", default=1.0)
        packages = IntPrompt.ask("请输入包裹数量", default=1)
        
        estimate = self.shipping_manager.calculate_shipping_estimate(weight, packages, shipping_method)
        
        if estimate:
            console.print("\n[bold green]运费估算结果:[/bold green]")
            
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("项目", style="cyan")
            table.add_column("值", style="yellow")
            
            table.add_row("发货方式", estimate['shipping_method'])
            table.add_row("重量", f"{estimate['weight_kg']} kg")
            table.add_row("包裹数量", str(estimate['packages']))
            table.add_row("基础运费", f"¥{estimate['base_fee']:.2f}")
            table.add_row("重量运费", f"¥{estimate['weight_fee']:.2f}")
            table.add_row("包装费", f"¥{estimate['package_fee']:.2f}")
            table.add_row("[bold green]估算总运费[/bold green]", f"[bold green]¥{estimate['estimated_total']:.2f}[/bold green]")
            
            console.print(table)
        else:
            console.print("\n[bold red]无法估算运费，请检查输入参数！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def wip_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]在制品跟踪管理[/bold blue]\n"
                "WIP Tracking Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "开始工序"),
                ("2", "完成工序"),
                ("3", "暂停工序"),
                ("4", "恢复工序"),
                ("5", "查询所有WIP记录"),
                ("6", "按工单查询WIP记录"),
                ("7", "按工序查询进行中任务"),
                ("8", "查看工单生产进度"),
                ("9", "WIP统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5","6","7","8","9"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.start_process()
            elif choice == "2":
                self.complete_process()
            elif choice == "3":
                self.hold_process()
            elif choice == "4":
                self.resume_process()
            elif choice == "5":
                self.list_all_wip_trackings()
            elif choice == "6":
                self.get_wip_trackings_by_work_order()
            elif choice == "7":
                self.get_active_wip_by_stage()
            elif choice == "8":
                self.get_work_order_progress()
            elif choice == "9":
                self.show_wip_statistics()
    
    def start_process(self):
        console.print(Panel("[bold cyan]开始工序[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        process_stages = ['纸张准备', '纸张切割', '印刷', '装订', '质检', '包装']
        console.print("\n可用工序: " + ", ".join(process_stages))
        process_stage = Prompt.ask("请选择工序", choices=process_stages)
        
        quantity_in = IntPrompt.ask("投入数量", default=work_order.quantity)
        operator = Prompt.ask("操作人员")
        
        wip_tracking = self.wip_manager.start_process(work_order.id, process_stage, quantity_in, operator)
        
        if wip_tracking:
            console.print(f"\n[bold green]工序已开始！[/bold green]")
            console.print(f"记录ID: {wip_tracking.id}")
            console.print(f"工序: {wip_tracking.process_stage}")
            console.print(f"投入数量: {wip_tracking.quantity_in}")
            console.print(f"操作人员: {wip_tracking.operator}")
        else:
            console.print("\n[bold red]开始工序失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def complete_process(self):
        console.print(Panel("[bold cyan]完成工序[/bold cyan]", border_style="cyan"))
        
        wip_id = IntPrompt.ask("请输入WIP记录ID")
        wip_tracking = self.wip_manager.get_wip_tracking_by_id(wip_id)
        
        if not wip_tracking:
            console.print(f"[red]未找到ID为 {wip_id} 的WIP记录[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        if wip_tracking.status != '进行中':
            console.print(f"[yellow]该记录状态为 '{wip_tracking.status}'，无法完成[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n当前工序: {wip_tracking.process_stage}")
        console.print(f"投入数量: {wip_tracking.quantity_in}")
        
        quantity_out = IntPrompt.ask("产出数量", default=wip_tracking.quantity_in)
        notes = Prompt.ask("备注 (可选)", default="")
        
        updated_tracking = self.wip_manager.complete_process(wip_id, quantity_out, notes)
        
        if updated_tracking:
            console.print(f"\n[bold green]工序已完成！[/bold green]")
            console.print(f"记录ID: {updated_tracking.id}")
            console.print(f"工序: {updated_tracking.process_stage}")
            console.print(f"投入数量: {updated_tracking.quantity_in}")
            console.print(f"产出数量: {updated_tracking.quantity_out}")
            console.print(f"在制品数量: {updated_tracking.quantity_wip}")
        else:
            console.print("\n[bold red]完成工序失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def hold_process(self):
        console.print(Panel("[bold cyan]暂停工序[/bold cyan]", border_style="cyan"))
        
        wip_id = IntPrompt.ask("请输入WIP记录ID")
        wip_tracking = self.wip_manager.get_wip_tracking_by_id(wip_id)
        
        if not wip_tracking:
            console.print(f"[red]未找到ID为 {wip_id} 的WIP记录[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        if wip_tracking.status != '进行中':
            console.print(f"[yellow]该记录状态为 '{wip_tracking.status}'，无法暂停[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        reason = Prompt.ask("暂停原因 (可选)", default="")
        
        updated_tracking = self.wip_manager.hold_process(wip_id, reason)
        
        if updated_tracking:
            console.print(f"\n[bold green]工序已暂停！[/bold green]")
            console.print(f"记录ID: {updated_tracking.id}")
            console.print(f"状态: {updated_tracking.status}")
        else:
            console.print("\n[bold red]暂停工序失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def resume_process(self):
        console.print(Panel("[bold cyan]恢复工序[/bold cyan]", border_style="cyan"))
        
        wip_id = IntPrompt.ask("请输入WIP记录ID")
        wip_tracking = self.wip_manager.get_wip_tracking_by_id(wip_id)
        
        if not wip_tracking:
            console.print(f"[red]未找到ID为 {wip_id} 的WIP记录[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        if wip_tracking.status != '暂停':
            console.print(f"[yellow]该记录状态为 '{wip_tracking.status}'，无法恢复[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        updated_tracking = self.wip_manager.resume_process(wip_id)
        
        if updated_tracking:
            console.print(f"\n[bold green]工序已恢复！[/bold green]")
            console.print(f"记录ID: {updated_tracking.id}")
            console.print(f"状态: {updated_tracking.status}")
        else:
            console.print("\n[bold red]恢复工序失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def list_all_wip_trackings(self):
        console.print(Panel("[bold cyan]WIP记录列表[/bold cyan]", border_style="cyan"))
        
        status = Prompt.ask("筛选状态 (可选: 进行中/已完成/暂停，直接回车显示全部)", default="")
        
        records = self.wip_manager.get_all_wip_trackings(status if status else None)
        
        if not records:
            console.print("[yellow]暂无WIP记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("工序", style="green")
        table.add_column("投入数量", style="yellow")
        table.add_column("产出数量", style="yellow")
        table.add_column("在制品", style="red")
        table.add_column("操作人员", style="white")
        table.add_column("状态", style="bold")
        table.add_column("开始时间", style="blue")
        
        status_colors = {
            '进行中': 'cyan',
            '已完成': 'green',
            '暂停': 'yellow'
        }
        
        for record in records:
            status_color = status_colors.get(record.status, 'white')
            table.add_row(
                str(record.id),
                record.process_stage,
                str(record.quantity_in),
                str(record.quantity_out),
                str(record.quantity_wip),
                record.operator or "-",
                f"[{status_color}]{record.status}[/{status_color}]",
                record.start_time.strftime('%Y-%m-%d %H:%M') if record.start_time else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(records)} 条WIP记录")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_wip_trackings_by_work_order(self):
        console.print(Panel("[bold cyan]按工单查询WIP记录[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        records = self.wip_manager.get_wip_trackings_by_work_order(work_order.id)
        
        if not records:
            console.print(f"[yellow]工单 {work_order_number} 暂无WIP记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]工单 {work_order_number} 的WIP记录:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("工序", style="green")
        table.add_column("投入数量", style="yellow")
        table.add_column("产出数量", style="yellow")
        table.add_column("在制品", style="red")
        table.add_column("状态", style="bold")
        table.add_column("开始时间", style="blue")
        
        for record in records:
            table.add_row(
                str(record.id),
                record.process_stage,
                str(record.quantity_in),
                str(record.quantity_out),
                str(record.quantity_wip),
                record.status,
                record.start_time.strftime('%Y-%m-%d %H:%M') if record.start_time else "-"
            )
        
        console.print(table)
        Prompt.ask("\n按回车键继续...")
    
    def get_active_wip_by_stage(self):
        console.print(Panel("[bold cyan]按工序查询进行中任务[/bold cyan]", border_style="cyan"))
        
        process_stages = ['纸张准备', '纸张切割', '印刷', '装订', '质检', '包装']
        console.print("\n可用工序: " + ", ".join(process_stages))
        process_stage = Prompt.ask("请选择工序", choices=process_stages)
        
        records = self.wip_manager.get_active_wip_by_stage(process_stage)
        
        if not records:
            console.print(f"[yellow]工序 '{process_stage}' 暂无进行中的任务[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[green]工序 '{process_stage}' 进行中的任务:[/green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("工序", style="green")
        table.add_column("投入数量", style="yellow")
        table.add_column("在制品", style="red")
        table.add_column("操作人员", style="white")
        table.add_column("开始时间", style="blue")
        
        for record in records:
            table.add_row(
                str(record.id),
                record.process_stage,
                str(record.quantity_in),
                str(record.quantity_wip),
                record.operator or "-",
                record.start_time.strftime('%Y-%m-%d %H:%M') if record.start_time else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(records)} 条进行中的任务")
        
        Prompt.ask("\n按回车键继续...")
    
    def get_work_order_progress(self):
        console.print(Panel("[bold cyan]查看工单生产进度[/bold cyan]", border_style="cyan"))
        
        work_order_number = Prompt.ask("请输入工单号")
        work_order = self.work_order_manager.get_work_order_by_number(work_order_number)
        
        if not work_order:
            console.print(f"[red]未找到工单号为 {work_order_number} 的工单[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        progress = self.wip_manager.get_work_order_progress(work_order.id)
        
        if not progress:
            console.print(f"[yellow]工单 {work_order_number} 暂无生产进度记录[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold green]工单生产进度:[/bold green]")
        
        info_table = Table(show_header=False, box=None)
        info_table.add_column("字段", style="cyan", width=15)
        info_table.add_column("值", style="white")
        
        info_table.add_row("工单号", progress['work_order_number'])
        info_table.add_row("产品名称", progress['product_name'])
        info_table.add_row("总数量", str(progress['total_quantity']))
        info_table.add_row("当前状态", progress['status'])
        info_table.add_row("总投入数量", str(progress['total_quantity_in']))
        info_table.add_row("总产出数量", str(progress['total_quantity_out']))
        info_table.add_row("[bold green]生产进度[/bold green]", f"[bold green]{progress['progress_percent']}%[/bold green]")
        
        console.print(Panel(info_table, title="基本信息", border_style="cyan"))
        
        if progress['stages']:
            console.print("\n[bold magenta]工序详情:[/bold magenta]")
            stage_table = Table(show_header=True, header_style="bold magenta")
            stage_table.add_column("工序", style="cyan")
            stage_table.add_column("投入数量", style="yellow")
            stage_table.add_column("产出数量", style="yellow")
            stage_table.add_column("在制品", style="red")
            stage_table.add_column("状态", style="bold")
            stage_table.add_column("操作人员", style="white")
            
            for stage in progress['stages']:
                stage_table.add_row(
                    stage['process_stage'],
                    str(stage['quantity_in']),
                    str(stage['quantity_out']),
                    str(stage['quantity_wip']),
                    stage['status'],
                    stage['operator'] or "-"
                )
            
            console.print(stage_table)
        
        Prompt.ask("\n按回车键继续...")
    
    def inventory_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]物料库存管理[/bold blue]\n"
                "Inventory Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "物料入库"),
                ("2", "物料出库"),
                ("3", "查询所有物料"),
                ("4", "搜索物料"),
                ("5", "低库存预警"),
                ("6", "库存统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5","6"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.material_inbound()
            elif choice == "2":
                self.material_outbound()
            elif choice == "3":
                self.list_all_materials()
            elif choice == "4":
                self.search_materials()
            elif choice == "5":
                self.check_low_stock()
            elif choice == "6":
                self.show_inventory_statistics()
    
    def material_inbound(self):
        console.print(Panel("[bold cyan]物料入库[/bold cyan]", border_style="cyan"))
        
        material_name = Prompt.ask("物料名称")
        material_code = Prompt.ask("物料编码 (可选)", default="")
        material_type = Prompt.ask("物料类型 (例如: 纸张、油墨、耗材)", default="")
        quantity = FloatPrompt.ask("入库数量", default=0.0)
        unit = Prompt.ask("单位 (例如: 张、令、千克、卷)", default="")
        unit_price = FloatPrompt.ask("单价 (元，可选)", default=0.0)
        supplier = Prompt.ask("供应商 (可选)", default="")
        batch_number = Prompt.ask("批次号 (可选)", default="")
        notes = Prompt.ask("备注 (可选)", default="")
        
        material_data = {
            'material_name': material_name,
            'material_code': material_code,
            'material_type': material_type,
            'quantity': quantity,
            'unit': unit,
            'unit_price': unit_price,
            'supplier': supplier,
            'batch_number': batch_number,
            'notes': notes
        }
        
        inventory = self.inventory_manager.material_inbound(material_data)
        
        if inventory:
            console.print(f"\n[bold green]物料入库成功！[/bold green]")
            console.print(f"物料: {inventory.material_name}")
            console.print(f"当前库存: {inventory.quantity} {inventory.unit}")
        else:
            console.print(f"\n[bold red]物料入库失败！[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def material_outbound(self):
        console.print(Panel("[bold cyan]物料出库[/bold cyan]", border_style="cyan"))
        
        material_id = IntPrompt.ask("请输入物料ID", default=0)
        if material_id <= 0:
            console.print("[red]请输入有效的物料ID[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        quantity = FloatPrompt.ask("出库数量", default=0.0)
        if quantity <= 0:
            console.print("[red]请输入有效的出库数量[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        operator = Prompt.ask("操作人 (可选)", default="")
        purpose = Prompt.ask("出库用途 (例如: 生产、损耗、退货，可选)", default="")
        
        result = self.inventory_manager.material_outbound(material_id, quantity, operator, purpose)
        
        if result:
            console.print(f"\n[bold green]物料出库成功！[/bold green]")
        else:
            console.print(f"\n[bold red]物料出库失败！可能是库存不足或物料不存在[/bold red]")
        
        Prompt.ask("\n按回车键继续...")
    
    def list_all_materials(self):
        console.print(Panel("[bold cyan]物料列表[/bold cyan]", border_style="cyan"))
        
        material_type = Prompt.ask("筛选类型 (可选，直接回车显示全部)", default="")
        
        materials = self.inventory_manager.get_all_materials(material_type if material_type else None)
        
        if not materials:
            console.print("[yellow]暂无物料数据[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("物料名称", style="green")
        table.add_column("类型", style="yellow")
        table.add_column("库存", style="bold")
        table.add_column("单位", style="white")
        
        for mat in materials:
            stock_color = 'green'
            if mat.min_stock and mat.quantity < mat.min_stock:
                stock_color = 'red'
            
            table.add_row(
                str(mat.id),
                mat.material_name,
                mat.material_type or "-",
                f"[{stock_color}]{mat.quantity}[/{stock_color}]",
                mat.unit or "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(materials)} 条物料记录")
        
        Prompt.ask("\n按回车键继续...")
    
    def search_materials(self):
        console.print(Panel("[bold cyan]搜索物料[/bold cyan]", border_style="cyan"))
        
        keyword = Prompt.ask("请输入搜索关键词 (名称、编码、类型)")
        
        materials = self.inventory_manager.search_materials(keyword)
        
        if not materials:
            console.print("[yellow]未找到匹配的物料[/yellow]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold green]找到 {len(materials)} 条匹配记录:[/bold green]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("物料名称", style="green")
        table.add_column("类型", style="yellow")
        table.add_column("库存", style="bold")
        table.add_column("单位", style="white")
        
        for mat in materials:
            stock_color = 'green'
            if mat.min_stock and mat.quantity < mat.min_stock:
                stock_color = 'red'
            
            table.add_row(
                str(mat.id),
                mat.material_name,
                mat.material_type or "-",
                f"[{stock_color}]{mat.quantity}[/{stock_color}]",
                mat.unit or "-"
            )
        
        console.print(table)
        
        Prompt.ask("\n按回车键继续...")
    
    def check_low_stock(self):
        console.print(Panel("[bold cyan]低库存预警[/bold cyan]", border_style="cyan"))
        
        materials = self.inventory_manager.get_low_stock_materials()
        
        if not materials:
            console.print("[green]所有物料库存充足[/green]")
            Prompt.ask("\n按回车键继续...")
            return
        
        console.print(f"\n[bold red]找到 {len(materials)} 种物料库存不足:[/bold red]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("物料名称", style="green")
        table.add_column("类型", style="yellow")
        table.add_column("当前库存", style="red")
        table.add_column("最低库存", style="cyan")
        table.add_column("单位", style="white")
        
        for mat in materials:
            table.add_row(
                mat.material_name,
                mat.material_type or "-",
                str(mat.quantity),
                str(mat.min_stock or 0),
                mat.unit or "-"
            )
        
        console.print(table)
        
        Prompt.ask("\n按回车键继续...")
    
    def show_inventory_statistics(self):
        console.print(Panel("[bold cyan]库存统计[/bold cyan]", border_style="cyan"))
        
        stats = self.inventory_manager.get_inventory_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数值", style="yellow")
        
        table.add_row("物料种类数", str(stats['total_materials']))
        table.add_row("低库存物料数", f"[red]{stats['low_stock_count']}[/red]")
        table.add_row("总库存价值 (约)", f"¥{stats['total_value']:.2f}")
        
        console.print(table)
        
        if 'by_type' in stats and stats['by_type']:
            console.print("\n[bold magenta]按类型统计:[/bold magenta]")
            type_table = Table(show_header=True, header_style="bold magenta")
            type_table.add_column("物料类型", style="cyan")
            type_table.add_column("数量", style="yellow")
            
            for mat_type, count in stats['by_type'].items():
                type_table.add_row(mat_type or "未分类", str(count))
            
            console.print(type_table)
        
        Prompt.ask("\n按回车键继续...")
    
    def log_management_menu(self):
        while True:
            self.clear_screen()
            console.print(Panel.fit(
                "[bold blue]操作日志管理[/bold blue]\n"
                "Operation Log Management",
                title="功能菜单",
                border_style="blue"
            ))
            
            table = Table(show_header=False, box=None)
            table.add_column("选项", style="cyan", width=5)
            table.add_column("功能", style="white", width=25)
            
            menu_items = [
                ("1", "查询所有日志"),
                ("2", "按模块查询"),
                ("3", "按操作人查询"),
                ("4", "按日期范围查询"),
                ("5", "日志统计"),
                ("0", "返回主菜单")
            ]
            
            for option, desc in menu_items:
                table.add_row(f"[{option}]", desc)
            
            console.print(table)
            choice = Prompt.ask("\n[bold yellow]请选择[/bold yellow]", choices=["0","1","2","3","4","5"])
            
            if choice == "0":
                break
            elif choice == "1":
                self.list_all_logs()
            elif choice == "2":
                self.get_logs_by_module()
            elif choice == "3":
                self.get_logs_by_operator()
            elif choice == "4":
                self.get_logs_by_date_range()
            elif choice == "5":
                self.show_log_statistics()
    
    def display_log_table(self, logs):
        if not logs:
            console.print("[yellow]暂无日志记录[/yellow]")
            return
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan", width=5)
        table.add_column("模块", style="green", width=12)
        table.add_column("操作", style="yellow", width=15)
        table.add_column("关联编号", style="white", width=12)
        table.add_column("操作人", style="cyan", width=10)
        table.add_column("时间", style="blue", width=18)
        
        for log in logs:
            table.add_row(
                str(log.id),
                log.module,
                log.operation,
                log.related_number or "-",
                log.operator or "-",
                log.created_at.strftime('%Y-%m-%d %H:%M') if log.created_at else "-"
            )
        
        console.print(table)
        console.print(f"\n共 {len(logs)} 条日志记录")
    
    def list_all_logs(self):
        console.print(Panel("[bold cyan]操作日志列表[/bold cyan]", border_style="cyan"))
        
        limit = IntPrompt.ask("显示数量 (默认100)", default=100)
        
        logs = self.log_manager.get_all_logs(limit)
        
        self.display_log_table(logs)
        
        Prompt.ask("\n按回车键继续...")
    
    def get_logs_by_module(self):
        console.print(Panel("[bold cyan]按模块查询日志[/bold cyan]", border_style="cyan"))
        
        console.print("\n可用模块: 订单管理、工单管理、切割管理、印刷管理、检验管理、发货管理、在制品跟踪、库存管理")
        module = Prompt.ask("请输入模块名称")
        
        limit = IntPrompt.ask("显示数量 (默认50)", default=50)
        
        logs = self.log_manager.get_logs_by_module(module, limit)
        
        self.display_log_table(logs)
        
        Prompt.ask("\n按回车键继续...")
    
    def get_logs_by_operator(self):
        console.print(Panel("[bold cyan]按操作人查询日志[/bold cyan]", border_style="cyan"))
        
        operator = Prompt.ask("请输入操作人名称")
        limit = IntPrompt.ask("显示数量 (默认50)", default=50)
        
        logs = self.log_manager.get_logs_by_operator(operator, limit)
        
        self.display_log_table(logs)
        
        Prompt.ask("\n按回车键继续...")
    
    def get_logs_by_date_range(self):
        console.print(Panel("[bold cyan]按日期范围查询日志[/bold cyan]", border_style="cyan"))
        
        start_date_str = Prompt.ask("开始日期 (格式: YYYY-MM-DD，例如: 2026-05-01)")
        end_date_str = Prompt.ask("结束日期 (格式: YYYY-MM-DD，例如: 2026-05-31)")
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d')
        except ValueError:
            console.print("[red]日期格式错误，请使用 YYYY-MM-DD 格式[/red]")
            Prompt.ask("\n按回车键继续...")
            return
        
        logs = self.log_manager.get_logs_by_date_range(start_date, end_date)
        
        self.display_log_table(logs)
        
        Prompt.ask("\n按回车键继续...")
    
    def show_log_statistics(self):
        console.print(Panel("[bold cyan]日志统计[/bold cyan]", border_style="cyan"))
        
        stats = self.log_manager.get_log_statistics()
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("统计项", style="cyan")
        table.add_column("数量", style="yellow")
        
        table.add_row("总日志数", str(stats['total']))
        table.add_row("今日操作数", str(stats['today']))
        table.add_row("本周操作数", str(stats['this_week']))
        table.add_row("本月操作数", str(stats['this_month']))
        
        console.print(table)
        
        if 'by_module' in stats and stats['by_module']:
            console.print("\n[bold magenta]按模块统计:[/bold magenta]")
            module_table = Table(show_header=True, header_style="bold magenta")
            module_table.add_column("模块", style="cyan")
            module_table.add_column("操作数", style="yellow")
            
            for module, count in stats['by_module'].items():
                module_table.add_row(module, str(count))
            
            console.print(module_table)
        
        Prompt.ask("\n按回车键继续...")
    
    def initialize_system(self):
        console.print(Panel("[bold cyan]系统初始化[/bold cyan]", border_style="cyan"))
        
        confirm = Prompt.ask(
            "\n[bold red]警告: 初始化将创建数据库表并添加示例数据。继续吗？(yes/no)[/bold red]",
            choices=["yes", "no"]
        )
        
        if confirm == "yes":
            try:
                with Progress() as progress:
                    task = progress.add_task("[cyan]初始化数据库...", total=100)
                    
                    init_db()
                    progress.update(task, advance=50)
                    
                    initialize_database()
                    progress.update(task, advance=50)
                
                console.print("\n[bold green]系统初始化完成！[/bold green]")
            except Exception as e:
                console.print(f"\n[bold red]初始化失败: {e}[/bold red]")
        else:
            console.print("\n[yellow]已取消初始化[/yellow]")
        
        Prompt.ask("\n按回车键继续...")

def main():
    console.print(Panel.fit(
        "[bold blue]印刷厂订单生产系统[/bold blue]\n"
        "[cyan]Printing Factory Order Production System[/cyan]\n\n"
        "[yellow]正在启动系统...[/yellow]",
        title="欢迎",
        border_style="blue"
    ))
    
    try:
        app = PrintingFactorySystem()
        app.run()
    except KeyboardInterrupt:
        console.print("\n\n[bold yellow]系统已退出[/bold yellow]")
    except Exception as e:
        console.print(f"\n[bold red]系统错误: {e}[/bold red]")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
