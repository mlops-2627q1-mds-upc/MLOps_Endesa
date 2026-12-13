// Open the portable deck without network access and exercise the planned presentation.
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'
import { chromium } from 'playwright-chromium'

const source = await readFile('slides.md', 'utf8')
const ranges = [...source.matchAll(/<!--\n(\d+:\d\d)–(\d+:\d\d) · /g)]
const seconds = stamp => {
  const [minutes, rest] = stamp.split(':').map(Number)
  return 60 * minutes + rest
}
let end = 0
for (const [, start, finish] of ranges) {
  assert.equal(seconds(start), end, 'A slide time is missing or overlaps the previous slide')
  end = seconds(finish)
  assert.ok(end > seconds(start))
}
assert.equal(ranges.length, 24)
assert.ok(end <= 15 * 60, 'The planned talk exceeds the course time limit')

const url = pathToFileURL(process.argv[2] || 'Endesa-forecast-service.html').href
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined })
try {
  const page = await browser.newPage({ offline: true, reducedMotion: 'reduce' })
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  page.on('requestfailed', r => errors.push(r.url().slice(0, 100)))
  page.setDefaultTimeout(8000)
  await page.goto(url + '#/1')
  for (let n = 1; n <= ranges.length; n++) {
    const slide = page.locator('#slide-content .slidev-page[data-slidev-no="' + n + '"] article')
    await slide.waitFor({ state: 'visible' })
    await page.evaluate(() => document.fonts.ready)
    await slide.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => img.decode())))
    const title = await slide.locator('h1').innerText()
    assert.ok(title.trim() && (await slide.locator('.milestone').innerText()).trim())
    if (n === 17) {
      const reading = slide.locator('.step-readout')
      await reading.filter({ hasText: 'Step 14' }).waitFor()
      await page.keyboard.press('ArrowRight')
      await reading.filter({ hasText: 'Step 26' }).waitFor()
    }
    if (n < ranges.length) await page.keyboard.press('ArrowRight')
  }
  assert.deepEqual(errors, [])
  console.log(ranges.length + ' slides verified offline, including both chart steps. Planned time ' + ranges.at(-1)[2] + '.')
} finally {
  await browser.close()
}
