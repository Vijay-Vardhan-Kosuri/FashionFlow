"""Canonical RBAC permission codes and the 16 FashionFlow roles."""

PERMISSIONS = [
    # Products & Catalogue
    ("products.view", "View Products", "products"),
    ("products.create", "Create Products", "products"),
    ("products.update", "Update Products", "products"),
    ("products.delete", "Delete/Archive Products", "products"),
    ("products.import", "Bulk Import Products", "products"),
    ("products.export", "Export Products", "products"),
    # Inventory
    ("inventory.view", "View Inventory", "inventory"),
    ("inventory.adjust", "Adjust Inventory", "inventory"),
    ("inventory.transfer", "Transfer Inventory", "inventory"),
    ("inventory.approve_transfer", "Approve Stock Transfers", "inventory"),
    # Warehouses
    ("warehouses.view", "View Warehouses", "warehouses"),
    ("warehouses.manage", "Manage Warehouses", "warehouses"),
    # Suppliers & Procurement
    ("suppliers.view", "View Suppliers", "suppliers"),
    ("suppliers.manage", "Manage Suppliers", "suppliers"),
    ("procurement.view", "View Purchase Orders", "procurement"),
    ("procurement.create", "Create Purchase Orders", "procurement"),
    ("procurement.approve", "Approve Purchase Orders", "procurement"),
    ("procurement.receive", "Receive Purchase Order Stock", "procurement"),
    # Customers
    ("customers.view", "View Customers", "customers"),
    ("customers.manage", "Manage Customers", "customers"),
    # Orders
    ("orders.view", "View Orders", "orders"),
    ("orders.create", "Create Orders", "orders"),
    ("orders.process", "Process & Pack Orders", "orders"),
    ("orders.cancel", "Cancel Orders", "orders"),
    # Returns & Exchanges
    ("returns.view", "View Returns", "returns"),
    ("returns.create", "Create Return Requests", "returns"),
    ("returns.approve", "Approve/Reject Returns", "returns"),
    ("returns.inspect", "Inspect Returned Items", "returns"),
    # Payments & Finance
    ("payments.view", "View Payments", "payments"),
    ("payments.manage", "Manage Payments & Refunds", "payments"),
    ("finance.view", "View Financial Summaries", "finance"),
    # Shipping
    ("shipping.view", "View Shipments", "shipping"),
    ("shipping.manage", "Manage Shipping & Dispatch", "shipping"),
    # Discounts & Marketing
    ("discounts.view", "View Discounts & Coupons", "discounts"),
    ("discounts.manage", "Manage Discounts & Campaigns", "discounts"),
    # Dashboards & Reports
    ("dashboard.view", "View Business Dashboard", "dashboard"),
    ("reports.view", "View Reports", "reports"),
    ("reports.export", "Export Reports", "reports"),
    # Notifications
    ("notifications.view", "View Notifications", "notifications"),
    ("notifications.manage", "Manage Notifications", "notifications"),
    # Users, Roles & Settings
    ("users.view", "View Users", "users"),
    ("users.manage", "Manage Users", "users"),
    ("roles.view", "View Roles & Permissions", "rbac"),
    ("roles.manage", "Manage Roles & Permissions", "rbac"),
    ("audit.view", "View Audit Logs", "audit"),
    ("settings.manage", "Manage Application Settings", "settings"),
]

ALL_PERMISSION_CODES = [code for code, _, _ in PERMISSIONS]

