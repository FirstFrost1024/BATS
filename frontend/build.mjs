import { build } from "vite";
import vue from "@vitejs/plugin-vue";
import { loadProjectEnv } from "./load-env.mjs";

loadProjectEnv();

await build({
  configFile: false,
  envPrefix: "VITE_",
  plugins: [vue()],
  build: {
    outDir: "dist"
  }
});

