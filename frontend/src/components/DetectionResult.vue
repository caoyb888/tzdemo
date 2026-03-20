<template>
  <section class="panel result-panel" :class="{ alarming: store.alarm }">
    <div class="panel-title">识别结果</div>

    <!-- 等级大字 -->
    <div class="level-code" :style="{ color: store.color }">
      {{ store.levelCode }}
    </div>
    <div class="level-name">{{ store.levelName }}</div>
    <div class="confidence">置信度 {{ store.confidence }}%</div>

    <!-- 置信度进度条 -->
    <div class="conf-bar-wrap">
      <div class="conf-bar" :style="{ width: store.confidence + '%', background: store.color }"></div>
    </div>

    <!-- 告警状态标签 -->
    <div class="alarm-tag" :class="store.alarm ? 'alarm-on' : 'alarm-off'">
      {{ store.alarm ? '⚠ 告警中' : '✓ 正常' }}
    </div>

    <div class="divider"></div>

    <!-- 各等级概率条 -->
    <div class="prob-title">各等级概率</div>
    <div class="prob-bars">
      <div v-for="item in probItems" :key="item.key" class="prob-row">
        <span class="prob-label">{{ item.key }}</span>
        <div class="prob-track">
          <div class="prob-fill"
               :style="{ width: (item.val * 100).toFixed(1) + '%', background: item.color }">
          </div>
        </div>
        <span class="prob-val">{{ (item.val * 100).toFixed(1) }}%</span>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { useDetectionStore } from '@/stores/detection'

const store = useDetectionStore()

const LEVEL_COLORS = {
  L1: '#22c55e',
  L2: '#f59e0b',
  L3: '#ef4444',
  L4: '#dc2626',
}

const probItems = computed(() =>
  Object.entries(store.probs).map(([key, val]) => ({
    key,
    val,
    color: LEVEL_COLORS[key] ?? '#6b7280',
  }))
)
</script>

<style scoped>
.result-panel {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.875rem;
  transition: border 0.3s, box-shadow 0.3s;
  display: flex; flex-direction: column;
}
.result-panel.alarming {
  border-color: var(--color-l3);
  box-shadow: 0 0 16px rgba(239, 68, 68, 0.25);
}
.panel-title {
  font-size: 0.78rem; font-weight: 600; letter-spacing: 0.04em;
  color: var(--text-muted); text-transform: uppercase;
  margin-bottom: 0.65rem; padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
}
.level-code {
  font-size: 3.2rem; font-weight: 800;
  text-align: center; line-height: 1.1;
  margin: 0.4rem 0 0.15rem;
  transition: color 0.4s;
}
.level-name  { text-align: center; font-size: 1.05rem; margin-bottom: 0.2rem; }
.confidence  { text-align: center; color: var(--text-muted); font-size: 0.82rem; margin-bottom: 0.5rem; }

.conf-bar-wrap {
  height: 5px; background: var(--bg-panel2);
  border-radius: 3px; overflow: hidden; margin-bottom: 0.6rem;
}
.conf-bar { height: 100%; border-radius: 3px; transition: width 0.4s, background 0.4s; }

.alarm-tag {
  text-align: center; font-size: 0.8rem; font-weight: 600;
  padding: 4px 0; border-radius: 4px; margin-bottom: 0.6rem;
}
.alarm-on  { background: var(--color-alarm-bg); color: var(--color-l3); border: 1px solid var(--color-l3); }
.alarm-off { background: rgba(34,197,94,0.08); color: var(--color-l1); border: 1px solid rgba(34,197,94,0.3); }

.divider { border-top: 1px solid var(--border); margin: 0.4rem 0 0.65rem; }

.prob-title { font-size: 0.72rem; color: var(--text-muted); margin-bottom: 0.4rem; }
.prob-bars  { display: flex; flex-direction: column; gap: 7px; }
.prob-row   { display: flex; align-items: center; gap: 8px; }
.prob-label { width: 22px; font-size: 0.78rem; color: var(--text-muted); }
.prob-track {
  flex: 1; height: 8px; background: var(--bg-panel2);
  border-radius: 4px; overflow: hidden;
}
.prob-fill  { height: 100%; border-radius: 4px; transition: width 0.4s; }
.prob-val   { width: 42px; text-align: right; font-size: 0.76rem; color: var(--text-muted); }
</style>
