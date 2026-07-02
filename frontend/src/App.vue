<template>
  <ErrorBoundary>
    <AppShell>
      <router-view />
    </AppShell>
  </ErrorBoundary>
</template>

<script setup>
import AppShell from './components/AppShell.vue'
import ErrorBoundary from './components/ErrorBoundary.vue'
</script>
