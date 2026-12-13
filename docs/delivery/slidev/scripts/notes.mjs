import { readFile } from 'node:fs/promises'
import { chromium } from 'playwright-chromium'

const source = await readFile('slides.md', 'utf8')
const titles = [...source.matchAll(/^title: (.+)$/gm)].map(match => match[1])
const notes = [...source.matchAll(/<!--\n([\s\S]*?)\n-->/g)].map(([, note], i) => {
  const [head, body, ...links] = note.split('\n\n')
  const [time, cue] = head.split(' · ')
  if (!time.includes('–') || !body || !cue) throw Error('Missing notes on slide ' + (i + 1))
  const [start, end] = time.split('–')
  return { title: titles[i], start, end, cue, body, links }
})
if (notes.length !== titles.length || notes.length !== 24) throw Error('Update the handovers for the new sequence.')
const duration = notes.at(-1).end
const url = source.match(/https:\/\/github\.com\/[^/]+\/[^/]+\/blob\/[0-9a-f]{40}\//)?.[0]
if (!url) throw Error('Missing project evidence links')
const escape = s => s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const markup = s => escape(s).replace(/\[([^\]]+)\]\((https:\/\/[^)]+)\)/g, '<a href="$2">$1</a>')
const page = (name, body) => `<main><header><span>MLOps Endesa</span><span>${name} · ${duration} / 15:00</span></header>${body}</main>`
const pages = []
for (let i=0; i<notes.length; i+=2) {
  const parts = notes.slice(i,i+2).map((s, j) => `
    <section>
      <div class="meta">Slide ${i+j+1} · ${s.start}–${s.end}</div>
      <h2>${escape(s.title)}</h2>
      <p class="cue">${markup(s.cue)}</p>
      <p>${markup(s.body)}</p>
      ${s.links.map(l => '<p class="ref">'+markup(l)+'</p>').join('')}
    </section>`)
  pages.push(page('Presenter notes', parts.join('')))
}

const groups = [
  [1,5, 'Demand, model choice and API design'],
  [6,9, 'Requests and Virtech benchmark'],
  [10,13, 'Packaging, release and rollback'],
  [14,18, 'Grafana, outages and delayed readings'],
  [19,24, 'Forecast quality, drift and requirements']
]
const handovers = groups.map(([a,b,label]) => `<tr>
  <td>${notes[a-1].start}–${notes[b-1].end}</td><td>Slides ${a}–${b}</td><td>${label}</td>
</tr>`)
pages.push(page('Rehearsal', `
  <article>
    <h2>Running order</h2>
    <p>Leave 1 minute 10 seconds for handovers and pauses.</p>
    <table>${handovers.join('')}</table>
    <p class="demo"><b>Slide 17</b> opens at step 14. Advance once to show step 26 and again to continue. The PDF shows step 14 on slide 16 and step 26 on slide 17.</p>
    <h2>Questions to rehearse</h2>
    <h3>Why keep the replay outside FastAPI?</h3>
    <p>A request includes all 512 readings. The replay needs a clock, stored forecasts and delayed readings. A separate client does that work, leaving a single model in memory on a one-CPU VM.</p>
    <h3>Why did we see both 64 seconds and 110 seconds?</h3>
    <p>The local Prometheus rule fired after 64 seconds. In the separate Virtech outage, a test webhook received the alert after 110 seconds and later received its resolution. The team’s own channel still needs a delivery test.</p>
    <h3>Did we test the published release?</h3>
    <p>Yes. Both private builds ran on Virtech. The controller restored the second one and the checks passed 31 seconds after the failure. Another teammate pulled RC2 and verified its digest. <a href="https://github.com/mlops-2627q1-mds-upc/MLOps_Endesa/blob/d9fa80c26a607953c7762bec6b61f136767d83ef/docs/evidence/virtech-release-2026-12-12.md#upgrade-and-controlled-failure">VM record</a></p>
    <h3>Should we retrain when the detector fires?</h3>
    <p>Check the data feed, then compare errors and interval coverage in that state and window. The separate <a href="${url}docs/drift.md">drift experiment</a> needed 56–112 nominal days to detect deliberate changes. The outage alert works on a much shorter timescale.</p>
    <h3>Which decisions did people make with AI support?</h3>
    <p>Dídac chose the service boundary and one-model lifecycle. Codex compared alternatives, implemented the API factory and schemas, and ran tests. <a href="${url}docs/edn/0014-serving-architecture.md">EDN-014</a> and <a href="${url}docs/edn/0015-api-model-lifecycle.md">EDN-015</a> explain the reasoning. Codex also helped build this talk and verify its figures.</p>
  </article>`))

const css = `
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;color:#141a36;font:12pt/1.45 Helvetica,Arial,sans-serif}
main{break-after:page;padding:13mm 17mm 10mm}
main:last-of-type{break-after:auto}
header{font-weight:bold;font-size:10pt;color:#414970;display:flex;justify-content:space-between;border-bottom:1px solid #bec6db;padding-bottom:4mm;margin-bottom:7mm}
.meta{font-weight:700;color:#6842bd;font-size:11pt}
section{margin-bottom:7mm}
section+section{padding-top:6mm;border-top:1px solid #c8cde0}
h2{font-size:21pt;line-height:1.04;letter-spacing:-.7pt;margin:2.5mm 0}
p{margin:2mm 0}
.cue{color:#19647c;font-weight:650;font-size:11pt}
.ref{font-size:10pt;color:#3e4560;line-height:1.35}
a{color:#4f3992}
article{font-size:11pt;line-height:1.32}
h3{font-size:12pt;margin:3.3mm 0 0;color:#105c70}
article p{margin:1mm 0}
table{width:100%;margin:3mm 0;border-collapse:collapse;font-size:11pt}
td{padding:1.1mm 0;border-bottom:1px solid #d5d9ef}
td:first-child{width:23%;color:#6741b6;font-weight:bold}
td:nth-child(2){width:23%}
.demo{background:#ebeaff;border-radius:8px;padding:2.5mm 3mm;color:#2d265e;margin:3mm 0 5mm}
`
const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined})
try {
  const tab = await browser.newPage()
  await tab.setContent('<!doctype html><meta charset="utf-8"><title>Presenter notes | Electricity demand forecasts</title><style>'+css+'</style>'+pages.join(''))
  await tab.emulateMedia({media:'print'})
  const overflow = await tab.evaluate(() => {
    document.body.style.width='210mm'
    return [...document.querySelectorAll('main')].flatMap((node,i) =>
      node.getBoundingClientRect().height>296*96/25.4 ? [i+1] : [])
  })
  if (overflow.length) throw Error('Notes exceed one sheet on pages '+overflow.join(', '))
  await tab.pdf({path:process.argv[2] || 'Presenter-notes.pdf',printBackground:true,preferCSSPageSize:true})
} finally {
  await browser.close()
}
