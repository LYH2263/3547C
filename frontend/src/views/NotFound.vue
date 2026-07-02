<template>
  <section class="not-found panel reveal">
    <h1 class="brand-font">404</h1>
    <p>页面不存在，请返回系统主入口继续操作。</p>
    <el-button type="primary" @click="$router.push('/dashboard')">返回概览</el-button>
  </section>
</template>

<style scoped>
.not-found {
  margin: 80px auto;
  max-width: 520px;
  text-align: center;
  padding: 30px;
}

.not-found h1 {
  margin: 0;
  font-size: 72px;
  color: #1b5645;
}

.not-found p {
  margin: 10px 0 18px;
  color: #3b6256;
}
</style>
