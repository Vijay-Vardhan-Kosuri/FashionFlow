import pytest
from apps.inventory.models import Inventory

@pytest.mark.django_db
def test_low_and_out_of_stock_flags(warehouses, catalog):
    w1, _ = warehouses
    inv = Inventory.objects.get(warehouse=w1, variant=catalog["variants"][0])
    inv.quantity_on_hand = 5
    inv.save()
    assert inv.is_low_stock is True
    inv.quantity_on_hand = 0
    inv.save()
    assert inv.is_out_of_stock is True
