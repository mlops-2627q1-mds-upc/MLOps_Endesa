// Add the required draft marker to a copy. Keep the clean audience export intact.
import { readFile, writeFile } from 'node:fs/promises'
import { resolve } from 'node:path'
import { PDFDocument, StandardFonts, rgb } from 'pdf-lib'

const [, , source, target] = process.argv
if (!target || resolve(source) === resolve(target)) {
  throw Error('Use node scripts/draft.mjs input.pdf separate-draft.pdf')
}
const doc = await PDFDocument.load(await readFile(source), { updateMetadata: false })
const font = await doc.embedFont(StandardFonts.HelveticaBold)
const cover = doc.getPage(0)
cover.drawText('DRAFT', {
  x: 49, y: cover.getHeight() - 58, font, size: 20, color: rgb(1, .79, .53),
})
await writeFile(target, await doc.save())
