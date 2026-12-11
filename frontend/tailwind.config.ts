import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx,mdx}", "./components/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        "navy-900": "var(--navy-900)",
        "navy-800": "var(--navy-800)",
        "navy-700": "var(--navy-700)",
        ink: "var(--ink)",
        muted: "var(--muted)",
        blue: "var(--blue)",
        "blue-ico": "var(--blue-ico)",
        "blue-soft": "var(--blue-soft)",
        orange: "var(--orange)",
        "orange-2": "var(--orange-2)",
        "orange-title": "var(--orange-title)",
        page: "var(--page)",
        line: "var(--line)",
      },
      maxWidth: {
        wrap: "var(--wrap)",
        prose: "68ch",
      },
      spacing: {
        gutter: "var(--gutter)",
      },
      borderRadius: {
        card: "var(--radius)",
      },
      boxShadow: {
        card: "var(--card-shadow)",
      },
    },
  },
  plugins: [],
};

export default config;
