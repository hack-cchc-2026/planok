import type { Config } from "tailwindcss";

const token = (name: string) => `rgb(var(--${name}) / <alpha-value>)`;

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter Variable", "system-ui", "-apple-system", "sans-serif"],
      },
      colors: {
        canvas: token("canvas"),
        surface: token("surface"),
        panel: token("panel"),
        elevated: token("elevated"),
        line: token("line"),
        hover: token("hover"),
        content: {
          strong: token("content-strong"),
          DEFAULT: token("content"),
          muted: token("content-muted"),
          faint: token("content-faint"),
        },
        accent: {
          DEFAULT: token("accent"),
          strong: token("accent-strong"),
          fg: token("on-accent"),
        },
        brand: {
          50: "#fff4ec",
          100: "#ffe5d2",
          200: "#fec8a3",
          300: "#fca46b",
          400: "#f8853f",
          500: "#f26b1d",
          600: "#c2410c",
          700: "#9a3412",
          800: "#7c2d12",
          900: "#431407",
        },
        space: {
          950: "#070b16",
          900: "#0a0f1e",
          800: "#0d1426",
          700: "#111a33",
          600: "#16223f",
        },
        frost: {
          50: "#f4f7ff",
          100: "#e6ecfb",
          200: "#c7d3ee",
          300: "#9fb0d6",
          400: "#7286b0",
        },
        ink: {
          50: "#f6f7f9",
          100: "#eceef2",
          200: "#dde1e8",
          300: "#c3cad6",
          400: "#8b95a7",
          500: "#5f6980",
          600: "#454e63",
          700: "#333b4d",
          800: "#212736",
          900: "#141824",
        },
      },
      boxShadow: {
        card: "0 1px 2px rgba(15, 23, 42, 0.04), 0 8px 24px -12px rgba(30, 58, 138, 0.14)",
        raised:
          "0 1px 2px rgba(15, 23, 42, 0.06), 0 16px 40px -16px rgba(30, 58, 138, 0.28)",
        button: "0 1px 2px rgba(15, 23, 42, 0.08)",
        "button-brand": "0 2px 8px -2px rgba(194, 65, 12, 0.45)",
        menu: "0 1px 0 0 rgba(255, 255, 255, 0.05) inset, 0 16px 40px -12px rgba(3, 6, 14, 0.55), 0 4px 12px -6px rgba(3, 6, 14, 0.4)",
      },
      backgroundImage: {
        "workspace-canvas":
          "radial-gradient(90% 60% at 50% -10%, rgb(var(--accent) / 0.07) 0%, rgb(var(--accent) / 0) 60%)",
        "space-canvas":
          "radial-gradient(130% 90% at 50% -10%, rgba(242, 107, 29, 0.20) 0%, rgba(242, 107, 29, 0) 55%), radial-gradient(80% 60% at 82% 108%, rgba(30, 58, 138, 0.28) 0%, rgba(30, 58, 138, 0) 60%), linear-gradient(180deg, #0a0f1e 0%, #070b16 100%)",
      },
      keyframes: {
        "rise-in": {
          "0%": { opacity: "0.5", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "pulse-ring": {
          "0%": { transform: "scale(0.9)", opacity: "0.55" },
          "100%": { transform: "scale(1.9)", opacity: "0" },
        },
        shimmer: {
          "100%": { transform: "translateX(100%)" },
        },
      },
      animation: {
        "rise-in": "rise-in 0.45s cubic-bezier(0.16, 1, 0.3, 1) both",
        "pulse-ring": "pulse-ring 1.8s cubic-bezier(0.16, 1, 0.3, 1) infinite",
        shimmer: "shimmer 1.6s infinite",
      },
    },
  },
  plugins: [],
};

export default config;
