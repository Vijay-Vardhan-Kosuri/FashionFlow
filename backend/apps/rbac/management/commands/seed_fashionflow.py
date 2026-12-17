from datetime import date, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from apps.accounts.models import ApplicationSetting, EmployeeRecord, UserProfile
from apps.audit.models import AuditLog
from apps.authentication.models import User
from apps.customers.models import Customer, CustomerAddress, LoyaltyPointTransaction
from apps.discounts.models import Coupon, Promotion, PromotionalBanner
from apps.inventory.models import Inventory, InventoryMovement, StockTransfer
from apps.notifications.models import Notification
from apps.orders.models import Order, OrderItem, OrderStatusHistory
from apps.payments.models import Invoice, Payment, SupplierPayment
from apps.procurement.models import PurchaseInvoice, PurchaseOrder, PurchaseOrderItem
from apps.products.models import (
    Brand,
    Collection,
    Product,
    ProductCategory,
    ProductColor,
    ProductSize,
    ProductSubcategory,
    ProductVariant,
)
from apps.rbac.constants import PERMISSIONS, ROLE_DEFINITIONS
from apps.rbac.models import Permission, Role, RolePermission, Store, UserRole
from apps.returns.models import ReturnItem, ReturnRequest
from apps.shipping.models import Shipment, ShipmentTracking, ShippingMethod
from apps.suppliers.models import Supplier, SupplierProduct
from apps.warehouses.models import Warehouse, WarehouseUser


