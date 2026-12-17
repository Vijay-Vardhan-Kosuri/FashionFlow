import { describe, it, expect } from 'vitest'
import { formatCurrency, formatDate, extractErrorMessage } from '@/utils/format'

describe('format utils', () => {
  it('formats INR currency', () => {
    expect(formatCurrency(1500)).toContain('1,500')
  })
  it('handles null date gracefully', () => {
    expect(formatDate(null)).toBe('—')
  })
  it('extracts API error message', () => {
    expect(extractErrorMessage({ response: { data: { message: 'Bad input' } } })).toBe('Bad input')
  })
})
