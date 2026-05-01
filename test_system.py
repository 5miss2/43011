import sys
import os
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, init_db
from database.models import Order, WorkOrder
from modules import (
    OrderManager,
    WorkOrderManager,
    CuttingManager,
    PrintingManager,
    InspectionManager,
    ShippingManager,
    WIPTrackingManager
)

def test_database():
    print("=" * 50)
    print("测试 1: 数据库初始化")
    print("=" * 50)
    
    try:
        init_db()
        print("✓ 数据库初始化成功")
        return True
    except Exception as e:
        print(f"✗ 数据库初始化失败: {e}")
        return False

def test_order_management():
    print("\n" + "=" * 50)
    print("测试 2: 订单管理模块")
    print("=" * 50)
    
    db = SessionLocal()
    order_manager = OrderManager(db)
    
    try:
        order_data = {
            'customer_name': '测试客户有限公司',
            'customer_contact': '测试联系人 13800138000',
            'total_amount': 10000.00,
            'delivery_date': datetime.now() + timedelta(days=7),
            'notes': '测试订单'
        }
        
        order = order_manager.create_order(order_data)
        print(f"✓ 订单创建成功: {order.order_number}")
        
        found_order = order_manager.get_order_by_number(order.order_number)
        if found_order:
            print(f"✓ 订单查询成功: {found_order.customer_name}")
        else:
            print("✗ 订单查询失败")
        
        stats = order_manager.get_order_statistics()
        print(f"✓ 订单统计获取成功: 总订单数 {stats['total']}")
        
        db.close()
        return True
    except Exception as e:
        print(f"✗ 订单管理测试失败: {e}")
        db.close()
        return False

def test_work_order_management():
    print("\n" + "=" * 50)
    print("测试 3: 工单管理模块")
    print("=" * 50)
    
    db = SessionLocal()
    work_order_manager = WorkOrderManager(db)
    order_manager = OrderManager(db)
    
    try:
        orders = order_manager.get_all_orders()
        if not orders:
            print("⚠ 没有订单数据，跳过工单测试")
            db.close()
            return True
        
        order = orders[0]
        
        work_order_data = {
            'order_id': order.id,
            'product_name': '测试产品宣传册',
            'quantity': 1000,
            'paper_type': '铜版纸',
            'paper_size': '16开',
            'color_mode': '彩色',
            'binding_type': '骑马钉',
            'priority': 2,
            'estimated_hours': 8.0,
            'notes': '测试工单'
        }
        
        work_order = work_order_manager.create_work_order(work_order_data)
        print(f"✓ 工单创建成功: {work_order.work_order_number}")
        
        found_wo = work_order_manager.get_work_order_by_number(work_order.work_order_number)
        if found_wo:
            print(f"✓ 工单查询成功: {found_wo.product_name}")
        else:
            print("✗ 工单查询失败")
        
        updated_wo = work_order_manager.update_work_order_status(work_order.id, '生产中')
        if updated_wo and updated_wo.status == '生产中':
            print(f"✓ 工单状态更新成功: {updated_wo.status}")
        else:
            print("✗ 工单状态更新失败")
        
        stats = work_order_manager.get_work_order_statistics()
        print(f"✓ 工单统计获取成功: 总工单数 {stats['total']}")
        
        db.close()
        return True
    except Exception as e:
        print(f"✗ 工单管理测试失败: {e}")
        import traceback
        traceback.print_exc()
        db.close()
        return False

def test_cutting_management():
    print("\n" + "=" * 50)
    print("测试 4: 纸张切割模块")
    print("=" * 50)
    
    db = SessionLocal()
    cutting_manager = CuttingManager(db)
    
    try:
        plan = cutting_manager.calculate_cutting_plan('大度', '16开', 1000)
        if plan:
            print(f"✓ 切割方案计算成功: 每张纸可切 {plan['per_sheet']} 份")
            print(f"  需要纸张数: {plan['sheets_needed']}")
        else:
            print("✗ 切割方案计算失败")
        
        stats = cutting_manager.get_cutting_statistics()
        print(f"✓ 切割统计获取成功: 总记录数 {stats['total_records']}")
        
        db.close()
        return True
    except Exception as e:
        print(f"✗ 纸张切割测试失败: {e}")
        db.close()
        return False

