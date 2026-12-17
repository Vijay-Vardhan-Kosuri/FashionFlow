# FashionFlow RBAC Documentation

## 16 System Roles
1. `super_admin` — Highest unrestricted authority across all modules.
2. `business_owner` — Executive visibility across stores, finance, orders, and reports.
3. `store_manager` — Store operations, sales, orders, inventory, and staff views.
4. `inventory_manager` — Stock levels, adjustments, transfers, and procurement.
5. `warehouse_manager` — Warehouse capacity, dispatches, transfers, and inspections.
6. `warehouse_staff` — Stock receipts, packing, and return inspections.
7. `product_manager` — Catalogue, variants, sizes, colors, pricing, import/export.
8. `sales_manager` — Revenue trends, customers, orders, and sales team.
9. `sales_executive` — Customer orders, browsing, and tracking.
10. `order_processing_executive` — Order verification, packing, and dispatch.
11. `finance_manager` — Revenue, refunds, supplier payments, finance summaries.
12. `accountant` — Invoices, tax records, payments, reconciliations.
13. `customer_support_executive` — Customer queries, returns, and cancellations.
14. `marketing_manager` — Coupons, promotions, and banners.
15. `supplier` — Restricted supplier portal view.
16. `customer` — Storefront browsing, cart, checkout, order history, and returns.

Super Admin permissions cannot be restricted or deleted via API.
