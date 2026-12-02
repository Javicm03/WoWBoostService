<script setup lang="ts">
import { motion } from 'motion-v'
import type * as THREE from 'three'
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'

const canvasHost = ref<HTMLDivElement | null>(null)
const webglReady = ref(false)
const isDragging = ref(false)
const globeError = ref('')
const targetRotation = reactive({ x: -0.12, y: 0.5 })
const fallbackStyle = computed(() => ({
  transform: `rotateX(${targetRotation.x * 57.2958}deg) rotateY(${targetRotation.y * 57.2958}deg)`,
}))

const dragStart = { x: 0, y: 0, rotationX: 0, rotationY: 0 }
let pointerMoved = false
let dragResetTimer: ReturnType<typeof setTimeout> | undefined
let three: typeof import('three') | undefined
let renderer: THREE.WebGLRenderer | undefined
let scene: THREE.Scene | undefined
let camera: THREE.PerspectiveCamera | undefined
let globe: THREE.Group | undefined
let mapMaterial: THREE.MeshStandardMaterial | undefined
let mapTexture: THREE.CanvasTexture | undefined
let resizeObserver: ResizeObserver | undefined
let animationFrame = 0
let isUnmounted = false
const geometries: THREE.BufferGeometry[] = []
const materials: THREE.Material[] = []

function clamp(value: number, min: number, max: number) {
  return Math.min(max, Math.max(min, value))
}

function scheduleRender() {
  if (!animationFrame && renderer && scene && camera && globe) {
    animationFrame = requestAnimationFrame(renderFrame)
  }
}

function renderFrame() {
  animationFrame = 0
  if (!renderer || !scene || !camera || !globe) return

  const deltaX = targetRotation.x - globe.rotation.x
  const deltaY = targetRotation.y - globe.rotation.y
  globe.rotation.x += deltaX * 0.16
  globe.rotation.y += deltaY * 0.16
  if (Math.abs(deltaX) < 0.0005) globe.rotation.x = targetRotation.x
  if (Math.abs(deltaY) < 0.0005) globe.rotation.y = targetRotation.y
  renderer.render(scene, camera)

  if (Math.abs(deltaX) >= 0.0005 || Math.abs(deltaY) >= 0.0005) {
    animationFrame = requestAnimationFrame(renderFrame)
  }
}

function createLatitudeRing(latitude: number, material: THREE.LineBasicMaterial) {
  if (!globe || !three) return
  const radius = Math.sin(latitude)
  const y = Math.cos(latitude)
  const points = Array.from({ length: 97 }, (_, index) => {
    const longitude = (index / 96) * Math.PI * 2
    return new three.Vector3(Math.cos(longitude) * radius, y, Math.sin(longitude) * radius)
  })
  const geometry = new three.BufferGeometry().setFromPoints(points)
  geometries.push(geometry)
  globe.add(new three.LineLoop(geometry, material))
}

function createLongitudeLine(longitude: number, material: THREE.LineBasicMaterial) {
  if (!globe || !three) return
  const points = Array.from({ length: 49 }, (_, index) => {
    const latitude = (index / 48) * Math.PI
    return new three.Vector3(
      Math.sin(latitude) * Math.cos(longitude),
      Math.cos(latitude),
      Math.sin(latitude) * Math.sin(longitude),
    )
  })
  const geometry = new three.BufferGeometry().setFromPoints(points)
  geometries.push(geometry)
  globe.add(new three.Line(geometry, material))
}

function makeEquirectangularTexture(image: CanvasImageSource) {
  if (!three) return
  const canvas = document.createElement('canvas')
  canvas.width = 2048
  canvas.height = 1024
  const context = canvas.getContext('2d')
  if (!context) {
    globeError.value = 'No se pudo preparar la textura del mapa de Azeroth.'
    console.error('Could not create a 2D context for the Azeroth globe texture.')
    return
  }

  context.drawImage(image, 0, 0, canvas.width, canvas.height)
  const texture = new three.CanvasTexture(canvas)
  texture.colorSpace = three.SRGBColorSpace
  texture.anisotropy = renderer?.capabilities.getMaxAnisotropy() ?? 1
  return texture
}

function resizeGlobe() {
  const host = canvasHost.value
  if (!renderer || !camera || !host) return
  const { width, height } = host.getBoundingClientRect()
  if (width === 0 || height === 0) return
  renderer.setSize(width, height, false)
  camera.aspect = width / height
  camera.updateProjectionMatrix()
  scheduleRender()
}

