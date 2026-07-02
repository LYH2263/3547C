<template>
  <div>
    <slot v-if="!hasError" />
    <section v-else class="error-card panel">
      <h2 class="brand-font">页面出现异常</h2>
      <p>系统已拦截本次异常，请刷新重试或重新登录。</p>
      <el-button type="primary" @click="reset">重新加载</el-button>
    </section>
  </div>
</template>

<script>
export default {
  name: 'ErrorBoundary',
  data() {
    return { hasError: false }
  },
  errorCaptured() {
    this.hasError = true
    return false
  },
  methods: {
    reset() {
      this.hasError = false
      window.location.reload()
    },
  },
}
</script>

<style scoped>
.error-card {
  max-width: 680px;
  margin: 120px auto;
  padding: 28px;
  text-align: center;
}
</style>
