import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { Modal } from '@/components/ui/Modal'

describe('Modal', () => {
  it('renders when open and fires onClose', () => {
    const onClose = vi.fn()
    render(<Modal open={true} onClose={onClose} title="Edit Product"><p>Body</p></Modal>)
    expect(screen.getByText('Edit Product')).toBeInTheDocument()
    fireEvent.click(screen.getByLabelText('Close modal'))
    expect(onClose).toHaveBeenCalledTimes(1)
  })
  it('renders nothing when closed', () => {
    const { container } = render(<Modal open={false} onClose={() => {}} title="Hidden"><p>X</p></Modal>)
    expect(container.firstChild).toBeNull()
  })
})
