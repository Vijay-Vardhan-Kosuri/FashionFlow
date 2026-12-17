import csv
import io
from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.audit.services import log_audit
from apps.inventory.models import Inventory, InventoryMovement
from apps.orders.models import Order
from apps.payments.models import Payment, Refund
from apps.procurement.models import PurchaseOrder
from apps.products.models import Product
from apps.rbac.permissions import HasRBACPermission
from apps.returns.models import ReturnRequest


REPORT_TYPES = {
    "inventory": ("Product Inventory Report", ["Warehouse", "SKU", "Product", "Size", "Color", "On Hand", "Reserved", "Reorder Level"]),
    "orders": ("Customer Orders Report", ["Order #", "Customer", "Email", "Status", "Payment", "Subtotal", "Discount", "Tax", "Total", "Created"]),
    "sales": ("Sales Transactions Report", ["Reference", "Order #", "Method", "Amount", "Status", "Reconciled", "Date"]),
    "returns": ("Returns & Refunds Report", ["Return #", "Order #", "Customer", "Type", "Reason", "Status", "Refund Amount", "Created"]),
    "procurement": ("Purchase Orders Report", ["PO #", "Supplier", "Warehouse", "Status", "Subtotal", "Tax", "Total", "Expected Delivery"]),
    "products": ("Product Catalogue Report", ["SKU", "Name", "Category", "Brand", "Gender", "Season", "Status", "Retail Price", "Purchase Price"]),
    "movements": ("Stock Movements Report", ["Warehouse", "SKU", "Type", "Delta", "Before", "After", "Reference", "Date"]),
    "refunds": ("Refunds Report", ["Reference", "Order #", "Amount", "Reason", "Status", "Date"]),
}


def _collect_rows(report_type: str):
    if report_type == "inventory":
        return [
            [i.warehouse.code, i.variant.sku, i.variant.product.name, i.variant.size.name, i.variant.color.name, i.quantity_on_hand, i.quantity_reserved, i.reorder_level]
            for i in Inventory.objects.select_related("warehouse", "variant__product", "variant__size", "variant__color").all()[:500]
        ]
    if report_type == "orders":
        return [
            [o.order_number, o.customer.full_name, o.customer.email, o.status, o.payment_status, str(o.subtotal), str(o.discount_amount), str(o.tax_amount), str(o.total_amount), o.created_at.strftime("%Y-%m-%d")]
            for o in Order.objects.select_related("customer").all()[:500]
        ]
    if report_type == "sales":
        return [
            [p.reference_id, p.order.order_number, p.method, str(p.amount), p.status, "Yes" if p.reconciled else "No", p.created_at.strftime("%Y-%m-%d")]
            for p in Payment.objects.select_related("order").all()[:500]
        ]
    if report_type == "returns":
        return [
            [r.return_number, r.order.order_number, r.customer.full_name, r.return_type, r.reason, r.status, str(r.refund_amount), r.created_at.strftime("%Y-%m-%d")]
            for r in ReturnRequest.objects.select_related("order", "customer").all()[:500]
        ]
    if report_type == "procurement":
        return [
            [po.po_number, po.supplier.name, po.warehouse.name, po.status, str(po.subtotal), str(po.tax_amount), str(po.total_amount), str(po.expected_delivery or "")]
            for po in PurchaseOrder.objects.select_related("supplier", "warehouse").all()[:500]
        ]
    if report_type == "products":
        return [
            [p.sku, p.name, p.category.name if p.category else "", p.brand.name if p.brand else "", p.gender, p.season, p.status, str(p.retail_price), str(p.purchase_price)]
            for p in Product.objects.select_related("category", "brand").all()[:500]
        ]
    if report_type == "movements":
        return [
            [m.warehouse.code, m.variant.sku, m.movement_type, m.quantity_delta, m.quantity_before, m.quantity_after, m.reference_id, m.created_at.strftime("%Y-%m-%d %H:%M")]
            for m in InventoryMovement.objects.select_related("warehouse", "variant").all()[:500]
        ]
    if report_type == "refunds":
        return [
            [rf.refund_reference, rf.payment.order.order_number, str(rf.amount), rf.reason, rf.status, rf.created_at.strftime("%Y-%m-%d")]
            for rf in Refund.objects.select_related("payment__order").all()[:500]
        ]
    return []


class ReportListView(APIView):
    permission_classes = [HasRBACPermission]
    required_permission = "reports.view"

    def get(self, request):
        return Response([
            {"type": key, "title": title, "columns": cols, "formats": ["csv", "xlsx", "pdf"]}
            for key, (title, cols) in REPORT_TYPES.items()
        ])


class ReportExportView(APIView):
    permission_classes = [HasRBACPermission]
    required_permission = "reports.export"

    def get(self, request, report_type: str):
        if report_type not in REPORT_TYPES:
            return Response({"error": True, "message": "Unknown report type."}, status=404)
        fmt = (request.query_params.get("export_format") or request.query_params.get("format") or "csv").lower()
        title, headers = REPORT_TYPES[report_type]
        rows = _collect_rows(report_type)
        log_audit(
            action="export",
            module="reports",
            user=request.user,
            record_type="Report",
            record_id=report_type,
            description=f"Exported {report_type} report as {fmt}",
            request=request,
        )

        if fmt == "xlsx":
            wb = Workbook()
            ws = wb.active
            ws.title = report_type.capitalize()
            ws.append(headers)
            for row in rows:
                ws.append(row)
            buf = io.BytesIO()
            wb.save(buf)
            buf.seek(0)
            resp = HttpResponse(
                buf.getvalue(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp["Content-Disposition"] = f'attachment; filename="fashionflow_{report_type}.xlsx"'
            return resp

        if fmt == "pdf":
            buf = io.BytesIO()
            doc = SimpleDocTemplate(buf, pagesize=landscape(letter))
            styles = getSampleStyleSheet()
            elements = [Paragraph(f"FashionFlow - {title}", styles["Title"]), Spacer(1, 12)]
            table_data = [headers] + [[str(c) for c in r] for r in rows[:100]]
            tbl = Table(table_data, repeatRows=1)
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ]))
            elements.append(tbl)
            doc.build(elements)
            buf.seek(0)
            resp = HttpResponse(buf.getvalue(), content_type="application/pdf")
            resp["Content-Disposition"] = f'attachment; filename="fashionflow_{report_type}.pdf"'
            return resp

        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="fashionflow_{report_type}.csv"'
        writer = csv.writer(resp)
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)
        return resp
