from django.db import models, transaction
from django.core.exceptions import ValidationError
from .models import Inventory, InventoryMovement


def sync_variant_total_stock(variant):
    total = (
        Inventory.objects.filter(variant=variant).aggregate(
            total=models.Sum("quantity_on_hand")
        )["total"]
        or 0
    )
    variant.stock_quantity = max(0, total)
    variant.save(update_fields=["stock_quantity", "updated_at"])


@transaction.atomic
def apply_stock_change(
    *,
    warehouse,
    variant,
    quantity_delta: int,
    movement_type: str,
    user=None,
    reference_type: str = "",
    reference_id: str = "",
    notes: str = "",
    allow_negative: bool = False,
):
    inv, _ = Inventory.objects.select_for_update().get_or_create(
        warehouse=warehouse,
        variant=variant,
        defaults={"quantity_on_hand": 0},
    )
    before = inv.quantity_on_hand
    after = before + quantity_delta
    if not allow_negative and after < 0:
        raise ValidationError(
            f"Insufficient stock for {variant.sku} in {warehouse.code}. Available: {before}, requested change: {quantity_delta}."
        )
    inv.quantity_on_hand = after
    if movement_type == "damaged" and quantity_delta < 0:
        inv.quantity_damaged += abs(quantity_delta)
    elif movement_type == "lost" and quantity_delta < 0:
        inv.quantity_lost += abs(quantity_delta)
    inv.save()

    movement = InventoryMovement.objects.create(
        warehouse=warehouse,
        variant=variant,
        movement_type=movement_type,
        quantity_delta=quantity_delta,
        quantity_before=before,
        quantity_after=after,
        reference_type=reference_type,
        reference_id=str(reference_id) if reference_id else "",
        notes=notes,
        performed_by=user,
    )
    sync_variant_total_stock(variant)
    return inv, movement
