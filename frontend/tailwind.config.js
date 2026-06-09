/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50:  '#f0f4ff',
          100: '#dce6ff',
          400: '#6b8fff',
          500: '#4f6ef7',
          600: '#3b55e0',
          700: '#2e42c4',
          900: '#1a2575',
        },
      },
    },
  },
  plugins: [],
}
