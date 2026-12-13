import { readFile, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { rolldown } from 'rolldown'

const output = process.argv[2] || 'Endesa-forecast-service.html'
// Slidev needs absolute routes inside the hash, even for a standalone file.
// Resolve the resulting root-relative asset references against the local build.
const directory = path.resolve('dist')
let html = await readFile(path.join(directory, 'index.html'), 'utf8')
const moduleTag = html.match(/<script [^>]*type="module"[^>]*src="([^"]+)"[^>]*><\/script>/)
if (!moduleTag) throw new Error('Slidev build has no entry module.')
const bundle = await rolldown({ input: path.join(directory, moduleTag[1]) })
const result = await bundle.generate({ format: 'es', codeSplitting: false, minify: true })
await bundle.close()
if (result.output.length !== 1) throw new Error('Slidev scripts did not form one offline entry.')
let code = result.output[0].code.replace(/<\/script/gi,'<\\/script')
// Slidev extracts Markdown images into the build even with Vite's inline limit.
for (const tag of html.matchAll(/<link [^>]*as="image"[^>]*href="([^"]+)"[^>]*>/g)) {
  const name = path.basename(tag[1])
  const mediaType = { '.png': 'image/png', '.webp': 'image/webp' }[path.extname(name)]
  if (!mediaType) throw new Error('Unsupported slide image: ' + name)
  const content = await readFile(path.join(directory, tag[1]))
  const data = 'data:' + mediaType + ';base64,' + content.toString('base64')
  code = code.replaceAll(tag[1], data).replaceAll(name, data)
  if (!code.includes(data)) throw new Error('Unresolved slide image: ' + name)
  html = html.replace(tag[0], '')
}
html = html.replace(moduleTag[0], () => '<script type="module">' + code + '</script>')
for (const tag of html.matchAll(/<link [^>]*rel="stylesheet"[^>]*href="([^"]+)"[^>]*>/g)) {
  const css = await readFile(path.join(directory, tag[1]), 'utf8')
  html = html.replace(tag[0], () => '<style>' + css + '</style>')
}
html = html.replace(/<link [^>]*rel="modulepreload"[^>]*>/g, '')
html = html.replace(/<link [^>]*rel="icon"[^>]*>/g, '<link rel="icon" href="data:,">')
await writeFile(output, html)
