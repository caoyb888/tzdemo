// frontend/src/stores/detection.js
import { defineStore } from 'pinia'
import { ref, reactive } from 'vue'

// ---- 常量 ----
const HISTORY_LEN  = 60
const ALERT_LOG_MAX = 50

export const useDetectionStore = defineStore('detection', () => {
  const connected  = ref(false)
  const frameB64   = ref('')
  const levelCode  = ref('--')
  const levelName  = ref('等待中')
  const confidence = ref(0)
  const color      = ref('#6b7280')
  const alarm      = ref(false)
  const mode       = ref('mock')   // "mock" | "onnx"
  const probs      = reactive({ L1: 0, L2: 0, L3: 0, L4: 0 })
  const alarmLog   = ref([])
  const trendData  = ref([])

  function setConnected(v) {
    connected.value = v
  }

  function updateDetection(data) {
    frameB64.value   = data.frame
    levelCode.value  = data.level_code
    levelName.value  = data.level_name
    confidence.value = data.confidence
    color.value      = data.color
    alarm.value      = data.alarm
    mode.value       = data.mode
    Object.assign(probs, data.probs)

    // 趋势数据（保留最近 HISTORY_LEN 条）
    trendData.value.push({
      time:  new Date(data.timestamp * 1000).toLocaleTimeString(),
      level: ['L1', 'L2', 'L3', 'L4'].indexOf(data.level_code) + 1,
      conf:  data.confidence,
    })
    if (trendData.value.length > HISTORY_LEN) trendData.value.shift()

    // 告警日志（仅 alarm=true 时追加）
    if (data.alarm) {
      alarmLog.value.unshift({
        time:  new Date(data.timestamp * 1000).toLocaleTimeString(),
        level: data.level_code,
        name:  data.level_name,
        conf:  data.confidence,
      })
      if (alarmLog.value.length > ALERT_LOG_MAX) alarmLog.value.pop()
    }
  }

  return {
    connected, frameB64, levelCode, levelName,
    confidence, color, alarm, mode, probs,
    alarmLog, trendData,
    setConnected, updateDetection,
  }
})
