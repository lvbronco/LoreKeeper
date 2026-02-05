import { defineStore } from 'pinia'
import { ref } from 'vue'

const API_BASE = ''

export interface Variation {
  text: string
}

export const useStoryStore = defineStore('story', () => {
  const variations = ref<Variation[]>([])
  const generating = ref(false)
  const error = ref<string | null>(null)
  const lastContext = ref<string | null>(null)

  async function ingestCanon(text: string) {
    error.value = null
    try {
      const res = await fetch(`${API_BASE}/canon/ingest`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      })
      if (!res.ok) throw new Error(await res.text())
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Ingest failed'
    }
  }

  async function generateVariations(prompt: string) {
    error.value = null
    generating.value = true
    try {
      const res = await fetch(`${API_BASE}/generate/variations`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt }),
      })
      if (!res.ok) throw new Error(await res.text())
      const data = await res.json()
      variations.value = data.variations ?? []
      lastContext.value = data.context ?? null
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Generate failed'
    } finally {
      generating.value = false
    }
  }

  async function commitToCanon(text: string) {
    error.value = null
    try {
      const res = await fetch(`${API_BASE}/canon/commit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      })
      if (!res.ok) throw new Error(await res.text())
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Commit failed'
    }
  }

  async function denyWithReason(reason: string) {
    error.value = null
    try {
      const res = await fetch(`${API_BASE}/feedback/deny`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason }),
      })
      if (!res.ok) throw new Error(await res.text())
    } catch (e) {
      error.value = e instanceof Error ? e.message : 'Deny failed'
    }
  }

  return {
    variations,
    generating,
    error,
    lastContext,
    ingestCanon,
    generateVariations,
    commitToCanon,
    denyWithReason,
  }
})
