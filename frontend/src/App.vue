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

    <!-- 主区：三栏（画面 | 识别结果 | 告警日志） -->
    <main class="main-grid">
      <!-- 左：画面区（占位） -->
      <section class="panel panel-video">
        <div class="panel-title">摄像头画面</div>
        <div class="video-placeholder">
          <img v-if="store.frameB64"
               :src="`data:image/jpeg;base64,${store.frameB64}`"
               class="video-frame" alt="实时帧" />
          <div v-else class="video-empty">等待画面...</div>
        </div>
      </section>

      <!-- 中：识别结果（占位） -->
      <section class="panel panel-result">
        <div class="panel-title">识别结果</div>
        <div class="result-level" :style="{ color: store.color }">
          {{ store.levelCode }}
        </div>
        <div class="result-name">{{ store.levelName }}</div>
        <div class="result-conf">置信度 {{ store.confidence }}%</div>
        <div class="prob-bars">
          <div v-for="(val, key) in store.probs" :key="key" class="prob-row">
            <span class="prob-label">{{ key }}</span>
            <div class="prob-track">
              <div class="prob-fill" :style="{ width: (val * 100).toFixed(1) + '%' }"></div>
            </div>
            <span class="prob-val">{{ (val * 100).toFixed(1) }}%</span>
          </div>
        </div>
      </section>

      <!-- 右：告警日志（占位） -->
      <section class="panel panel-alert">
        <div class="panel-title">告警日志</div>
        <div v-if="store.alarmLog.length === 0" class="alert-empty">当前无告警</div>
        <ul v-else class="alert-list">
          <li v-for="(item, i) in store.alarmLog" :key="i"
              :class="{ 'alert-item': true, 'alert-first': i === 0 }">
            <span class="alert-time">{{ item.time }}</span>
            <span class="alert-level" :class="`level-${item.level.toLowerCase()}`">
              {{ item.level }}
            </span>
            <span class="alert-name">{{ item.name }}</span>
          </li>
        </ul>
      </section>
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

    <!-- 趋势图（Day4 组件区占位） -->
    <section class="panel panel-trend">
      <div class="panel-title">历史趋势（最近 {{ store.trendData.length }} 条）</div>
      <div class="trend-placeholder">TrendChart 组件 — Day 4 实现</div>
    </section>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useDetectionStore } from '@/stores/detection'
import { connectWS, switchScenario } from '@/utils/websocket'

const store = useDetectionStore()

const scenarios = [
  { key: 'normal', label: '正常点火' },
  { key: 'weak',   label: '点火偏弱' },
  { key: 'under',  label: '欠点火' },
  { key: 'uneven', label: '偏点火' },
]
const currentScenario = ref('normal')

async function onSwitch(key) {
  currentScenario.value = key
  await switchScenario(key)
}

onMounted(() => {
  connectWS()
})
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

/* 告警横幅 */
@keyframes alarm-flash {
  0%, 100% { background: var(--color-l3); }
  50%       { background: var(--color-l4); }
}
.alarm-banner {
  animation: alarm-flash 1s ease-in-out infinite;
  color: #fff;
  text-align: center;
  padding: 10px;
  font-weight: 600;
  letter-spacing: 0.05em;
  font-size: 15px;
}

/* 告警状态：识别结果卡片红色边框 */
.alarming .panel-result {
  border: 2px solid var(--color-l3);
  box-shadow: 0 0 16px rgba(239, 68, 68, 0.25);
}
</style>

<style scoped>
/* ── 整体布局 ── */
.app { display: flex; flex-direction: column; min-height: 100vh; }

/* ── Header ── */
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--bg-panel);
  border-bottom: 1px solid var(--border);
  padding: 0.65rem 1.25rem;
}
.logo { font-size: 1rem; font-weight: 600; letter-spacing: 0.04em; }
.header-right { display: flex; align-items: center; gap: 0.75rem; }

