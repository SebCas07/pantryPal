import { defineConfig } from "vite";
// AI-assisted: Vite proxy configuration was corrected with Copilot; see ../docs/AI_USAGE.md.
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { "/api": "http://127.0.0.1:5000" },
  },
});
