<template>
  <section class="panel video-panel" :class="{ alarming: store.alarm }">
    <div class="panel-title">
      摄像头画面
      <span class="fps-tag">2 fps</span>
    </div>

    <div class="video-wrap">
      <img v-if="store.frameB64"
           :src="`data:image/jpeg;base64,${store.frameB64}`"
           class="video-frame" alt="实时帧" />
      <div v-else class="video-empty">
        <span class="empty-icon">⬛</span>
        <span>等待画面...</span>
      </div>

      <!-- 左上角等级角标 -->
      <div v-if="store.connected" class="level-badge"
           :style="{ background: store.color }">
        {{ store.levelCode }}
      </div>
    </div>
  </section>
</template>

<script setup>
import { useDetectionStore } from '@/stores/detection'
const store = useDetectionStore()
</script>

<style scoped>
.video-panel {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.875rem;
  transition: border 0.3s, box-shadow 0.3s;
}
.video-panel.alarming {
  border-color: var(--color-l3);
  box-shadow: 0 0 18px rgba(239, 68, 68, 0.2);
}
.panel-title {
  font-size: 0.78rem; font-weight: 600; letter-spacing: 0.04em;
  color: var(--text-muted); text-transform: uppercase;
  margin-bottom: 0.65rem; padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 0.5rem;
}
.fps-tag {
  font-size: 0.7rem; padding: 1px 6px;
  border: 1px solid var(--border); border-radius: 3px;
  color: var(--text-muted);
}
.video-wrap {
  position: relative;
  background: #070e1a;
  border-radius: 4px;
  min-height: 270px;
  display: flex; align-items: center; justify-content: center;
  overflow: hidden;
}
.video-frame {
  width: 100%; height: auto; display: block;
}
.video-empty {
  display: flex; flex-direction: column; align-items: center; gap: 0.5rem;
  color: var(--text-muted); font-size: 0.85rem;
}
.empty-icon { font-size: 2rem; opacity: 0.3; }
.level-badge {
  position: absolute; top: 8px; left: 8px;
  padding: 3px 10px; border-radius: 4px;
  font-size: 0.85rem; font-weight: 700; color: #fff;
  letter-spacing: 0.05em;
}
</style>
