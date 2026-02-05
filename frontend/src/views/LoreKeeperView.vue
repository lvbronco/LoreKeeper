<script setup lang="ts">
import { ref } from 'vue'
import DenyModal from '../components/DenyModal.vue'
import { useStoryStore } from '../stores/story'

const store = useStoryStore()
const bibleText = ref('')
const scenePrompt = ref('')
const showAgentLog = ref(false)
const showDenyModal = ref(false)

function ingest() {
  store.ingestCanon(bibleText.value)
}

function generate() {
  store.generateVariations(scenePrompt.value)
}

function openDeny(_text: string) {
  showDenyModal.value = true
}

function onDenySubmit(reason: string) {
  store.denyWithReason(reason)
  showDenyModal.value = false
}
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <header class="border-b border-gray-700 px-4 py-2 flex items-center justify-between">
      <h1 class="text-xl font-semibold text-gray-100">LoreKeeper</h1>
      <button
        type="button"
        class="text-sm text-gray-400 hover:text-gray-200"
        @click="showAgentLog = !showAgentLog"
      >
        {{ showAgentLog ? 'Hide' : 'Show' }} Agent Log
      </button>
    </header>

    <div class="flex flex-1 overflow-hidden">
      <aside v-if="showAgentLog" class="w-72 border-r border-gray-700 p-4 overflow-y-auto bg-gray-800/50">
        <h2 class="text-sm font-medium text-gray-400 mb-2">Agent Log</h2>
        <pre class="text-xs text-gray-500 whitespace-pre-wrap">{{ store.lastContext ?? 'No context yet.' }}</pre>
      </aside>

      <main class="flex-1 flex overflow-hidden">
        <section class="w-1/2 border-r border-gray-700 flex flex-col p-4">
          <h2 class="text-sm font-medium text-gray-400 mb-2">Story Bible</h2>
          <textarea
            v-model="bibleText"
            placeholder="Paste or type your Story Bible (canon) here..."
            class="flex-1 min-h-[120px] w-full rounded border border-gray-600 bg-gray-800 text-gray-200 p-3 text-sm placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-amber-600"
          />
          <button
            type="button"
            class="mt-2 px-4 py-2 rounded bg-amber-600 text-gray-900 font-medium hover:bg-amber-500 focus:outline-none focus:ring-2 focus:ring-amber-500"
            @click="ingest"
          >
            Ingest to Canon
          </button>

          <h2 class="text-sm font-medium text-gray-400 mt-6 mb-2">Scene Prompt</h2>
          <textarea
            v-model="scenePrompt"
            placeholder="Describe the scene you want..."
            class="min-h-[80px] w-full rounded border border-gray-600 bg-gray-800 text-gray-200 p-3 text-sm placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-amber-600"
          />
          <button
            type="button"
            class="mt-2 px-4 py-2 rounded bg-amber-600 text-gray-900 font-medium hover:bg-amber-500 focus:outline-none focus:ring-2 focus:ring-amber-500"
            :disabled="store.generating"
            @click="generate"
          >
            {{ store.generating ? 'Generating...' : 'Generate Variation(s)' }}
          </button>
        </section>

        <section class="w-1/2 flex flex-col p-4 overflow-y-auto">
          <h2 class="text-sm font-medium text-gray-400 mb-2">Variations</h2>
          <div v-if="store.error" class="text-red-400 text-sm mb-2">{{ store.error }}</div>
          <div class="space-y-4">
            <div
              v-for="(v, i) in store.variations"
              :key="i"
              class="rounded border border-gray-600 bg-gray-800/50 p-4 prose prose-invert prose-sm max-w-none"
            >
              <p class="text-gray-300 whitespace-pre-wrap">{{ v.text }}</p>
              <div class="mt-3 flex gap-2">
                <button
                  type="button"
                  class="px-3 py-1.5 rounded bg-green-700/80 text-gray-200 text-sm hover:bg-green-600 focus:outline-none"
                  @click="store.commitToCanon(v.text)"
                >
                  Add to Canon
                </button>
                <button
                  type="button"
                  class="px-3 py-1.5 rounded bg-red-700/80 text-gray-200 text-sm hover:bg-red-600 focus:outline-none"
                  @click="openDeny(v.text)"
                >
                  Deny
                </button>
              </div>
            </div>
            <p v-if="store.variations.length === 0 && !store.generating" class="text-gray-500 text-sm">
              Generate a variation to see results here.
            </p>
          </div>
        </section>
      </main>
    </div>
    <DenyModal :show="showDenyModal" @close="showDenyModal = false" @submit="onDenySubmit" />
  </div>
</template>
