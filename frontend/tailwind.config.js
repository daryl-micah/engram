/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: "#0f1117",
          alt: "#1a1d27",
          border: "#2a2d3a",
        },
        accent: {
          DEFAULT: "#6c63ff",
          hover: "#5a52e0",
        },
      },
    },
  },
  plugins: [],
}
