import mqtt from 'mqtt'
import { drawChart } from './chart'
import './style.css'

const BASE = 'devices/dev-001'

type Telemetry = { seq: number; temp_c: number; led: boolean }

const element = <T extends Element = HTMLElement>(selector: string) =>
  document.querySelector(selector) as unknown as T

const statusBadge = element('#status')
const now = element('#now')
const chart = element<SVGSVGElement>('#chart')
const history: number[] = []
let sentThreshold: number | undefined

const showStatus = (status: 'online' | 'offline' | 'unknown') => {
  const label = { online: 'オンライン', offline: 'オフライン', unknown: 'ブローカーに未接続' }
  statusBadge.textContent = label[status]
  statusBadge.className = `badge ${status}`
  now.classList.toggle('stale', status !== 'online') // 古い値だと分かるように薄くする
}

const showTelemetry = ({ temp_c, led }: Telemetry) => {
  element('#temp').textContent = temp_c.toFixed(1)
  element('#led').classList.toggle('on', led)
  element('#led-text').textContent = led ? '点灯' : '消灯'
  history.push(temp_c)
  if (history.length > 60) history.shift()
  drawChart(chart, history, sentThreshold)
}

// ブラウザは TCP を直接開けないので、WebSocket でブローカーにつなぐ
const client = mqtt.connect('ws://127.0.0.1:9001', { reconnectPeriod: 1000 })

client.on('connect', () => {
  client.subscribe(`${BASE}/status`, { qos: 1 }) // retain なので、すぐ今の状態が届く
  client.subscribe(`${BASE}/telemetry`)
})

client.on('close', () => showStatus('unknown'))

client.on('message', (topic, payload) => {
  if (topic === `${BASE}/status`) {
    showStatus(payload.toString() === 'online' ? 'online' : 'offline')
  } else {
    showTelemetry(JSON.parse(payload.toString()) as Telemetry)
  }
})

element<HTMLFormElement>('#threshold-form').addEventListener('submit', (event) => {
  event.preventDefault()
  const value = Number(element<HTMLInputElement>('#threshold').value)
  client.publish(`${BASE}/cmd`, JSON.stringify({ threshold_c: value }), { qos: 1 })
  sentThreshold = value
  // 送ったことしか分からない。機器が受け取ったかは、このフレームからは分からない
  element('#sent').textContent = `${value.toFixed(1)}℃ を送った`
  drawChart(chart, history, sentThreshold)
})
