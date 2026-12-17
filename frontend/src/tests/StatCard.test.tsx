import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { StatCard } from '@/components/ui/StatCard'

describe('StatCard', () => {
  it('displays label, value, and hint', () => {
    render(<StatCard label="Revenue" value="₹12,000" hint="Last 30 days" />)
    expect(screen.getByText('Revenue')).toBeInTheDocument()
    expect(screen.getByText('₹12,000')).toBeInTheDocument()
    expect(screen.getByText('Last 30 days')).toBeInTheDocument()
  })
})