async function initializeGlobe() {
  const host = canvasHost.value
  if (!host) return

  let engine: typeof import('three')
  try {
    engine = await import('three')
  }
  catch (error) {
    globeError.value = 'No se pudo cargar el motor del globo 3D.'
    console.error('Could not load Three.js for the Azeroth globe.', error)
    return
  }
  if (isUnmounted) return
  three = engine

  try {
    renderer = new engine.WebGLRenderer({ alpha: true, antialias: true, powerPreference: 'low-power' })
  }
  catch (error) {
    globeError.value = 'Tu navegador no permite mostrar el globo 3D.'
    console.error('Could not initialize the Azeroth globe WebGL renderer.', error)
    return
  }

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75))
  renderer.outputColorSpace = engine.SRGBColorSpace
  renderer.toneMapping = engine.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.15
  renderer.setClearColor(0x000000, 0)
  host.appendChild(renderer.domElement)

  scene = new engine.Scene()
  camera = new engine.PerspectiveCamera(34, 1, 0.1, 100)
  camera.position.set(0, 0, 4)
  globe = new engine.Group()
  globe.rotation.set(targetRotation.x, targetRotation.y, 0)
  scene.add(globe)

  scene.add(new engine.AmbientLight(0xe4d5b9, 1.6))
  const keyLight = new engine.DirectionalLight(0xfff0d2, 2.4)
  keyLight.position.set(-3, 3, 4)
  scene.add(keyLight)
  const rimLight = new engine.DirectionalLight(0x9caeaa, 1.6)
  rimLight.position.set(3, -1, -3)
  scene.add(rimLight)

  mapMaterial = new engine.MeshStandardMaterial({ color: 0xffffff, roughness: 0.93, metalness: 0.02 })
  const sphereGeometry = new engine.SphereGeometry(1, 96, 64)
  geometries.push(sphereGeometry)
  globe.add(new engine.Mesh(sphereGeometry, mapMaterial))

  const gridMaterial = new engine.LineBasicMaterial({
    color: 0x4c3b28,
    transparent: true,
    opacity: 0.24,
    depthWrite: false,
  })
  materials.push(gridMaterial)
  for (let degree = 20; degree < 180; degree += 40) {
    createLatitudeRing((degree * Math.PI) / 180, gridMaterial)
  }
  for (let degree = 0; degree < 180; degree += 30) {
    createLongitudeLine((degree * Math.PI) / 180, gridMaterial)
  }

  const orbitMaterial = new engine.MeshBasicMaterial({
    color: 0xc8a365,
    transparent: true,
    opacity: 0.52,
    depthWrite: false,
  })
  materials.push(orbitMaterial)
  const orbitGeometry = new engine.TorusGeometry(1.085, 0.006, 8, 128)
  geometries.push(orbitGeometry)
  const orbit = new engine.Mesh(orbitGeometry, orbitMaterial)
  orbit.rotation.set(0.9, 0.25, -0.2)
  globe.add(orbit)

  const textureLoader = new engine.TextureLoader()
  textureLoader.load(
    '/images/azeroth-map-background.png',
    (sourceTexture) => {
      const nextTexture = makeEquirectangularTexture(sourceTexture.image)
      sourceTexture.dispose()
      if (!nextTexture || isUnmounted || !mapMaterial) {
        nextTexture?.dispose()
        return
      }
      mapTexture = nextTexture
      mapMaterial.map = mapTexture
      mapMaterial.needsUpdate = true
      webglReady.value = true
      scheduleRender()
    },
    undefined,
    (error) => {
      globeError.value = 'No se pudo cargar el mapa de Azeroth.'
      console.error('Could not load the Azeroth map texture.', error)
    },
  )

  resizeGlobe()
  resizeObserver = new ResizeObserver(resizeGlobe)
  resizeObserver.observe(host)
  scheduleRender()
}

function onPointerDown(event: PointerEvent) {
  if (!globe) return
  if (dragResetTimer) clearTimeout(dragResetTimer)
  isDragging.value = true
  pointerMoved = false
  dragStart.x = event.clientX
  dragStart.y = event.clientY
  dragStart.rotationX = targetRotation.x
  dragStart.rotationY = targetRotation.y
  event.currentTarget instanceof HTMLElement && event.currentTarget.setPointerCapture(event.pointerId)
}

function onPointerMove(event: PointerEvent) {
  if (!isDragging.value) return
  const deltaX = event.clientX - dragStart.x
  const deltaY = event.clientY - dragStart.y
  if (Math.abs(deltaX) + Math.abs(deltaY) > 4) pointerMoved = true
  targetRotation.y = dragStart.rotationY + deltaX * 0.008
  targetRotation.x = clamp(dragStart.rotationX + deltaY * 0.008, -1.45, 1.45)
  scheduleRender()
}

