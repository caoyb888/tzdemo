// frontend/src/utils/websocket.js
import { useDetectionStore } from '@/stores/detection'

let ws = null
let reconnectTimer = null

export function connectWS() {
  const store = useDetectionStore()
  const url   = `ws://${location.hostname}:8000/ws/detection`

  ws = new WebSocket(url)

  ws.onopen = () => {
    store.setConnected(true)
    if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null }
    console.log('[WS] 已连接')
  }

  ws.onmessage = (evt) => {
    store.updateDetection(JSON.parse(evt.data))
  }

  ws.onclose = () => {
    store.setConnected(false)
    console.warn('[WS] 断开，5s 后重连')
    reconnectTimer = setTimeout(connectWS, 5000)
  }

  ws.onerror = (err) => console.error('[WS] 错误:', err)
}

export async function switchScenario(scenario) {
  await fetch('/api/scenario', {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body:    JSON.stringify({ scenario }),
  })
}
