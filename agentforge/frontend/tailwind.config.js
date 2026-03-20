/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0e1726",
        mint: "#53f2b9",
        coral: "#ff6f61",
        cream: "#fff6e9"
      }
    }
  },
  plugins: []
};
