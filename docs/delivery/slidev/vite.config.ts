export default {
  build: {
    assetsInlineLimit: 600_000,
    cssCodeSplit: false,
    modulePreload: false,
  },
  server: { host: '127.0.0.1' },
  plugins: [{
    name: 'slidev-code-style-compatibility',
    enforce: 'pre' as const,
    transform(code: string, id: string) {
      if (!id.split('?')[0].endsWith('/@slidev/client/styles/code.css')) return
      // Compatibility for the pinned Slidev/UnoCSS combination, not a design rule.
      return {
        code: code
          .replace('--uno: w-4 mr-6 text-gray-400 dark-text-gray-600;', 'width: 1rem; margin-right: 1.5rem; color: #9ca3af;')
          .replace('--uno: font-light py-0.5 px-1.5;', 'font-weight: 300; padding: 0.125rem 0.375rem;'),
        map: null,
      }
    },
  }],
}
