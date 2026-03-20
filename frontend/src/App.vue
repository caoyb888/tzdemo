<template>
  <div id="app-root">
    <header class="app-header">
      <span class="logo">河北天柱 · 烧结看火系统 · 点火料面智能监控 Demo</span>
    </header>
    <main class="app-main">
      <p style="color: #6b7280; text-align: center; margin-top: 4rem;">组件开发中...</p>
    </main>
  </div>
</template>

<script setup>
</script>

<style>
:root {
  --color-l1: #22c55e;
  --color-l2: #f59e0b;
  --color-l3: #ef4444;
  --color-l4: #dc2626;
  --color-alarm-bg: rgba(239, 68, 68, 0.08);
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: #0f172a;
  color: #e2e8f0;
  min-height: 100vh;
}
</style>

<style scoped>
.app-header {
  background: #1e293b;
  border-bottom: 1px solid #334155;
  padding: 0.75rem 1.5rem;
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 0.05em;
}

.app-main {
  padding: 1.5rem;
}
</style>
