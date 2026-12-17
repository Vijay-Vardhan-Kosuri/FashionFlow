export interface UserRoleInfo {
  role__id: number
  role__code: string
  role__name: string
  store_id?: number | null
  warehouse_id?: number | null
}

export interface User {
  id: number
  email: string
  username?: string | null
  first_name: string
  last_name: string
  full_name: string
  phone: string
  user_type: string
  is_active: boolean
  is_superuser: boolean
  is_verified: boolean
  failed_login_attempts?: number
  locked_until?: string | null
  last_login?: string | null
  date_joined?: string
  roles: UserRoleInfo[]
  permissions: string[]
}

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface ProductVariant {
  id: number
  product: number
  product_name?: string
  size: number
  size_name: string
  size_code: string
  color: number
  color_name: string
  color_hex: string
  sku: string
  barcode: string
  price: string
  cost_price: string
  discounted_price?: string | null
  effective_price: string
  stock_quantity: number
  is_active: boolean
}

export interface Product {
  id: number
  name: string
  slug: string
  sku: string
  barcode: string
  category: number
  category_name: string
  subcategory?: number | null
  subcategory_name?: string | null
  brand?: number | null
  brand_name?: string | null
  collection?: number | null
  collection_name?: string | null
  description: string
  fabric: string
  material_composition: string
  care_instructions: string
  gender: string
  season: string
  status: string
  base_price: string
  purchase_price: string
  wholesale_price: string
  retail_price: string
  tax_rate: string
  is_featured: boolean
  profit_margin: string
  markup_percentage: string
  total_stock: number
  variants: ProductVariant[]
  created_at: string
}

export interface DashboardData {
  kpis: {
    total_revenue: number
    total_refunds: number
    total_expenses: number
    net_profit: number
    total_orders: number
    total_products: number
    total_variants: number
    total_customers: number
    total_employees: number
    total_suppliers: number
    total_warehouses: number
    total_inventory_value: number
    total_stock_units: number
    low_stock_alerts: number
    out_of_stock_alerts: number
    pending_returns: number
    pending_purchase_orders: number
    pending_transfers: number
  }
  orders_by_status: { status: string; count: number }[]
  revenue_by_day: { date: string; revenue: number; orders: number }[]
  top_products: { name: string; units: number; revenue: number }[]
  category_performance: { category: string; revenue: number; units: number }[]
  warehouse_capacity: { warehouse: string; code: string; capacity: number; used: number }[]
}