class Command(BaseCommand):
    help = "Idempotently seed FashionFlow with roles, permissions, users, catalog, inventory, orders, and realistic data."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding FashionFlow permissions and 16 roles...")
        perm_map = {}
        for code, name, module in PERMISSIONS:
            perm, _ = Permission.objects.get_or_create(
                code=code, defaults={"name": name, "module": module, "description": name}
            )
            perm_map[code] = perm

        role_map = {}
        for code, info in ROLE_DEFINITIONS.items():
            role, _ = Role.objects.get_or_create(
                code=code,
                defaults={
                    "name": info["name"],
                    "description": info["description"],
                    "is_system": True,
                    "is_active": True,
                },
            )
            for p_code in info["permissions"]:
                if p_code in perm_map:
                    RolePermission.objects.get_or_create(role=role, permission=perm_map[p_code])
            role_map[code] = role

        store_mumbai, _ = Store.objects.get_or_create(
            code="STR-MUM",
            defaults={"name": "FashionFlow Flagship Mumbai", "city": "Mumbai", "state": "Maharashtra", "phone": "+91 22 4000 1001", "email": "mumbai@fashionflow.local"},
        )
        store_blr, _ = Store.objects.get_or_create(
            code="STR-BLR",
            defaults={"name": "FashionFlow Bengaluru", "city": "Bengaluru", "state": "Karnataka", "phone": "+91 80 4000 1002", "email": "blr@fashionflow.local"},
        )

        seed_users = [
            ("admin@fashionflow.local", "Admin@123", "Aarav", "Mehta", "admin", "super_admin", True),
            ("owner@fashionflow.local", "Fashion@123", "Rohan", "Kapoor", "employee", "business_owner", False),
            ("inventory@fashionflow.local", "Fashion@123", "Priya", "Nair", "employee", "inventory_manager", False),
            ("product@fashionflow.local", "Fashion@123", "Ananya", "Sharma", "employee", "product_manager", False),
            ("warehouse@fashionflow.local", "Fashion@123", "Vikram", "Rao", "warehouse", "warehouse_manager", False),
            ("sales@fashionflow.local", "Fashion@123", "Kabir", "Verma", "employee", "sales_manager", False),
            ("finance@fashionflow.local", "Fashion@123", "Neha", "Iyer", "employee", "finance_manager", False),
            ("marketing@fashionflow.local", "Fashion@123", "Meera", "Joshi", "employee", "marketing_manager", False),
            ("support@fashionflow.local", "Fashion@123", "Siddharth", "Patel", "employee", "customer_support_executive", False),
            ("supplier@fashionflow.local", "Fashion@123", "Rajesh", "Textiles", "supplier", "supplier", False),
            ("customer@fashionflow.local", "Fashion@123", "Diya", "Kulkarni", "customer", "customer", False),
        ]

        user_map = {}
        for idx, (email, pwd, fn, ln, utype, rcode, is_super) in enumerate(seed_users, start=1):
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": fn,
                    "last_name": ln,
                    "user_type": utype,
                    "is_active": True,
                    "is_verified": True,
                    "is_staff": is_super,
                    "is_superuser": is_super,
                    "phone": f"+91 98200 100{idx:02d}",
                },
            )
            if created:
                user.set_password(pwd)
                user.save()
            UserProfile.objects.get_or_create(user=user, defaults={"city": "Mumbai", "state": "Maharashtra"})
            UserRole.objects.get_or_create(user=user, role=role_map[rcode], defaults={"store": store_mumbai})
            if utype != "customer" and utype != "supplier":
                EmployeeRecord.objects.get_or_create(
                    user=user,
                    defaults={
                        "employee_code": f"EMP-{idx:04d}",
                        "department": role_map[rcode].name,
                        "designation": role_map[rcode].name,
                        "hire_date": date(2025, 1, 15),
                        "salary": Decimal("65000.00"),
                        "store": store_mumbai,
                    },
                )
            user_map[rcode] = user

        wh_central, _ = Warehouse.objects.get_or_create(
            code="WH-MUM-01",
            defaults={"name": "Mumbai Central Hub", "store": store_mumbai, "city": "Mumbai", "state": "Maharashtra", "capacity_units": 50000, "manager": user_map["warehouse_manager"]},
        )
        wh_south, _ = Warehouse.objects.get_or_create(
            code="WH-BLR-01",
            defaults={"name": "Bengaluru South DC", "store": store_blr, "city": "Bengaluru", "state": "Karnataka", "capacity_units": 30000, "manager": user_map["warehouse_manager"]},
        )
        WarehouseUser.objects.get_or_create(warehouse=wh_central, user=user_map["warehouse_manager"], defaults={"role_title": "Manager"})
        WarehouseUser.objects.get_or_create(warehouse=wh_south, user=user_map["inventory_manager"], defaults={"role_title": "Supervisor"})

        categories_data = [
            "Men's Clothing", "Women's Clothing", "Kids' Clothing", "Ethnic Wear",
            "Western Wear", "Formal Wear", "Casual Wear", "Sportswear", "Footwear", "Accessories",
        ]
        cat_map = {}
        for i, cname in enumerate(categories_data):
            c, _ = ProductCategory.objects.get_or_create(name=cname, defaults={"display_order": i + 1})
            cat_map[cname] = c

        ProductSubcategory.objects.get_or_create(category=cat_map["Men's Clothing"], name="Shirts")
        ProductSubcategory.objects.get_or_create(category=cat_map["Men's Clothing"], name="Trousers")
        ProductSubcategory.objects.get_or_create(category=cat_map["Women's Clothing"], name="Dresses")
        ProductSubcategory.objects.get_or_create(category=cat_map["Women's Clothing"], name="Kurtas")
        ProductSubcategory.objects.get_or_create(category=cat_map["Casual Wear"], name="T-Shirts")

        brand_a, _ = Brand.objects.get_or_create(name="UrbanLoom", defaults={"description": "Contemporary everyday essentials."})
        brand_b, _ = Brand.objects.get_or_create(name="VerveStudio", defaults={"description": "Tailored formal and evening silhouettes."})
        brand_c, _ = Brand.objects.get_or_create(name="KalaCraft", defaults={"description": "Modern Indian ethnic and festive apparel."})

        col_summer, _ = Collection.objects.get_or_create(name="Spring Summer 2026", defaults={"season": "Summer", "year": 2026})
        col_core, _ = Collection.objects.get_or_create(name="Core Essentials", defaults={"season": "All Season", "year": 2026})

        sizes_data = [
            ("XS", "XS", "alpha", 1), ("S", "S", "alpha", 2), ("M", "M", "alpha", 3),
            ("L", "L", "alpha", 4), ("XL", "XL", "alpha", 5), ("XXL", "XXL", "alpha", 6),
            ("XXXL", "3XL", "alpha", 7), ("32", "N32", "numeric", 8), ("UK 9", "UK9", "shoe", 9),
        ]
        size_map = {}
        for sname, scode, stype, order in sizes_data:
            sz, _ = ProductSize.objects.get_or_create(code=scode, defaults={"name": sname, "size_type": stype, "sort_order": order})
            size_map[sname] = sz

        colors_data = [
            ("Black", "BLK", "#111827", "Neutral"),
            ("White", "WHT", "#F8FAFC", "Neutral"),
            ("Navy Blue", "NVY", "#1E3A8A", "Cool"),
            ("Olive Green", "OLV", "#4D7C0F", "Earth"),
            ("Burgundy", "BRG", "#7F1D1D", "Warm"),
            ("Beige", "BGE", "#D6C7B2", "Neutral"),
        ]
        color_map = {}
        for cname, ccode, hx, cat in colors_data:
            col, _ = ProductColor.objects.get_or_create(code=ccode, defaults={"name": cname, "hex_value": hx, "category": cat})
            color_map[cname] = col

        products_data = [
            ("Men's Cotton Oxford Shirt", "FF-SHIRT-001", "Men's Clothing", brand_a, col_core, "men", "all_season", "100% Cotton", "1499.00", "680.00", ["S", "M", "L", "XL"], ["White", "Navy Blue", "Black"]),
            ("Women's Linen Wrap Dress", "FF-DRESS-002", "Women's Clothing", brand_b, col_summer, "women", "summer", "Cotton Linen Blend", "2499.00", "1100.00", ["XS", "S", "M", "L"], ["Beige", "Olive Green"]),
            ("Slim Fit Chino Trousers", "FF-CHINO-003", "Formal Wear", brand_b, col_core, "men", "all_season", "Stretch Cotton Twill", "1899.00", "850.00", ["M", "L", "XL"], ["Black", "Beige", "Navy Blue"]),
            ("Handblock Cotton Kurta", "FF-KURTA-004", "Ethnic Wear", brand_c, col_summer, "women", "summer", "Pure Mul Cotton", "1699.00", "720.00", ["S", "M", "L", "XL"], ["Burgundy", "White"]),
            ("Heavyweight Graphic Tee", "FF-TEE-005", "Casual Wear", brand_a, col_core, "unisex", "all_season", "240 GSM Combed Cotton", "799.00", "320.00", ["S", "M", "L", "XL"], ["Black", "White", "Olive Green"]),
            ("Performance Track Jacket", "FF-SPRT-006", "Sportswear", brand_a, col_summer, "unisex", "autumn", "Recycled Polyester", "2199.00", "980.00", ["M", "L", "XL"], ["Black", "Navy Blue"]),
        ]

        variants_list = []
        for name, sku, cname, brand, coll, gender, season, fabric, rprice, pprice, s_names, c_names in products_data:
            prod, _ = Product.objects.get_or_create(
                sku=sku,
                defaults={
                    "name": name,
                    "category": cat_map[cname],
                    "brand": brand,
                    "collection": coll,
                    "gender": gender,
                    "season": season,
                    "status": "active",
                    "fabric": fabric,
                    "material_composition": fabric,
                    "care_instructions": "Machine wash cold with similar colors. Do not bleach.",
                    "base_price": Decimal(rprice),
                    "retail_price": Decimal(rprice),
                    "purchase_price": Decimal(pprice),
                    "wholesale_price": (Decimal(rprice) * Decimal("0.72")).quantize(Decimal("0.01")),
                    "description": f"Commercial-grade {name.lower()} crafted from {fabric.lower()} for everyday durability.",
                    "is_featured": True,
                },
            )
            for sn in s_names:
                for cn in c_names:
                    v_sku = f"{sku}-{size_map[sn].code}-{color_map[cn].code}"
                    variant, _ = ProductVariant.objects.get_or_create(
                        product=prod,
                        size=size_map[sn],
                        color=color_map[cn],
                        defaults={
                            "sku": v_sku,
                            "barcode": f"890{abs(hash(v_sku)) % 1000000000:09d}",
                            "price": Decimal(rprice),
                            "cost_price": Decimal(pprice),
                            "stock_quantity": 0,
                        },
                    )
                    variants_list.append(variant)
                    inv_m, created_m = Inventory.objects.get_or_create(
                        warehouse=wh_central,
                        variant=variant,
                        defaults={"quantity_on_hand": 45 if sn in ("M", "L") else 25, "reorder_level": 12, "bin_location": f"A-{sn[:1]}-{color_map[cn].code}"},
                    )
                    inv_b, created_b = Inventory.objects.get_or_create(
                        warehouse=wh_south,
                        variant=variant,
                        defaults={"quantity_on_hand": 18 if sn in ("M", "L") else 8, "reorder_level": 10, "bin_location": f"B-{sn[:1]}-{color_map[cn].code}"},
                    )
                    if created_m or created_b:
                        variant.stock_quantity = inv_m.quantity_on_hand + inv_b.quantity_on_hand
                        variant.save(update_fields=["stock_quantity"])
                        InventoryMovement.objects.create(
                            warehouse=wh_central, variant=variant, movement_type="in_purchase",
                            quantity_delta=inv_m.quantity_on_hand, quantity_before=0, quantity_after=inv_m.quantity_on_hand,
                            reference_type="SeedInit", reference_id="INIT-001", notes="Opening stock", performed_by=user_map["super_admin"],
                        )

        sup1, _ = Supplier.objects.get_or_create(
            code="SUP-TEX-01",
            defaults={"user": user_map["supplier"], "name": "Arvind Fine Textiles", "contact_person": "Rajesh Patel", "email": "supplier@fashionflow.local", "phone": "+91 79 2200 3300", "city": "Ahmedabad", "state": "Gujarat", "rating": Decimal("4.75")},
        )
        sup2, _ = Supplier.objects.get_or_create(
            code="SUP-FAB-02",
            defaults={"name": "Tirupur Knitwear Co.", "contact_person": "Senthil Kumar", "email": "orders@tirupurknits.local", "phone": "+91 421 2400 8800", "city": "Tirupur", "state": "Tamil Nadu", "rating": Decimal("4.50")},
        )
        if variants_list:
            SupplierProduct.objects.get_or_create(supplier=sup1, variant=variants_list[0], defaults={"unit_cost": Decimal("680.00"), "min_order_qty": 25, "lead_time_days": 6})
            SupplierProduct.objects.get_or_create(supplier=sup2, variant=variants_list[-1], defaults={"unit_cost": Decimal("980.00"), "min_order_qty": 20, "lead_time_days": 10})

        if not PurchaseOrder.objects.exists() and variants_list:
            po = PurchaseOrder.objects.create(
                po_number="PO-SEED01", supplier=sup1, warehouse=wh_central, status="pending_approval",
                expected_delivery=date.today() + timedelta(days=7), notes="Monthly core restock", created_by=user_map["inventory_manager"],
            )
            PurchaseOrderItem.objects.create(purchase_order=po, variant=variants_list[0], ordered_qty=50, unit_cost=Decimal("680.00"))
            po.recalculate_totals()
            po2 = PurchaseOrder.objects.create(
                po_number="PO-SEED02", supplier=sup2, warehouse=wh_south, status="approved",
                expected_delivery=date.today() + timedelta(days=5), notes="South DC autumn replenishment", created_by=user_map["inventory_manager"], approved_by=user_map["super_admin"], approved_at=timezone.now(),
            )
            PurchaseOrderItem.objects.create(purchase_order=po2, variant=variants_list[1], ordered_qty=30, unit_cost=Decimal("680.00"))
            po2.recalculate_totals()
            PurchaseInvoice.objects.get_or_create(purchase_order=po2, defaults={"invoice_number": "PINV-SEED02", "amount": po2.total_amount})
            SupplierPayment.objects.get_or_create(reference_id="SPAY-SEED01", defaults={"supplier": sup2, "purchase_order": po2, "amount": po2.total_amount, "notes": "Seed supplier payment"})

        if not StockTransfer.objects.exists() and variants_list:
            StockTransfer.objects.create(
                transfer_number="TRF-SEED01", source_warehouse=wh_central, destination_warehouse=wh_south,
                variant=variants_list[0], quantity=15, status="pending", notes="Balance South hub sizing", requested_by=user_map["warehouse_manager"],
            )

        cust1, _ = Customer.objects.get_or_create(
            email="customer@fashionflow.local",
            defaults={"user": user_map["customer"], "full_name": "Diya Kulkarni", "phone": "+91 98201 55443", "segment": "vip", "loyalty_points": 420, "total_spent": Decimal("6497.00"), "total_orders": 2},
        )
        cust2, _ = Customer.objects.get_or_create(
            email="arjun.desai@example.com",
            defaults={"full_name": "Arjun Desai", "phone": "+91 98111 22334", "segment": "regular", "loyalty_points": 180, "total_spent": Decimal("3398.00"), "total_orders": 1},
        )
        CustomerAddress.objects.get_or_create(customer=cust1, label="Home", defaults={"line1": "14 Sea View Apartments, Bandra West", "city": "Mumbai", "state": "Maharashtra", "postal_code": "400050", "is_default": True})

        Coupon.objects.get_or_create(
            code="WELCOME10",
            defaults={"name": "Welcome 10% Off", "discount_type": "percentage", "discount_value": Decimal("10.00"), "min_purchase": Decimal("500.00"), "max_discount": Decimal("1000.00"), "usage_limit": 500, "valid_from": timezone.now() - timedelta(days=30), "valid_until": timezone.now() + timedelta(days=180)},
        )
        Coupon.objects.get_or_create(
            code="FLAT300",
            defaults={"name": "Flat 300 Off", "discount_type": "fixed", "discount_value": Decimal("300.00"), "min_purchase": Decimal("1500.00"), "usage_limit": 200, "valid_from": timezone.now() - timedelta(days=10), "valid_until": timezone.now() + timedelta(days=90)},
        )
        Promotion.objects.get_or_create(
            name="Summer Linen Festival",
            defaults={"description": "Seasonal discount on summer apparel", "discount_percentage": Decimal("15.00"), "category": cat_map["Women's Clothing"], "start_date": timezone.now() - timedelta(days=5), "end_date": timezone.now() + timedelta(days=45)},
        )
        PromotionalBanner.objects.get_or_create(title="Spring Summer 2026 Collection", subtitle="Use code WELCOME10 for 10% off your first order")

        method_std, _ = ShippingMethod.objects.get_or_create(code="STD", defaults={"name": "Standard Ground", "carrier": "BlueDart", "cost": Decimal("99.00"), "estimated_days": 4})
        ShippingMethod.objects.get_or_create(code="EXP", defaults={"name": "Express Air", "carrier": "Delhivery Air", "cost": Decimal("199.00"), "estimated_days": 2})

        if not Order.objects.exists() and len(variants_list) >= 3:
            order1 = Order.objects.create(
                order_number="ORD-SEED01", customer=cust1, user=user_map["customer"], warehouse=wh_central,
                status="delivered", payment_status="paid", payment_method="upi",
                subtotal=Decimal("3998.00"), discount_amount=Decimal("0.00"), tax_amount=Decimal("479.76"),
                shipping_amount=Decimal("0.00"), total_amount=Decimal("4477.76"),
                shipping_address="14 Sea View Apartments, Bandra West, Mumbai 400050",
            )
            oi1 = OrderItem.objects.create(order=order1, variant=variants_list[0], product_name=variants_list[0].product.name, sku=variants_list[0].sku, size_name=variants_list[0].size.name, color_name=variants_list[0].color.name, quantity=1, unit_price=variants_list[0].price, line_total=variants_list[0].price)
            OrderItem.objects.create(order=order1, variant=variants_list[2], product_name=variants_list[2].product.name, sku=variants_list[2].sku, size_name=variants_list[2].size.name, color_name=variants_list[2].color.name, quantity=1, unit_price=variants_list[2].price, line_total=variants_list[2].price)
            OrderStatusHistory.objects.create(order=order1, status="pending", notes="Order placed", changed_by=user_map["customer"])
            OrderStatusHistory.objects.create(order=order1, status="delivered", notes="Delivered successfully", changed_by=user_map["warehouse_manager"])
            Payment.objects.create(order=order1, reference_id="TXN-SEED001", method="upi", amount=order1.total_amount, status="completed", reconciled=True)
            Invoice.objects.create(order=order1, invoice_number="INV-SEED001", subtotal=order1.subtotal, tax_amount=order1.tax_amount, discount_amount=order1.discount_amount, total_amount=order1.total_amount)
            shp = Shipment.objects.create(order=order1, method=method_std, tracking_number="TRK-SEED0001", carrier="BlueDart", status="delivered", shipping_address=order1.shipping_address, delivered_at=timezone.now())
            ShipmentTracking.objects.create(shipment=shp, status="delivered", location="Mumbai", message="Handed to customer")
            ret = ReturnRequest.objects.create(return_number="RET-SEED01", order=order1, customer=cust1, return_type="exchange", reason="Size slightly tight", status="requested", refund_amount=variants_list[0].price)
            ReturnItem.objects.create(return_request=ret, order_item=oi1, quantity=1)

            order2 = Order.objects.create(
                order_number="ORD-SEED02", customer=cust2, warehouse=wh_south,
                status="processing", payment_status="paid", payment_method="card",
                subtotal=Decimal("2499.00"), discount_amount=Decimal("249.90"), tax_amount=Decimal("269.89"),
                shipping_amount=Decimal("0.00"), total_amount=Decimal("2518.99"), coupon_code="WELCOME10",
                shipping_address="42 Indiranagar 100ft Rd, Bengaluru 560038",
            )
            OrderItem.objects.create(order=order2, variant=variants_list[1], product_name=variants_list[1].product.name, sku=variants_list[1].sku, size_name=variants_list[1].size.name, color_name=variants_list[1].color.name, quantity=1, unit_price=variants_list[1].price, line_total=variants_list[1].price)
            Payment.objects.create(order=order2, reference_id="TXN-SEED002", method="card", amount=order2.total_amount, status="completed")
            Invoice.objects.create(order=order2, invoice_number="INV-SEED002", subtotal=order2.subtotal, tax_amount=order2.tax_amount, discount_amount=order2.discount_amount, total_amount=order2.total_amount)
            LoyaltyPointTransaction.objects.create(customer=cust1, points=420, reason="Opening loyalty balance")

        if not Notification.objects.exists():
            Notification.objects.create(user=user_map["super_admin"], title="Purchase Order PO-SEED01 pending approval", message="Arvind Fine Textiles restock awaits approval.", event_type="po_pending", link="/procurement")
            Notification.objects.create(user=user_map["super_admin"], title="Return Request RET-SEED01 received", message="Customer requested an exchange for size.", event_type="return_request", link="/returns")
            Notification.objects.create(user=user_map["customer"], title="Order ORD-SEED01 delivered", message="Thank you for shopping with FashionFlow!", event_type="order_delivered", link="/orders")

        ApplicationSetting.objects.get_or_create(key="company_name", defaults={"value": {"text": "FashionFlow Retail Pvt. Ltd."}, "category": "general", "is_public": True, "description": "Display company name"})
        ApplicationSetting.objects.get_or_create(key="default_tax_rate", defaults={"value": {"percent": 12}, "category": "finance", "is_public": True, "description": "Default GST/Tax percentage"})
        ApplicationSetting.objects.get_or_create(key="currency_symbol", defaults={"value": {"symbol": "₹", "code": "INR"}, "category": "finance", "is_public": True, "description": "Store currency"})
        ApplicationSetting.objects.get_or_create(key="max_failed_login_attempts", defaults={"value": {"attempts": 5}, "category": "security", "is_public": False, "description": "Lockout threshold"})

        if not AuditLog.objects.exists():
            AuditLog.objects.create(user=user_map["super_admin"], action="create", module="rbac", record_type="System", description="Initialized FashionFlow RBAC with 16 system roles and seed catalog.")

        self.stdout.write(self.style.SUCCESS("FashionFlow database seeded successfully!"))
