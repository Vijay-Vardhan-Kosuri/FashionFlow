import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatCurrency(value: number | string | null | undefined): string {
  const num = Number(value ?? 0)
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 2,
  }).format(Number.isNaN(num) ? 0 : num)
}

export function formatDate(value: string | null | undefined): string {
  if (!value) return '—'
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return value
  return d.toLocaleDateString('en-IN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

export function formatDateTime(value: string | null | undefined): string {
  if (!value) return '—'
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return value
  return d.toLocaleString('en-IN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function stringifyErrorValue(val: unknown): string | null {
  if (typeof val === 'string' && val.trim()) return val
  if (Array.isArray(val) && val.length > 0) return stringifyErrorValue(val[0])
  if (val && typeof val === 'object') {
    const entries = Object.entries(val as Record<string, unknown>)
    if (entries.length > 0) {
      const [k, v] = entries[0]
      const inner = stringifyErrorValue(v)
      return inner ? `${k}: ${inner}` : null
    }
  }
  return null
}

export function extractErrorMessage(err: unknown, fallback = 'Something went wrong.'): string {
  if (typeof err === 'string' && err.trim()) return err
  const e = err as {
    response?: {
      data?: {
        message?: unknown
        detail?: unknown
        details?: unknown
        [key: string]: unknown
      }
    }
    message?: unknown
  }
  const data = e?.response?.data
  if (data) {
    const fromMessage = stringifyErrorValue(data.message)
    if (fromMessage) return fromMessage
    const fromDetail = stringifyErrorValue(data.detail)
    if (fromDetail) return fromDetail
    const fromDetails = stringifyErrorValue(data.details)
    if (fromDetails) return fromDetails
    const fromData = stringifyErrorValue(data)
    if (fromData) return fromData
  }
  const fromErrMessage = stringifyErrorValue(e?.message)
  if (fromErrMessage) return fromErrMessage
  return fallback
}
