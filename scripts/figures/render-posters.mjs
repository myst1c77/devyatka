// Optional art build: make 512 × 640 transparent posters from the finished GLBs.
// Requires Playwright with Chromium. Set CHROMIUM_PATH to use a system Chromium.
import { chromium } from 'playwright';
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = fileURLToPath(new URL('../../', import.meta.url));
const roster = JSON.parse(await readFile(path.join(root, 'src/data/roster.json'), 'utf8'));
const selected = process.argv.slice(2);
const ids = selected.length ? selected : roster.map(player => player.id);
if (ids.some(id => !roster.some(player => player.id === id))) {
  throw new Error('Unknown player ID');
}
const html = `<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<style>*{margin:0}model-viewer{width:512px;height:640px;--poster-color:transparent;--progress-bar-height:0}</style>
<script type="module" src="/vendor/model-viewer-4.2.0.min.js"></script>
<model-viewer camera-controls camera-orbit="15deg 80deg auto" interaction-prompt="none"
  exposure="0.86" shadow-intensity=".35" field-of-view="27deg"></model-viewer>`;

const server = createServer(async (request, response) => {
  try {
    if (request.url === '/') {
      response.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(html);
      return;
    }
    const pathname = new URL(request.url, 'http://localhost').pathname;
    if (pathname === '/vendor/model-viewer-4.2.0.min.js' || /^\/models\/[a-z0-9-]+\.glb$/.test(pathname)) {
      const bytes = await readFile(path.join(root, 'public', pathname.slice(1)));
      response.writeHead(200, { 'content-type': pathname.endsWith('.js') ? 'text/javascript' : 'model/gltf-binary' }).end(bytes);
      return;
    }
    response.writeHead(404).end();
  } catch {
    response.writeHead(404).end();
  }
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
let browser;
try {
  browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH,
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  const page = await browser.newPage({ viewport: { width: 512, height: 640 } });
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  await page.evaluate(() => customElements.whenDefined('model-viewer'));
  await mkdir(path.join(root, 'public/figures'), { recursive: true });
  for (const id of ids) {
    const data = await page.evaluate(async playerId => {
      const viewer = document.querySelector('model-viewer');
      viewer.constructor.minimumRenderScale = 1;
      await new Promise((resolve, reject) => {
        const done = () => {
          clearTimeout(timeout);
          viewer.removeEventListener('error', failed);
          resolve();
        };
        const failed = () => {
          clearTimeout(timeout);
          viewer.removeEventListener('load', done);
          reject(new Error('Model failed to render: ' + playerId));
        };
        const timeout = setTimeout(failed, 30000);
        viewer.addEventListener('load', done, { once: true });
        viewer.addEventListener('error', failed, { once: true });
        viewer.src = '/models/' + playerId + '.glb';
      });
      viewer.jumpCameraToGoal();
      for (let frame = 0; frame < 3; frame++) {
        await new Promise(requestAnimationFrame);
      }
      return viewer.toDataURL('image/webp', 0.91).split(',')[1];
    }, id);
    await writeFile(path.join(root, 'public/figures', id + '.webp'), Buffer.from(data, 'base64'));
  }
  console.log(`Rendered ${ids.length} posters.`);
} finally {
  if (browser) await browser.close();
  server.close();
}
