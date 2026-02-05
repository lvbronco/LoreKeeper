<script setup lang="ts">
import { ref, watch } from 'vue'

const props = defineProps<{ show: boolean }>()
const emit = defineEmits<{ close: []; submit: [reason: string] }>()

const reason = ref('')

watch(() => props.show, (visible) => {
  if (visible) reason.value = ''
})

function submit() {
  const r = reason.value.trim()
  if (r) {
    emit('submit', r)
    emit('close')
  }
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="show"
      class="fixed inset-0 z-50 flex items-center justify-center bg-black/60"
      @click.self="$emit('close')"
    >
      <div class="w-full max-w-md rounded-lg border border-gray-600 bg-gray-800 p-4 shadow-xl">
        <h3 class="text-lg font-medium text-gray-200">Deny variation</h3>
        <p class="mt-1 text-sm text-gray-400">What should the system avoid next time?</p>
        <textarea
          v-model="reason"
          placeholder="e.g. Don't use modern slang"
          class="mt-3 min-h-[80px] w-full rounded border border-gray-600 bg-gray-700 text-gray-200 p-3 text-sm placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-amber-600"
          @keydown.enter.prevent="submit"
        />
        <div class="mt-4 flex justify-end gap-2">
          <button
            type="button"
            class="px-3 py-1.5 rounded border border-gray-600 text-gray-300 hover:bg-gray-700"
            @click="$emit('close')"
          >
            Cancel
          </button>
          <button
            type="button"
            class="px-3 py-1.5 rounded bg-red-700/80 text-gray-200 hover:bg-red-600 disabled:opacity-50"
            :disabled="!reason.trim()"
            @click="submit"
          >
            Submit
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>
