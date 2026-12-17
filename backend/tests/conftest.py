import pytest
from decimal import Decimal
from datetime import timedelta
from django.utils import timezone
from rest_framework.test import APIClient
from apps.authentication.models import User
from apps.rbac.constants import PERMISSIONS, ROLE_DEFINITIONS
from apps.rbac.models import Permission, Role, RolePermission, Store, UserRole
from apps.products.models import Brand, Collection, Product, ProductCategory, ProductColor, ProductSize, ProductVariant
from apps.warehouses.models import Warehouse
from apps.inventory.models import Inventory
from apps.suppliers.models import Supplier
from apps.customers.models import Customer
from apps.discounts.models import Coupon
from apps.shipping.models import ShippingMethod


@pytest.fixture
def seed_rbac(db):
    perm_map = {}
    for code, name, module in PERMISSIONS:
        p, _ = Permission.objects.get_or_create(code=code, defaults={"name": name, "module": module})
        perm_map[code] = p
    role_map = {}
    for code, info in ROLE_DEFINITIONS.items():
        r, _ = Role.objects.get_or_create(
            code=code, defaults={"name": info["name"], "description": info["description"], "is_system": True}
        )
        for pc in info["permissions"]:
            if pc in perm_map:
                RolePermission.objects.get_or_create(role=r, permission=perm_map[pc])
        role_map[code] = r
    return role_map, perm_map


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def make_user(db, seed_rbac):
    role_map, _ = seed_rbac

    def _create(email="user@test.local", password="Password@123", role_code="customer", is_superuser=False, user_type="customer"):
        user = User.objects.create_user(
            email=email,
            password=password,
            first_name="Test",
            last_name=role_code.replace("_", " ").title(),
            user_type=user_type,
            is_verified=True,
            is_superuser=is_superuser,
            is_staff=is_superuser,
        )
        if role_code in role_map:
            UserRole.objects.create(user=user, role=role_map[role_code])
        return user

    return _create


@pytest.fixture
def admin_user(make_user):
    return make_user("admin@test.local", "Admin@123", role_code="super_admin", is_superuser=True, user_type="admin")


@pytest.fixture
def admin_client(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    return api_client


@pytest.fixture
def customer_user(make_user):
    user = make_user("customer@test.local", "Cust@1234", role_code="customer", user_type="customer")
    Customer.objects.get_or_create(user=user, defaults={"full_name": "Test Customer", "email": user.email})
    return user


@pytest.fixture
def customer_client(customer_user):
    client = APIClient()
    client.force_authenticate(user=customer_user)
    return client


@pytest.fixture
def store(db):
    return Store.objects.create(name="Test Store", code="TST-STR", city="Mumbai")


@pytest.fixture
def warehouses(db, store):
    w1 = Warehouse.objects.create(name="Hub A", code="WH-A", store=store, city="Mumbai", capacity_units=1000)
    w2 = Warehouse.objects.create(name="Hub B", code="WH-B", store=store, city="Bengaluru", capacity_units=1000)
    return w1, w2


@pytest.fixture
def catalog(db, warehouses):
    w1, _ = warehouses
    cat = ProductCategory.objects.create(name="Men's Clothing")
    brand = Brand.objects.create(name="UrbanLoom")
    coll = Collection.objects.create(name="Core 2026")
    sz_m = ProductSize.objects.create(name="M", code="M", size_type="alpha", sort_order=3)
    sz_l = ProductSize.objects.create(name="L", code="L", size_type="alpha", sort_order=4)
    col_blk = ProductColor.objects.create(name="Black", code="BLK", hex_value="#000000")
    col_wht = ProductColor.objects.create(name="White", code="WHT", hex_value="#FFFFFF")
    prod = Product.objects.create(
        name="Cotton Oxford Shirt",
        sku="OX-001",
        category=cat,
        brand=brand,
        collection=coll,
        gender="men",
        status="active",
        base_price=Decimal("1500.00"),
        retail_price=Decimal("1500.00"),
        purchase_price=Decimal("700.00"),
    )
    v1 = ProductVariant.objects.create(product=prod, size=sz_m, color=col_blk, sku="OX-001-M-BLK", price=Decimal("1500.00"), cost_price=Decimal("700.00"), stock_quantity=50)
    v2 = ProductVariant.objects.create(product=prod, size=sz_l, color=col_wht, sku="OX-001-L-WHT", price=Decimal("1500.00"), cost_price=Decimal("700.00"), stock_quantity=30)
    Inventory.objects.create(warehouse=w1, variant=v1, quantity_on_hand=50, reorder_level=10)
    Inventory.objects.create(warehouse=w1, variant=v2, quantity_on_hand=30, reorder_level=10)
    return {"category": cat, "brand": brand, "collection": coll, "sizes": (sz_m, sz_l), "colors": (col_blk, col_wht), "product": prod, "variants": (v1, v2)}


@pytest.fixture
def supplier(db):
    return Supplier.objects.create(name="Prime Fabrics", code="SUP-TST", email="sup@test.local", city="Surat")


@pytest.fixture
def coupon(db):
    return Coupon.objects.create(
        code="SAVE10",
        name="Save 10%",
        discount_type="percentage",
        discount_value=Decimal("10.00"),
        min_purchase=Decimal("500.00"),
        valid_from=timezone.now() - timedelta(days=1),
        valid_until=timezone.now() + timedelta(days=30),
    )


@pytest.fixture
def shipping_method(db):
    return ShippingMethod.objects.create(name="Standard", code="STD-T", carrier="BlueDart", cost=Decimal("99.00"))
