<template>
  <section class="panel trend-panel">
    <div class="panel-title">
      历史趋势
      <span class="trend-count">最近 {{ store.trendData.length }} 条</span>
    </div>
    <div ref="chartEl" class="chart-wrap"></div>
  </section>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { useDetectionStore } from '@/stores/detection'

const store   = useDetectionStore()
const chartEl = ref(null)
let chart     = null

// ── ECharts 配置 ────────────────────────────────────────────────
const LEVEL_COLORS = ['#22c55e', '#f59e0b', '#ef4444', '#dc2626']

function buildOption(trendData) {
  const times  = trendData.map(d => d.time)
  const levels = trendData.map(d => d.level)
  const confs  = trendData.map(d => d.conf)

  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#1e293b',
      borderColor: '#334155',
      textStyle: { color: '#e2e8f0', fontSize: 12 },
      formatter(params) {
        const p0 = params[0], p1 = params[1]
        const levelNames = ['', 'L1 正常', 'L2 偏弱', 'L3 欠点火', 'L4 偏点火']
        return `${p0.axisValue}<br/>
          <span style="color:${LEVEL_COLORS[p0.data-1]}">● ${levelNames[p0.data]}</span><br/>
          <span style="color:#94a3b8">置信度: ${p1?.data ?? '--'}%</span>`
      },
    },
    legend: {
      data: ['点火等级', '置信度'],
      textStyle: { color: '#94a3b8', fontSize: 11 },
      right: 10, top: 4,
    },
    grid: { left: 48, right: 16, top: 36, bottom: 40 },
    xAxis: {
      type: 'category',
      data: times,
      axisLine:  { lineStyle: { color: '#334155' } },
      axisTick:  { show: false },
      axisLabel: { color: '#64748b', fontSize: 11, interval: 'auto' },
    },
    yAxis: [
      {
        name: '等级',
        type: 'value', min: 0, max: 5,
        interval: 1,
        axisLine:  { show: false },
        axisTick:  { show: false },
        splitLine: { lineStyle: { color: '#1e293b' } },
        axisLabel: {
          color: '#64748b', fontSize: 11,
          formatter: v => ['', 'L1', 'L2', 'L3', 'L4', ''][v] ?? '',
        },
      },
      {
        name: '置信度%',
        type: 'value', min: 0, max: 100,
        axisLine:  { show: false },
        axisTick:  { show: false },
        splitLine: { show: false },
        axisLabel: { color: '#64748b', fontSize: 11, formatter: v => v + '%' },
      },
    ],
    series: [
      {
        name: '点火等级',
        type: 'line',
        data: levels,
        yAxisIndex: 0,
        smooth: true,
        symbol: 'circle',
        symbolSize: 5,
        lineStyle: { width: 2, color: '#38bdf8' },
        itemStyle: {
          color(params) {
            return LEVEL_COLORS[params.data - 1] ?? '#38bdf8'
          },
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(56,189,248,0.25)' },
            { offset: 1, color: 'rgba(56,189,248,0.02)' },
          ]),
        },
      },
      {
        name: '置信度',
        type: 'line',
        data: confs,
        yAxisIndex: 1,
        smooth: true,
        symbol: 'none',
        lineStyle: { width: 1.5, color: '#64748b', type: 'dashed' },
        itemStyle: { color: '#64748b' },
      },
    ],
  }
}

// ── 生命周期 ────────────────────────────────────────────────────
onMounted(() => {
  chart = echarts.init(chartEl.value, null, { renderer: 'canvas' })
  chart.setOption(buildOption(store.trendData))

  window.addEventListener('resize', () => chart?.resize())
})

onUnmounted(() => {
  chart?.dispose()
  window.removeEventListener('resize', () => chart?.resize())
})

watch(
  () => store.trendData,
  () => {
    if (chart) chart.setOption(buildOption(store.trendData))
  },
  { deep: true },
)
</script>

<style scoped>
.trend-panel {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.875rem;
}
.panel-title {
  font-size: 0.78rem; font-weight: 600; letter-spacing: 0.04em;
  color: var(--text-muted); text-transform: uppercase;
  margin-bottom: 0.5rem; padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 0.5rem;
}
.trend-count {
  font-size: 0.7rem; padding: 1px 7px;
  border: 1px solid var(--border); border-radius: 3px;
  color: var(--text-muted);
}
.chart-wrap { height: 180px; width: 100%; }
</style>
