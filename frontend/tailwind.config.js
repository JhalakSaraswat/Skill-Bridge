/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: { 900: "#0b1030", 800: "#121a45", 700: "#1b2560", 600: "#27337a" },
        brand: {
          50: "#f1f3ff", 100: "#e3e7ff", 200: "#c7cfff", 300: "#a0aeff",
          400: "#7a8bfb", 500: "#5b6cf0", 600: "#4a55e0", 700: "#3b43c0",
          800: "#303799", 900: "#262d78",
        },
        teal: {
          50: "#ecfdf8", 100: "#d1faee", 300: "#6fe3c3", 500: "#14b891",
          600: "#0e9a79", 700: "#0d7c63",
        },
      },
      fontFamily: { sans: ["Plus Jakarta Sans", "Inter", "system-ui", "sans-serif"] },
      boxShadow: {
        soft: "0 1px 2px rgba(16,24,64,.04), 0 8px 24px -12px rgba(16,24,64,.12)",
        lift: "0 2px 4px rgba(16,24,64,.05), 0 18px 40px -16px rgba(74,85,224,.28)",
      },
      borderRadius: { "2xl": "1.125rem" },
    },
  },
  plugins: [],
}
