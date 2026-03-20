<template>
  <section class="panel alert-panel">
    <div class="panel-title">
      告警日志
      <span v-if="store.alarmLog.length" class="badge">{{ store.alarmLog.length }}</span>
    </div>

    <div v-if="store.alarmLog.length === 0" class="alert-empty">
      <span class="empty-icon">✓</span>
      <span>当前无告警</span>
    </div>

    <ul v-else class="alert-list">
      <li v-for="(item, i) in store.alarmLog" :key="i"
          class="alert-item" :class="{ 'alert-latest': i === 0 }">
        <span class="alert-dot" :class="`dot-${item.level.toLowerCase()}`"></span>
        <div class="alert-body">
          <div class="alert-top">
            <span class="alert-level" :style="{ color: levelColor(item.level) }">
              {{ item.level }}
            </span>
            <span class="alert-name">{{ item.name }}</span>
            <span class="alert-conf">{{ item.conf }}%</span>
          </div>
          <div class="alert-time">{{ item.time }}</div>
        </div>
      </li>
    </ul>
  </section>
</template>

<script setup>
import { useDetectionStore } from '@/stores/detection'
const store = useDetectionStore()

const LEVEL_COLORS = {
  L1: '#22c55e', L2: '#f59e0b', L3: '#ef4444', L4: '#dc2626',
}
function levelColor(level) {
  return LEVEL_COLORS[level] ?? '#6b7280'
}
</script>

<style scoped>
.alert-panel {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.875rem;
  display: flex; flex-direction: column;
}
.panel-title {
  font-size: 0.78rem; font-weight: 600; letter-spacing: 0.04em;
  color: var(--text-muted); text-transform: uppercase;
  margin-bottom: 0.65rem; padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 0.5rem;
}
.badge {
  background: var(--color-l3); color: #fff;
  font-size: 0.68rem; font-weight: 700;
  padding: 1px 6px; border-radius: 999px;
  line-height: 1.5;
}
.alert-empty {
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; gap: 0.4rem;
  flex: 1; color: var(--text-muted); font-size: 0.85rem;
  padding: 1.5rem 0;
}
.empty-icon { font-size: 1.4rem; color: var(--color-l1); }

.alert-list {
  list-style: none;
  display: flex; flex-direction: column; gap: 6px;
  max-height: 300px; overflow-y: auto;
  padding-right: 2px;
}
.alert-list::-webkit-scrollbar { width: 4px; }
.alert-list::-webkit-scrollbar-track { background: transparent; }
.alert-list::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }

.alert-item {
  display: flex; align-items: flex-start; gap: 8px;
  padding: 7px 9px; border-radius: 5px;
  background: var(--bg-panel2);
  border-left: 3px solid transparent;
}
.alert-latest {
  background: var(--color-alarm-bg);
  border-left-color: var(--color-l3);
}
.alert-dot {
  width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; margin-top: 4px;
}
.dot-l3 { background: var(--color-l3); box-shadow: 0 0 6px var(--color-l3); }
.dot-l4 { background: var(--color-l4); box-shadow: 0 0 6px var(--color-l4); }

.alert-body { flex: 1; min-width: 0; }
.alert-top  { display: flex; align-items: center; gap: 6px; margin-bottom: 2px; }
.alert-level { font-weight: 700; font-size: 0.82rem; }
.alert-name  { font-size: 0.82rem; color: var(--text-main); }
.alert-conf  { margin-left: auto; font-size: 0.76rem; color: var(--text-muted); }
.alert-time  { font-size: 0.72rem; color: var(--text-muted); }
</style>