/* 状态指示灯 */
.status-dot {
  display: flex; align-items: center; gap: 6px;
  font-size: 0.8rem; padding: 3px 10px;
  border-radius: 999px; border: 1px solid var(--border);
}
.dot-icon {
  display: inline-block; width: 8px; height: 8px;
  border-radius: 50%;
}
.status-dot.online  { color: var(--color-l1); border-color: var(--color-l1); }
.status-dot.online .dot-icon  { background: var(--color-l1); box-shadow: 0 0 6px var(--color-l1); }
.status-dot.offline { color: var(--text-muted); }
.status-dot.offline .dot-icon { background: var(--text-muted); }

/* Mock 徽标 */
.mock-badge {
  font-size: 0.72rem; padding: 2px 8px;
  background: rgba(245, 158, 11, 0.15);
  color: var(--color-l2); border: 1px solid var(--color-l2);
  border-radius: 4px; letter-spacing: 0.03em;
}

/* ── 三栏主区 ── */
.main-grid {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr;
  gap: 0.75rem;
  padding: 0.75rem;
}

/* ── 面板通用 ── */
.panel {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.875rem;
  transition: border 0.3s, box-shadow 0.3s;
}
.panel-title {
  font-size: 0.78rem; font-weight: 600; letter-spacing: 0.04em;
  color: var(--text-muted); text-transform: uppercase;
  margin-bottom: 0.65rem; padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
}

/* ── 画面区 ── */
.video-placeholder {
  background: #0a1120;
  border-radius: 4px;
  min-height: 280px;
  display: flex; align-items: center; justify-content: center;
  overflow: hidden;
}
.video-frame { width: 100%; height: auto; display: block; }
.video-empty { color: var(--text-muted); font-size: 0.85rem; }

/* ── 识别结果区 ── */
.result-level {
  font-size: 3rem; font-weight: 700;
  text-align: center; line-height: 1.1;
  margin: 0.5rem 0 0.2rem;
}
.result-name  { text-align: center; font-size: 1.1rem; margin-bottom: 0.25rem; }
.result-conf  { text-align: center; color: var(--text-muted); font-size: 0.85rem; margin-bottom: 1rem; }

.prob-bars { display: flex; flex-direction: column; gap: 6px; }
.prob-row  { display: flex; align-items: center; gap: 8px; }
.prob-label { width: 22px; font-size: 0.78rem; color: var(--text-muted); }
.prob-track {
  flex: 1; height: 8px; background: var(--bg-panel2);
  border-radius: 4px; overflow: hidden;
}
.prob-fill  { height: 100%; background: var(--color-l1); border-radius: 4px; transition: width 0.4s; }
.prob-val   { width: 40px; text-align: right; font-size: 0.78rem; color: var(--text-muted); }

/* ── 告警日志区 ── */
.alert-empty { color: var(--text-muted); font-size: 0.85rem; padding: 0.5rem 0; }
.alert-list  { list-style: none; display: flex; flex-direction: column; gap: 6px; max-height: 320px; overflow-y: auto; }
.alert-item  {
  display: flex; align-items: center; gap: 8px;
  padding: 6px 8px; border-radius: 4px;
  background: var(--bg-panel2); font-size: 0.8rem;
}
.alert-first { background: var(--color-alarm-bg); border-left: 3px solid var(--color-l3); }
.alert-time  { color: var(--text-muted); white-space: nowrap; }
.alert-level { font-weight: 700; }
.level-l3    { color: var(--color-l3); }
.level-l4    { color: var(--color-l4); }
.alert-name  { color: var(--text-main); }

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
  padding: 5px 16px; border-radius: 4px; border: 1px solid var(--border);
  background: transparent; color: var(--text-muted);
  cursor: pointer; font-size: 0.82rem; transition: all 0.2s;
}
.scenario-btn:hover  { border-color: var(--color-l1); color: var(--color-l1); }
.scenario-btn.active { background: var(--color-l1); color: #0f172a; border-color: var(--color-l1); font-weight: 600; }

/* ── 趋势图占位 ── */
.panel-trend { margin: 0.75rem; margin-top: 0; }
.trend-placeholder {
  height: 120px; display: flex; align-items: center; justify-content: center;
  color: var(--text-muted); font-size: 0.85rem;
  border: 1px dashed var(--border); border-radius: 4px;
}
</style>
