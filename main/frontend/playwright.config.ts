import { defineConfig } from '@playwright/test';

const baseURL = 'http://127.0.0.1:4179';

export default defineConfig({
  testDir: './e2e',
  outputDir: './node_modules/.tmp/playwright',
  use: { baseURL, channel: process.env.PLAYWRIGHT_CHANNEL },
  webServer: {
    command: 'npx --no-install vite --host 127.0.0.1 --port 4179 --strictPort',
    url: baseURL,
  },
});
