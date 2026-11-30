<script setup lang="ts">
import { Primitive } from 'reka-ui'
import { cva } from 'class-variance-authority'
import { cn } from '~/lib/utils'

const props = withDefaults(defineProps<{
  variant?: 'primary' | 'outline' | 'ghost'
  size?: 'sm' | 'md'
  class?: string
}>(), { variant: 'primary', size: 'md' })

const buttonVariants = cva('inline-flex items-center justify-center gap-2 rounded-full font-semibold transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:pointer-events-none disabled:opacity-50', {
  variants: {
    variant: {
      primary: 'bg-primary text-[#24180c] shadow-[0_8px_28px_rgba(209,151,43,.22)] hover:bg-[#ffe29a] hover:-translate-y-px',
      outline: 'border border-white/15 bg-white/[.025] text-foreground hover:border-primary/50 hover:bg-white/[.06]',
      ghost: 'text-foreground hover:bg-white/[.06]',
    },
    size: { md: 'px-5 py-3 text-sm', sm: 'px-3.5 py-2 text-xs' },
  },
  defaultVariants: { variant: 'primary', size: 'md' },
})

const buttonClass = computed(() => cn(buttonVariants({ variant: props.variant, size: props.size }), props.class))
</script>
<template>
  <Primitive as="button" :class="buttonClass"><slot /></Primitive>
</template>
