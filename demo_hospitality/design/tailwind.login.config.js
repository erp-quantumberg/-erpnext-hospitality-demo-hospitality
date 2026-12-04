module.exports = {
  important: "#demo-login",
  content: [
    "../www/demo-login.html",
    "../public/js/demo-login.js"
  ],
  theme: {
    extend: {
      colors: {
        "q-purple": "#453D89",
        "q-magenta": "#C8499A",
        "q-deep": "#301044",
        "q-ink": "#292132",
        "q-muted": "#75657D",
        "q-border": "#E7DDF0",
        "q-bg": "#F7F4F8",
        "q-purple-50": "#f3f1fa",
        "q-purple-100": "#e5e0f4",
        "q-purple-900": "#332b66"
      },
      fontFamily: {
        sans: ["-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "Helvetica", "Arial", "sans-serif"]
      }
    }
  }
};
