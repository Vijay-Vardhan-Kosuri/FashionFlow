import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { StatusBadge } from '@/components/ui/StatusBadge'

describe('StatusBadge', () => {
  it('renders readable status label', () => {
    render(<StatusBadge status="pending_approval" />)
    expect(screen.getByText('pending approval')).toBeInTheDocument()
  })
})
