/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: ['./static/index.html'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Outfit', 'sans-serif'],
        tarot: ['Cinzel', 'serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      colors: {
        cosmic: {
          950: '#070814',
          900: '#0c0e21',
          850: '#11142e',
          800: '#171b3d',
          700: '#232959',
        },
        tarotGold: '#f6c445',
        tarotSun: '#fbbf24',
        tarotMoon: '#818cf8',
        tarotStar: '#38bdf8',
        tarotRose: '#f43f5e',
        tarotEmerald: '#10b981',
        tarotPurple: '#a855f7',
      },
    },
  },
  plugins: [],
};
