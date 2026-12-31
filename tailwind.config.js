/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: [
    "./templates/**/*.html",
    "./core/**/*.py",
    "./static/js/**/*.js",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: [
          "Inter",
          "-apple-system",
          "BlinkMacSystemFont",
          '"Segoe UI"',
          "Roboto",
          '"Helvetica Neue"',
          "Arial",
          '"Noto Sans"',
          "sans-serif",
        ],
      },
      colors: {
        brand: {
          DEFAULT: "#1E3A5F",
          hover: "#162B47",
          active: "#102138",
          light: "#2A5082",
          muted: "#E8EEF5",
          darkText: "#93B4DC",
        },
        canvas: {
          light: "#FFFFFF",
          subtle: "#F8FAFC",
          dark: "#0B1120",
          darkSurface: "#111827",
          darkElevated: "#151E2E",
        },
        line: {
          light: "#E2E8F0",
          dark: "#1E293B",
        },
      },
      maxWidth: {
        site: "1200px",
      },
    },
  },
  plugins: [],
};
