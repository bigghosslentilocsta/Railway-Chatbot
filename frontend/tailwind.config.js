/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"] ,
  theme: {
    extend: {
      colors: {
        night: {
          50: "#E5E7FF",
          100: "#C7CBFF",
          200: "#9EA6FF",
          300: "#717EFA",
          400: "#4453F5",
          500: "#2B39DB",
          600: "#222EAE",
          700: "#1B2484",
          800: "#141B5B",
          900: "#0B0F2E",
        },
        owl: {
          500: "#00D1FF",
          600: "#00B5E2",
          700: "#0096BD",
        },
      },
      boxShadow: {
        glass: "0 8px 30px rgba(0,0,0,0.35)",
      },
      backdropBlur: {
        glass: "16px",
      },
    },
  },
  plugins: [],
};
