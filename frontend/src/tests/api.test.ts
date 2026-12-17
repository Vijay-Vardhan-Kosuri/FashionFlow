import { describe, it, expect } from 'vitest'
import { unpackList } from '@/services/api'

describe('api helpers', () => {
  it('unpacks paginated results', () => {
    expect(unpackList({ results: [1, 2, 3] })).toEqual([1, 2, 3])
  })
  it('returns raw array unchanged', () => {
    expect(unpackList(['a', 'b'])).toEqual(['a', 'b'])
  })
})