function onPointerUp(event: PointerEvent) {
  isDragging.value = false
  if (pointerMoved) {
    dragResetTimer = setTimeout(() => {
      pointerMoved = false
    }, 0)
  }
  if (event.currentTarget instanceof HTMLElement && event.currentTarget.hasPointerCapture(event.pointerId)) {
    event.currentTarget.releasePointerCapture(event.pointerId)
  }
}

function onClick() {
  if (pointerMoved) {
    pointerMoved = false
    return
  }
  targetRotation.y += Math.PI / 12
  scheduleRender()
}

function onKeydown(event: KeyboardEvent) {
  const step = Math.PI / 12
  if (event.key === 'ArrowLeft') targetRotation.y -= step
  else if (event.key === 'ArrowRight') targetRotation.y += step
  else if (event.key === 'ArrowUp') targetRotation.x = clamp(targetRotation.x - step, -1.45, 1.45)
  else if (event.key === 'ArrowDown') targetRotation.x = clamp(targetRotation.x + step, -1.45, 1.45)
  else return
  event.preventDefault()
  scheduleRender()
}

onMounted(initializeGlobe)

onBeforeUnmount(() => {
  isUnmounted = true
  resizeObserver?.disconnect()
  if (dragResetTimer) clearTimeout(dragResetTimer)
  if (animationFrame) cancelAnimationFrame(animationFrame)
  mapTexture?.dispose()
  geometries.forEach(geometry => geometry.dispose())
  materials.forEach(material => material.dispose())
  renderer?.dispose()
  renderer?.domElement.remove()
})
</script>

<template>
  <motion.button
    type="button"
    class="hero-globe-control"
    :class="{ 'is-dragging': isDragging }"
    aria-label="Globo 3D de Azeroth. Arrastra para girar el globo entero o usa las flechas del teclado."
    :initial="{ opacity: 0, y: 22 }"
    :animate="{ opacity: 1, y: 0 }"
    :transition="{ duration: 0.75, delay: 0.2, ease: [0.22, 1, 0.36, 1] }"
    :whileHover="{ scale: 1.025 }"
    :whilePress="{ scale: 0.98 }"
    @pointerdown="onPointerDown"
    @pointermove="onPointerMove"
    @pointerup="onPointerUp"
    @pointercancel="onPointerUp"
    @click="onClick"
    @keydown="onKeydown"
  >
    <div ref="canvasHost" class="globe-canvas" aria-hidden="true" />
    <div v-if="!webglReady" class="globe-fallback" :style="fallbackStyle" aria-hidden="true" />
    <span v-if="globeError" class="globe-error" role="status">{{ globeError }}</span>
  </motion.button>
</template>

<style scoped>
.hero-globe-control {
  position: relative;
  display: block;
  width: 100%;
  aspect-ratio: 1;
  padding: 0;
  border: 0;
  color: inherit;
  background: transparent;
  cursor: grab;
  touch-action: none;
  transform-style: preserve-3d;
}

.hero-globe-control:active,
.hero-globe-control.is-dragging {
  cursor: grabbing;
}

.hero-globe-control:focus-visible {
  outline: 2px solid #d0a568;
  outline-offset: 7px;
  border-radius: 50%;
}

.globe-canvas,
.globe-fallback {
  position: absolute;
  inset: 0;
  border-radius: 50%;
}

.globe-canvas {
  z-index: 1;
  overflow: visible;
  filter: drop-shadow(0 22px 24px #0009);
}

.globe-canvas :deep(canvas) {
  display: block;
  width: 100%;
  height: 100%;
}

.globe-fallback {
  z-index: 0;
  background: url('/images/azeroth-map-background.png') center / cover;
  box-shadow: inset -26px -8px 40px #111713b8, inset 13px 10px 24px #f4d68a55, 0 22px 24px #0009;
  transform-style: preserve-3d;
}

.globe-fallback::after {
  position: absolute;
  inset: 0;
  border: 1px solid #e0c58b77;
  border-radius: inherit;
  background: radial-gradient(ellipse at 32% 26%, #fff8df55, transparent 37%), linear-gradient(90deg, transparent 53%, #10161344);
  content: '';
}

.globe-error {
  position: absolute;
  z-index: 3;
  right: 5%;
  bottom: 10%;
  left: 5%;
  color: #f0b4a9;
  font-size: .62rem;
  text-align: center;
  text-shadow: 0 2px 8px #000;
}

@media (prefers-reduced-motion: reduce) {
  .hero-globe-control {
    transition: none;
  }
}
</style>
