from models import init_db, SessionLocal, Order, WorkOrder, MaterialInventory
from datetime import datetime, timedelta

def initialize_database():
    print("正在初始化数据库...")
    init_db()
    print("数据库表创建成功！")
    
    db = SessionLocal()
    try:
        if db.query(MaterialInventory).count() == 0:
            print("正在添加初始物料数据...")
            materials = [
                MaterialInventory(
                    material_name="铜版纸",
                    material_type="纸张",
                    specification="157g 大度",
                    unit="令",
                    quantity=50,
                    min_stock=10,
                    location="A区-01",
                    supplier="纸业供应商A"
                ),
                MaterialInventory(
                    material_name="铜版纸",
                    material_type="纸张",
                    specification="200g 大度",
                    unit="令",
                    quantity=30,
                    min_stock=10,
                    location="A区-02",
                    supplier="纸业供应商A"
                ),
                MaterialInventory(
                    material_name="哑粉纸",
                    material_type="纸张",
                    specification="250g 大度",
                    unit="令",
                    quantity=20,
                    min_stock=5,
                    location="A区-03",
                    supplier="纸业供应商B"
                ),
                MaterialInventory(
                    material_name="白卡纸",
                    material_type="纸张",
                    specification="300g 大度",
                    unit="令",
                    quantity=15,
                    min_stock=5,
                    location="A区-04",
                    supplier="纸业供应商B"
                ),
                MaterialInventory(
                    material_name="黑色油墨",
                    material_type="油墨",
                    specification="标准型",
                    unit="桶",
                    quantity=20,
                    min_stock=5,
                    location="B区-01",
                    supplier="油墨供应商"
                ),
                MaterialInventory(
                    material_name="彩色油墨",
                    material_type="油墨",
                    specification="CMYK套装",
                    unit="套",
                    quantity=10,
                    min_stock=3,
                    location="B区-02",
                    supplier="油墨供应商"
                )
            ]
            for material in materials:
                db.add(material)
            db.commit()
            print("初始物料数据添加成功！")
        
        if db.query(Order).count() == 0:
            print("正在添加示例订单数据...")
            order1 = Order(
                order_number="ORD20260501001",
                customer_name="某某科技有限公司",
                customer_contact="张经理 13800138001",
                order_date=datetime.now(),
                delivery_date=datetime.now() + timedelta(days=7),
                status="生产中",
                total_amount=15000.00,
                notes="客户要求加急处理，品质要求高"
            )
            
            order2 = Order(
                order_number="ORD20260501002",
                customer_name="某某教育机构",
                customer_contact="李老师 13900139002",
                order_date=datetime.now(),
                delivery_date=datetime.now() + timedelta(days=14),
                status="待处理",
                total_amount=28000.00,
                notes="教材印刷，需要环保纸张"
            )
            
            db.add(order1)
            db.add(order2)
            db.commit()
            
            work_order1 = WorkOrder(
                work_order_number="WO20260501001",
                order_id=order1.id,
                product_name="企业宣传册",
                quantity=5000,
                paper_type="铜版纸",
                paper_size="16开",
                color_mode="彩色",
                binding_type="骑马钉",
                status="生产中",
                priority=2,
                estimated_hours=8.0,
                notes="封面157g，内页128g"
            )
            
            work_order2 = WorkOrder(
                work_order_number="WO20260501002",
                order_id=order2.id,
                product_name="培训教材",
                quantity=10000,
                paper_type="哑粉纸",
                paper_size="A4",
                color_mode="黑白",
                binding_type="胶装",
                status="待生产",
                priority=1,
                estimated_hours=24.0,
                notes="封面200g，内页80g"
            )
            
            db.add(work_order1)
            db.add(work_order2)
            db.commit()
            
            print("示例订单数据添加成功！")
        
        print("\n数据库初始化完成！")
        print("\n示例数据：")
        print("1. 订单 ORD20260501001 - 某某科技有限公司 - 生产中")
        print("2. 订单 ORD20260501002 - 某某教育机构 - 待处理")
        print("3. 工单 WO20260501001 - 企业宣传册 - 生产中")
        print("4. 工单 WO20260501002 - 培训教材 - 待生产")
        print("5. 6种初始物料库存数据")
        
    except Exception as e:
        print(f"初始化过程中出现错误: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    initialize_database()
