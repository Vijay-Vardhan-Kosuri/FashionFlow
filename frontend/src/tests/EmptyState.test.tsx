import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { EmptyState, LoadingState } from '@/components/ui/EmptyState'

describe('EmptyState & LoadingState', () => {
  it('renders empty state title and action', () => {
    render(<EmptyState title="No items" description="Add one" action={<button>Create</button>} />)
    expect(screen.getByText('No items')).toBeInTheDocument()
    expect(screen.getByText('Create')).toBeInTheDocument()
  })
  it('renders loading label', () => {
    render(<LoadingState label="Fetching..." />)
    expect(screen.getByText('Fetching...')).toBeInTheDocument()
  })
})
