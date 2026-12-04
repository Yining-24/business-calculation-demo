import { build } from 'esbuild';
import { copyFile, mkdir, rm } from 'node:fs/promises';
await rm('web-build', { recursive: true, force: true });
await mkdir('web-build');
await build({ entryPoints: ['web/app.js', 'web/styles.css'], bundle: true,
  minify: true, outdir: 'web-build', sourcemap: false, target: ['es2022'] });
await copyFile('web/index.html', 'web-build/index.html');
