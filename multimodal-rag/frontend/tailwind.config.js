/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          bg: '#0a0a0a',
          'bg-dark': '#000000',
          'bg-light': '#1a1a1a',
        },
        secondary: {
          bg: '#1a1a1a',
          'bg-hover': '#242424',
        },
        accent: {
          orange: '#ff6b35',
          'orange-dark': '#e85a2a',
          'orange-light': '#ff8555',
          'orange-glow': 'rgba(255, 107, 53, 0.3)',
        },
        text: {
          primary: '#ffffff',
          secondary: '#b0b0b0',
          tertiary: '#808080',
        },
        border: {
          DEFAULT: '#2a2a2a',
          light: '#3a3a3a',
          accent: '#ff6b35',
        },
        status: {
          success: '#00ff88',
          error: '#ff4444',
          warning: '#ffaa00',
          info: '#44aaff',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
        display: ['Outfit', 'sans-serif'],
      },
      boxShadow: {
        'orange-glow': '0 0 20px rgba(255, 107, 53, 0.3)',
        'orange-glow-lg': '0 0 40px rgba(255, 107, 53, 0.4)',
        'inner-glow': 'inset 0 0 20px rgba(255, 107, 53, 0.1)',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
        'slide-up': 'slide-up 0.3s ease-out',
        'fade-in': 'fade-in 0.2s ease-in',
      },
      keyframes: {
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(255, 107, 53, 0.2)' },
          '100%': { boxShadow: '0 0 20px rgba(255, 107, 53, 0.6)' },
        },
        'slide-up': {
          '0%': { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        'fade-in': {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'gradient-orange': 'linear-gradient(135deg, #ff6b35 0%, #e85a2a 100%)',
      },
    },
  },
  plugins: [],
}