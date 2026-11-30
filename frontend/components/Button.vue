<script setup lang="ts">
import type { Component } from 'vue'
import { NuxtLink } from '#components'
import { Primitive } from 'reka-ui'
import { cva } from 'class-variance-authority'
import { cn } from '~/lib/utils'

const props = withDefaults(defineProps<{
  as?: string | Component
  variant?: 'primary' | 'outline' | 'ghost' | 'secondary'
  size?: 'sm' | 'md' | 'icon'
  class?: string
}>(), { as: 'button', variant: 'primary', size: 'md' })

const buttonVariants = cva('inline-flex shrink-0 items-center justify-center gap-2 rounded-sm font-semibold leading-none whitespace-nowrap transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:pointer-events-none disabled:opacity-50', {
  variants: {
    variant: {
      primary: 'bg-primary text-[#24180c] shadow-[0_8px_28px_rgba(209,151,43,.22)] hover:bg-[#ffe29a] hover:-translate-y-px',
      secondary: 'border border-accent/50 bg-accent/10 text-[#c4d5c9] hover:border-accent hover:bg-accent/20',
      outline: 'border border-primary/45 bg-transparent text-foreground hover:border-primary hover:bg-primary/10',
      ghost: 'text-foreground hover:bg-white/[.06]',
    },
    size: {
      md: 'h-11 px-5 text-sm',
      sm: 'h-[38px] px-4 text-xs',
      icon: 'size-10 rounded-sm p-0',
    },
  },
  defaultVariants: { variant: 'primary', size: 'md' },
})

const buttonClass = computed(() => cn(buttonVariants({ variant: props.variant, size: props.size }), props.class))
const renderAs = computed(() => props.as === 'NuxtLink' ? NuxtLink : props.as)
</script>

<template>
  <Primitive :as="renderAs" :class="buttonClass"><slot /></Primitive>
</template>
