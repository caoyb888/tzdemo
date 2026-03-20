<template>
  <div class="app" :class="{ alarming: store.alarm }">

    <!-- 告警横幅（alarm 时出现） -->
    <div v-if="store.alarm" class="alarm-banner">
      ⚠ 告警：{{ store.levelName }} — 请立即检查点火状态
    </div>

    <!-- 顶部导航栏 -->
    <header class="header">
      <span class="logo">河北天柱 · 烧结看火智能监控</span>
      <div class="header-right">
        <span v-if="store.mode === 'mock'" class="mock-badge">Mock 模式</span>
        <span class="status-dot" :class="store.connected ? 'online' : 'offline'">
          <i class="dot-icon"></i>
          {{ store.connected ? '在线 · 推理中' : '连接中...' }}
        </span>
      </div>
    </header>

    <!-- 主区：三栏 -->
    <main class="main-grid">
      <VideoPanel />
      <DetectionResult />
      <AlertLog />
    </main>

    <!-- 场景切换栏 -->
    <div class="scenario-bar">
      <span class="scenario-label">场景切换：</span>
      <button v-for="s in scenarios" :key="s.key"
              class="scenario-btn"
              :class="{ active: currentScenario === s.key }"
              @click="onSwitch(s.key)">
        {{ s.label }}
      </button>
    </div>

    <!-- 历史趋势图 -->
    <div class="trend-wrap">
      <TrendChart />
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useDetectionStore } from '@/stores/detection'
import { connectWS, switchScenario } from '@/utils/websocket'
import VideoPanel      from '@/components/VideoPanel.vue'
import DetectionResult from '@/components/DetectionResult.vue'
import AlertLog        from '@/components/AlertLog.vue'
import TrendChart      from '@/components/TrendChart.vue'

const store = useDetectionStore()

const scenarios = [
  { key: 'normal', label: '正常点火' },
  { key: 'weak',   label: '点火偏弱' },
  { key: 'under',  label: '欠点火'   },
  { key: 'uneven', label: '偏点火'   },
]
const currentScenario = ref('normal')

async function onSwitch(key) {
  currentScenario.value = key
  await switchScenario(key)
}

onMounted(() => connectWS())
</script>

<style>
/* ── CSS 变量 ── */
:root {
  --color-l1: #22c55e;
  --color-l2: #f59e0b;
  --color-l3: #ef4444;
  --color-l4: #dc2626;
  --color-alarm-bg: rgba(239, 68, 68, 0.08);
  --bg-base:    #0f172a;
  --bg-panel:   #1e293b;
  --bg-panel2:  #263348;
  --border:     #334155;
  --text-main:  #e2e8f0;
  --text-muted: #94a3b8;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: var(--bg-base);
  color: var(--text-main);
  min-height: 100vh;
  font-size: 14px;
}

/* 告警横幅动画 */
@keyframes alarm-flash {
  0%, 100% { background: var(--color-l3); }
  50%       { background: var(--color-l4); }
}
.alarm-banner {
  animation: alarm-flash 1s ease-in-out infinite;
  color: #fff; text-align: center; padding: 10px;
  font-weight: 600; letter-spacing: 0.05em; font-size: 15px;
}
</style>

<style scoped>
.app { display: flex; flex-direction: column; min-height: 100vh; }

/* ── Header ── */
.header {
  display: flex; align-items: center; justify-content: space-between;
  background: var(--bg-panel);
  border-bottom: 1px solid var(--border);
  padding: 0.65rem 1.25rem;
}
.logo { font-size: 1rem; font-weight: 600; letter-spacing: 0.04em; }
.header-right { display: flex; align-items: center; gap: 0.75rem; }
.status-dot {
  display: flex; align-items: center; gap: 6px;
  font-size: 0.8rem; padding: 3px 10px;
  border-radius: 999px; border: 1px solid var(--border);
}
.dot-icon { display: inline-block; width: 8px; height: 8px; border-radius: 50%; }
.status-dot.online  { color: var(--color-l1); border-color: var(--color-l1); }
.status-dot.online .dot-icon  { background: var(--color-l1); box-shadow: 0 0 6px var(--color-l1); }
.status-dot.offline { color: var(--text-muted); }
.status-dot.offline .dot-icon { background: var(--text-muted); }
.mock-badge {
  font-size: 0.72rem; padding: 2px 8px;
  background: rgba(245,158,11,0.15);
  color: var(--color-l2); border: 1px solid var(--color-l2);
  border-radius: 4px; letter-spacing: 0.03em;
}

/* ── 三栏 ── */
.main-grid {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr;
  gap: 0.75rem;
  padding: 0.75rem;
}

/* ── 场景切换栏 ── */
.scenario-bar {
  display: flex; align-items: center; gap: 0.5rem;
  padding: 0.6rem 0.75rem;
  background: var(--bg-panel);
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
}
.scenario-label { color: var(--text-muted); font-size: 0.82rem; margin-right: 4px; }
.scenario-btn {
  padding: 5px 18px; border-radius: 4px;
  border: 1px solid var(--border);
  background: transparent; color: var(--text-muted);
  cursor: pointer; font-size: 0.82rem; transition: all 0.2s;
}
.scenario-btn:hover  { border-color: var(--color-l1); color: var(--color-l1); }
.scenario-btn.active { background: var(--color-l1); color: #0f172a; border-color: var(--color-l1); font-weight: 600; }

/* ── 趋势图容器 ── */
.trend-wrap { padding: 0 0.75rem 0.75rem; }
</style>
