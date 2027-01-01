export default {
  poweredByHeader: false,
  output: "standalone",
  experimental: { cpus: 2 },
  async rewrites() {
    return ["session", "dashboard", "sources", "campaigns", "schedules", "infrastructure"].map(
      (key) => ({
        source: "/api/v1/" + key + "/:path*",
        destination: "http://api:8000/api/v1/" + key + "/:path*",
      }),
    );
  },
};
