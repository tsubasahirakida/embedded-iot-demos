const WIDTH = 600
const HEIGHT = 200
const MIN = 24
const MAX = 32

const x = (index: number) => 40 + (index * (WIDTH - 50)) / 59
const y = (temp: number) => 10 + ((MAX - temp) * (HEIGHT - 30)) / (MAX - MIN)

export function drawChart(svg: SVGSVGElement, temps: number[], threshold?: number) {
  const grid = [24, 26, 28, 30, 32]
    .map(
      (t) =>
        `<line class="grid" x1="40" x2="${WIDTH - 10}" y1="${y(t)}" y2="${y(t)}" />` +
        `<text x="34" y="${y(t) + 4}" text-anchor="end">${t}</text>`,
    )
    .join('')
  const limit =
    threshold === undefined
      ? ''
      : `<line class="limit" x1="40" x2="${WIDTH - 10}" y1="${y(threshold)}" y2="${y(threshold)}" />`
  const points = temps.map((t, i) => `${x(i)},${y(t)}`).join(' ')
  svg.innerHTML = `${grid}${limit}<polyline class="temp" points="${points}" />`
}
