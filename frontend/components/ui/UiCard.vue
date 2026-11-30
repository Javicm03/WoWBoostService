<script setup lang="ts">
import { cn } from '~/lib/utils'
const props = defineProps<{ class?: string }>()
</script>
<template><div :class="cn('rounded-xl border border-white/10 bg-card text-foreground shadow-sm', props.class)"><slot /></div></template>