def test_printing_management():
    print("\n" + "=" * 50)
    print("测试 5: 印刷记录模块")
    print("=" * 50)
    
    db = SessionLocal()
    printing_manager = PrintingManager(db)
    
    try:
        stats = printing_manager.get_printing_statistics()
        print(f"✓ 印刷统计获取成功: 总记录数 {stats['total_records']}")
        print(f"  总印刷张数: {stats['total_sheets_printed']}")
        print(f"  浪费率: {stats['overall_waste_rate_percent']}%")
        
        db.close()
        return True
    except Exception as e:
        print(f"✗ 印刷记录测试失败: {e}")
        db.close()
        return False

def test_inspection_management():
    print("\n" + "=" * 50)
    print("测试 6: 成品检验模块")
    print("=" * 50)
    
    db = SessionLocal()
    inspection_manager = InspectionManager(db)
    
    try:
        stats = inspection_manager.get_inspection_statistics()
        print(f"✓ 检验统计获取成功: 总记录数 {stats['total_records']}")
        print(f"  整体合格率: {stats['overall_pass_rate_percent']}%")
        
        db.close()
        return True
    except Exception as e:
        print(f"✗ 成品检验测试失败: {e}")
        db.close()
        return False

def test_shipping_management():
    print("\n" + "=" * 50)
    print("测试 7: 发货登记模块")
    print("=" * 50)
    
    db = SessionLocal()
    shipping_manager = ShippingManager(db)
    
    try:
        estimate = shipping_manager.calculate_shipping_estimate(10.0, 2, '顺丰速运')
        if estimate:
            print(f"✓ 运费估算成功: 估算总运费 ¥{estimate['estimated_total']:.2f}")
        else:
            print("✗ 运费估算失败")
        
        stats = shipping_manager.get_shipping_statistics()
        print(f"✓ 发货统计获取成功: 总记录数 {stats['total_records']}")
        print(f"  总运费: ¥{stats['total_shipping_fee']:.2f}")
        
        db.close()
        return True
    except Exception as e:
        print(f"✗ 发货登记测试失败: {e}")
        db.close()
        return False

def test_wip_tracking():
    print("\n" + "=" * 50)
    print("测试 8: 在制品跟踪模块")
    print("=" * 50)
    
    db = SessionLocal()
    wip_manager = WIPTrackingManager(db)
    
    try:
        stats = wip_manager.get_wip_statistics()
        print(f"✓ WIP统计获取成功: 总记录数 {stats['total_records']}")
        print(f"  进行中: {stats['active_processes']}")
        print(f"  在制品总数量: {stats['total_wip_quantity']}")
        
        db.close()
        return True
    except Exception as e:
        print(f"✗ 在制品跟踪测试失败: {e}")
        db.close()
        return False

def run_all_tests():
    print("\n" + "=" * 60)
    print("印刷厂订单生产系统 - 功能测试")
    print("=" * 60)
    
    results = []
    
    results.append(('数据库初始化', test_database()))
    results.append(('订单管理', test_order_management()))
    results.append(('工单管理', test_work_order_management()))
    results.append(('纸张切割', test_cutting_management()))
    results.append(('印刷记录', test_printing_management()))
    results.append(('成品检验', test_inspection_management()))
    results.append(('发货登记', test_shipping_management()))
    results.append(('在制品跟踪', test_wip_tracking()))
    
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "-" * 60)
    print(f"总计: {len(results)} 项测试")
    print(f"通过: {passed} 项")
    print(f"失败: {failed} 项")
    
    if failed == 0:
        print("\n[✓] 所有测试通过！系统功能正常。")
    else:
        print(f"\n[✗] 有 {failed} 项测试失败，请检查系统配置。")
    
    return failed == 0

if __name__ == "__main__":
    run_all_tests()
    print("\n按回车键退出...")
    input()
