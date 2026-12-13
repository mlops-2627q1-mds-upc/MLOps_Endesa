import { readFile, writeFile } from 'node:fs/promises'
import { PDFDocument, PDFName, PDFDict } from 'pdf-lib'

// Chrome can export embedded Type 3 fonts with reversed vertical bounds.
// Include the empty space glyph at the origin and keep the drawing and advance unchanged.
const filename = process.argv[2] || 'Endesa-forecast-service.pdf'
const pdf = await PDFDocument.load(await readFile(filename), { updateMetadata: false })
const key = PDFName.of('FontBBox')
let updated = 0
for (const [, font] of pdf.context.enumerateIndirectObjects()) {
  if (!(font instanceof PDFDict) || font.get(PDFName.of('Subtype'))?.toString() !== '/Type3') continue
  const [x1, y1, x2, y2] = font.lookup(key).asArray().map(n => n.asNumber())
  if (x1 <= 0 && y1 <= 0 && x2 >= 0 && y2 >= 0) continue
  font.set(key, pdf.context.obj([
    Math.min(x1, x2, 0), Math.min(y1, y2, 0),
    Math.max(x1, x2, 0), Math.max(y1, y2, 0),
  ]))
  updated++
}
if (updated) await writeFile(filename, await pdf.save())
console.log('Adjusted embedded font bounds in', updated, 'font subsets.')