ROLE_DEFINITIONS = {
    "super_admin": {
        "name": "Super Admin",
        "description": "Highest system authority with unrestricted access across all modules.",
        "permissions": ALL_PERMISSION_CODES,
    },
    "business_owner": {
        "name": "Business Owner",
        "description": "Executive visibility across all stores, finances, orders, and analytics.",
        "permissions": [p for p in ALL_PERMISSION_CODES if p not in ("roles.manage", "settings.manage")],
    },
    "store_manager": {
        "name": "Store Manager",
        "description": "Manages store operations, sales, inventory views, orders, and staff.",
        "permissions": [
            "dashboard.view", "products.view", "products.create", "products.update",
            "inventory.view", "inventory.adjust", "inventory.transfer", "warehouses.view",
            "customers.view", "customers.manage", "orders.view", "orders.create",
            "orders.process", "orders.cancel", "returns.view", "returns.approve",
            "shipping.view", "discounts.view", "reports.view", "reports.export",
            "notifications.view", "users.view",
        ],
    },
    "inventory_manager": {
        "name": "Inventory Manager",
        "description": "Controls stock levels, adjustments, transfers, and procurement.",
        "permissions": [
            "dashboard.view", "products.view", "inventory.view", "inventory.adjust",
            "inventory.transfer", "inventory.approve_transfer", "warehouses.view",
            "suppliers.view", "procurement.view", "procurement.create",
            "procurement.receive", "reports.view", "reports.export", "notifications.view",
        ],
    },
    "warehouse_manager": {
        "name": "Warehouse Manager",
        "description": "Oversees warehouse capacity, dispatches, transfers, and stock receipts.",
        "permissions": [
            "dashboard.view", "products.view", "inventory.view", "inventory.adjust",
            "inventory.transfer", "inventory.approve_transfer", "warehouses.view",
            "warehouses.manage", "procurement.view", "procurement.receive",
            "orders.view", "orders.process", "returns.view", "returns.inspect",
            "shipping.view", "shipping.manage", "reports.view", "notifications.view",
        ],
    },
    "warehouse_staff": {
        "name": "Warehouse Staff",
        "description": "Handles physical stock receipts, packing, and return inspections.",
        "permissions": [
            "dashboard.view", "products.view", "inventory.view", "warehouses.view",
            "procurement.view", "procurement.receive", "orders.view", "orders.process",
            "returns.view", "returns.inspect", "shipping.view", "notifications.view",
        ],
    },
    "product_manager": {
        "name": "Product Manager",
        "description": "Manages product catalogue, variants, sizing, colors, and pricing.",
        "permissions": [
            "dashboard.view", "products.view", "products.create", "products.update",
            "products.delete", "products.import", "products.export", "inventory.view",
            "discounts.view", "reports.view", "notifications.view",
        ],
    },
    "sales_manager": {
        "name": "Sales Manager",
        "description": "Leads sales team, monitors revenue trends, orders, and promotions.",
        "permissions": [
            "dashboard.view", "products.view", "inventory.view", "customers.view",
            "customers.manage", "orders.view", "orders.create", "orders.process",
            "orders.cancel", "returns.view", "payments.view", "shipping.view",
            "discounts.view", "reports.view", "reports.export", "notifications.view",
        ],
    },
    "sales_executive": {
        "name": "Sales Executive",
        "description": "Assists customers, creates orders, and tracks deliveries.",
        "permissions": [
            "dashboard.view", "products.view", "inventory.view", "customers.view",
            "customers.manage", "orders.view", "orders.create", "shipping.view",
            "discounts.view", "notifications.view",
        ],
    },
    "order_processing_executive": {
        "name": "Order Processing Executive",
        "description": "Verifies, packs, invoices, and dispatches incoming orders.",
        "permissions": [
            "dashboard.view", "products.view", "inventory.view", "orders.view",
            "orders.process", "orders.cancel", "payments.view", "shipping.view",
            "shipping.manage", "notifications.view",
        ],
    },
    "finance_manager": {
        "name": "Finance Manager",
        "description": "Manages revenue, refunds, supplier payments, and financial reports.",
        "permissions": [
            "dashboard.view", "orders.view", "procurement.view", "payments.view",
            "payments.manage", "finance.view", "returns.view", "reports.view",
            "reports.export", "audit.view", "notifications.view",
        ],
    },
    "accountant": {
        "name": "Accountant",
        "description": "Tracks invoices, tax records, payments, and reconciliations.",
        "permissions": [
            "dashboard.view", "orders.view", "procurement.view", "payments.view",
            "finance.view", "reports.view", "reports.export", "notifications.view",
        ],
    },
    "customer_support_executive": {
        "name": "Customer Support Executive",
        "description": "Handles customer queries, returns, exchanges, and order tracking.",
        "permissions": [
            "dashboard.view", "products.view", "customers.view", "orders.view",
            "orders.cancel", "returns.view", "returns.create", "returns.approve",
            "shipping.view", "notifications.view",
        ],
    },
    "marketing_manager": {
        "name": "Marketing Manager",
        "description": "Creates promotional campaigns, coupons, and seasonal offers.",
        "permissions": [
            "dashboard.view", "products.view", "customers.view", "discounts.view",
            "discounts.manage", "reports.view", "reports.export", "notifications.view",
        ],
    },
    "supplier": {
        "name": "Supplier",
        "description": "Restricted supplier portal for purchase orders and deliveries.",
        "permissions": [
            "dashboard.view", "suppliers.view", "procurement.view", "notifications.view",
        ],
    },
    "customer": {
        "name": "Customer",
        "description": "Storefront access for browsing, cart, ordering, and returns.",
        "permissions": [
            "dashboard.view", "products.view", "orders.create", "returns.create",
            "discounts.view", "notifications.view",
        ],
    },
}
