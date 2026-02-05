import { describe, it, expect, vi, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useStoryStore } from '../story'

describe('useStoryStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.stubGlobal('fetch', vi.fn())
  })

  it('ingestCanon calls POST /canon/ingest', async () => {
    const mockFetch = vi.mocked(fetch)
    mockFetch.mockResolvedValueOnce({ ok: true } as Response)
    const store = useStoryStore()
    await store.ingestCanon('Some story bible text.')
    expect(mockFetch).toHaveBeenCalledWith(
      '/canon/ingest',
      expect.objectContaining({
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: 'Some story bible text.' }),
      })
    )
  })

  it('generateVariations sets variations and lastContext on success', async () => {
    const mockFetch = vi.mocked(fetch)
    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => ({
        variations: [{ text: 'Scene text here.' }],
        context: 'Canon snippet.',
      }),
    } as Response)
    const store = useStoryStore()
    await store.generateVariations('Write a scene.')
    expect(store.variations).toHaveLength(1)
    expect(store.variations[0].text).toBe('Scene text here.')
    expect(store.lastContext).toBe('Canon snippet.')
    expect(store.error).toBeNull()
  })

  it('generateVariations sets error on failure', async () => {
    const mockFetch = vi.mocked(fetch)
    mockFetch.mockResolvedValueOnce({ ok: false, text: async () => 'Server error' } as Response)
    const store = useStoryStore()
    await store.generateVariations('Write a scene.')
    expect(store.error).toBe('Server error')
  })

  it('commitToCanon calls POST /canon/commit', async () => {
    const mockFetch = vi.mocked(fetch)
    mockFetch.mockResolvedValueOnce({ ok: true } as Response)
    const store = useStoryStore()
    await store.commitToCanon('Selected variation text.')
    expect(mockFetch).toHaveBeenCalledWith(
      '/canon/commit',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ text: 'Selected variation text.' }),
      })
    )
  })

  it('denyWithReason calls POST /feedback/deny', async () => {
    const mockFetch = vi.mocked(fetch)
    mockFetch.mockResolvedValueOnce({ ok: true } as Response)
    const store = useStoryStore()
    await store.denyWithReason('Do not use modern slang.')
    expect(mockFetch).toHaveBeenCalledWith(
      '/feedback/deny',
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ reason: 'Do not use modern slang.' }),
      })
    )
  })
})
