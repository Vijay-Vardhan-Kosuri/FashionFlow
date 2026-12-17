import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { PageHeader } from '@/components/ui/PageHeader'

describe('PageHeader', () => {
  it('renders title, subtitle, and actions', () => {
    render(<PageHeader title="Orders" subtitle="Track orders" actions={<button>New</button>} />)
    expect(screen.getByText('Orders')).toBeInTheDocument()
    expect(screen.getByText('New')).toBeInTheDocument()
  })
})
