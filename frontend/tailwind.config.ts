import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: {
          50: "#e8edf4",
          100: "#c5d1e3",
          200: "#9eb3d0",
          300: "#7795bd",
          400: "#5a7faf",
          500: "#3d69a1",
          600: "#2e5485",
          700: "#1e3a5f",
          800: "#162c49",
          900: "#0e1e33",
        },
        secondary: {
          50: "#faf6eb",
          100: "#f2e9c8",
          200: "#e8d9a2",
          300: "#dec97c",
          400: "#d4b960",
          500: "#c5a54e",
          600: "#b0913d",
          700: "#8c7330",
          800: "#685524",
          900: "#443817",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      animation: {
        "fade-in-up": "fade-in-up 0.5s ease-out forwards",
      },
    },
  },
  plugins: [],
};

export default config;
