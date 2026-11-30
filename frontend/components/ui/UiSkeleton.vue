<script setup lang="ts">
import { cn } from '~/lib/utils'

const props = defineProps<{ class?: string }>()
</script>

<template>
  <div aria-hidden="true" :class="cn('ui-skeleton animate-pulse rounded-sm bg-muted', props.class)" />
</template>
