/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        background: "var(--background)",
        foreground: "var(--text)",
        card: "var(--surface)",
        "card-foreground": "var(--text)",
        popover: "var(--surface)",
        "popover-foreground": "var(--text)",
        primary: "var(--primary)",
        "primary-foreground": "var(--on-primary)",
        "on-primary": "var(--on-primary)",
        secondary: "var(--border)",
        "secondary-foreground": "var(--text)",
        muted: "var(--border)",
        "muted-foreground": "var(--muted)",
        accent: "var(--border)",
        "accent-foreground": "var(--text)",
        border: "var(--border)",
        input: "var(--border)",
        ring: "var(--primary)",
        destructive: "#dc2626",
        "destructive-foreground": "#ffffff",
      },
      borderRadius: {
        lg: "var(--radius)",
        md: "calc(var(--radius) - 2px)",
        sm: "calc(var(--radius) - 4px)",
      },
      fontFamily: {
        sans: ["var(--font-sans)"],
        mono: ["var(--font-mono)"],
      },
      boxShadow: {
        sm: "var(--shadow)",
        lg: "var(--shadow-lg)",
      },
    },
  },
  plugins: [],
};
