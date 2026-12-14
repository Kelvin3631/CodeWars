/** @type {import('tailwindcss').Config} */
const v = (name) => `rgb(var(--${name}) / <alpha-value>)`

export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Surfaces & text switch automatically between dark (default) and light via CSS variables (see index.css)
        base: v('base'),          // page background        #111018
        sidebar: v('sidebar'),    // sidebar / header        #181526
        panel: v('panel'),        // cards / panels          #24183F
        inset: v('inset'),        // inputs, wells           (slightly deeper than panel)
        line: v('line'),          // borders                 #35264D
        ink: v('ink'),            // main text               #F8FAFC
        muted: v('muted'),        // secondary text          #A1A1AA
        terminal: '#0D0B14',      // console / code surfaces (always dark)
        brand: {
          DEFAULT: '#8B5CF6',     // primary accent
          dark: '#7C3AED',
          soft: '#A78BFA',        // highlight
          neon: '#C084FC',        // secondary accent
          ink: v('brand-ink'),    // accent used as text (readable on both themes)
        },
        success: '#22C55E',
        danger: '#EF4444',
      },
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'Consolas', 'monospace'],
      },
      boxShadow: {
        glow: '0 0 0 1px rgb(139 92 246 / 0.45), 0 0 24px -4px rgb(139 92 246 / 0.35)',
        'glow-sm': '0 0 16px -4px rgb(139 92 246 / 0.45)',
      },
    },
  },
  plugins: [],
}
