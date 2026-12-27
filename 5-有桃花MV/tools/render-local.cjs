// Offline Canvas renderer for this project. Original mv-director stays unchanged.
// node tools/render-local.cjs --out <new.mp4> [--audio <approved.mp4> --from s --to s --workers 5]
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const os = require('node:os');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { Worker, isMainThread, parentPort, workerData } = require('node:worker_threads');
const project = path.resolve(__dirname, '..');
const root = path.join(project, '工程');
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.wav': 'audio/wav', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg' };
const inside = file => { const p = path.resolve(file); if (!p.startsWith(project + path.sep)) throw new Error('Output must stay inside this project'); return p; };
function run(exe, args) {
  return new Promise((resolve, reject) => {
    const p = spawn(exe, args, { windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] });
    let out = '', err = '';
    p.stdout.on('data', b => out += b.toString());
    p.stderr.on('data', b => err = (err + b).slice(-12000));
    p.on('error', reject);
    p.on('close', code => code === 0 ? resolve(out) : reject(new Error(`${exe} exit ${code}: ${err}`)));
  });
}
const probe = async file => JSON.parse(await run('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_name,codec_type,width,height,pix_fmt,color_space,color_range,r_frame_rate,nb_frames,sample_rate,channels,duration:format=duration,size', '-of', 'json', file]));
function hashes() {
  const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
  const files = ['index.html', 'song.json', 'cues.json', ...[...html.matchAll(/<script src="([^"]+)"/g)].map(m => m[1])];
  return Object.fromEntries(files.map(f => [f, crypto.createHash('sha256').update(fs.readFileSync(path.join(root, f))).digest('hex')]));
}
async function renderWorker() {
  const { chromium } = require('playwright');
  const cfg = workerData;
  let browser, ff, aborted = false;
  parentPort.on('message', msg => { if (msg === 'cancel') { aborted = true; if (ff) ff.kill(); if (browser) browser.close().catch(() => {}); } });
  try {
    browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--enable-gpu', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--js-flags=--max-old-space-size=8192'] });
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
    const errors = [], cache = new Map();
    page.on('pageerror', e => errors.push(String(e)));
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    await page.route('**/*', async route => {
      const url = new URL(route.request().url());
      const file = path.resolve(root, '.' + decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname));
      if (!file.startsWith(root + path.sep)) return route.fulfill({ status: 403, body: '' });
      try {
        if (!cache.has(file)) cache.set(file, fs.readFileSync(file));
        await route.fulfill({ status: 200, contentType: mime[path.extname(file)] || 'application/octet-stream', body: cache.get(file) });
      } catch { await route.fulfill({ status: 404, body: '' }); }
    });
    await page.goto('http://character.local/index.html?render');
    await page.waitForFunction(() => window.READY === true || !!window.MV_ERROR, undefined, { timeout: 300000 });
    const error = await page.evaluate(() => window.MV_ERROR || null);
    if (error || errors.length) throw new Error(error || errors.join('\n'));
    ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(cfg.fps), '-c:v', 'mjpeg', '-i', 'pipe:0',
      '-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-threads', String(cfg.threads), '-preset', 'medium', '-crf', '15',
      '-g', String(cfg.fps * 2), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', cfg.segment],
    { windowsHide: true, stdio: ['pipe', 'ignore', 'pipe'] });
    let err = '', pipeError;
    ff.stderr.on('data', b => err = (err + b).slice(-8000));
    ff.stdin.on('error', e => pipeError = e);
    const encoded = new Promise((resolve, reject) => { ff.on('error', reject); ff.on('close', code => code === 0 ? resolve() : reject(new Error(`Encoder ${cfg.id} exit ${code}: ${err}`))); });
    encoded.catch(() => {});
    const logs = []; let last = Date.now();
    for (let i = cfg.i0; i < cfg.i1; i++) {
      if (aborted || pipeError) throw pipeError || new Error('Cancelled');
      const [data, log] = await page.evaluate(t => { const log = window.render(t); return [document.getElementById('c').toDataURL('image/jpeg', .93), log]; }, i / cfg.fps);
      if (errors.length) throw new Error(errors.join('\n'));
      if (!ff.stdin.write(Buffer.from(data.split(',')[1], 'base64'))) await once(ff.stdin, 'drain');
      logs.push(log || []);
      if (Date.now() - last > 5000) { last = Date.now(); parentPort.postMessage({ type: 'progress', id: cfg.id, frames: i - cfg.i0 + 1 }); }
    }
    ff.stdin.end(); await encoded;
    fs.writeFileSync(cfg.log, JSON.stringify(logs));
    parentPort.postMessage({ type: 'done', id: cfg.id, frames: cfg.i1 - cfg.i0 });
    await browser.close(); browser = null; parentPort.close();
  } catch (e) {
    if (ff && ff.exitCode === null) ff.kill();
    if (browser) await browser.close().catch(() => {});
    parentPort.postMessage({ type: 'failure', id: cfg.id, error: String(e.stack || e) });
    parentPort.close(); process.exitCode = 1;
  }
}
async function main() {
  const args = process.argv.slice(2), opt = name => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
  const song = JSON.parse(fs.readFileSync(path.join(root, 'song.json'), 'utf8'));
  const fps = Number(opt('--fps') || 60), from = Number(opt('--from') || 0), to = Number(opt('--to') || song.dur);
  if (!(fps > 0 && from >= 0 && to > from && to <= song.dur + .01)) throw new Error('Invalid frame range');
  const out = inside(path.resolve(project, opt('--out') || '有桃花MV-人物重绘-1080p60.mp4'));
  const audio = opt('--audio') ? inside(path.resolve(project, opt('--audio'))) : path.join(root, 'audio.wav');
  if (fs.existsSync(out)) throw new Error('Output already exists; choose a new filename');
  const n0 = Math.round(from * fps), n1 = Math.round(to * fps), frames = n1 - n0;
  const count = Math.min(Number(opt('--workers') || 5), Math.max(1, Math.floor(frames / 30)));
  const stem = path.basename(out, '.mp4'), work = inside(path.join(root, 'out', `_character_render_${Date.now()}`));
  fs.mkdirSync(work, { recursive: true }); fs.mkdirSync(path.dirname(out), { recursive: true });
  const before = hashes(), start = Date.now(), workers = [], progress = new Array(count).fill(0), results = [];
  const statusPath = path.join(root, 'out', 'character_render_status.json');
  const status = phase => fs.writeFileSync(statusPath, JSON.stringify({ phase, output: out, fps, frames, rendered: progress.reduce((a, b) => a + b, 0), elapsedSeconds: (Date.now() - start) / 1000, workers: progress }, null, 2));
  status('rendering');
  console.log(`Rendering ${from.toFixed(3)}-${to.toFixed(3)} s, ${frames} frames, 1920x1080 ${fps} fps, ${count} workers`);
  let lastPrint = 0;
  const jobs = Array.from({ length: count }, (_, id) => {
    const cfg = { id, i0: n0 + Math.floor(frames * id / count), i1: n0 + Math.floor(frames * (id + 1) / count), fps,
      threads: Math.max(2, Math.min(4, Math.floor(os.availableParallelism() / count))), segment: path.join(work, `seg${id}.mp4`), log: path.join(work, `log${id}.json`) };
    results[id] = cfg;
    return new Promise((resolve, reject) => {
      const worker = new Worker(__filename, { workerData: cfg }); workers.push(worker);
      worker.on('message', msg => {
        if (msg.type === 'failure') return reject(new Error(msg.error));
        progress[id] = msg.frames; status('rendering');
        if (Date.now() - lastPrint > 15000 || msg.type === 'done') { lastPrint = Date.now(); console.log(`Progress ${progress.reduce((a, b) => a + b, 0)}/${frames} (${(progress.reduce((a, b) => a + b, 0) / frames * 100).toFixed(1)}%), elapsed ${Math.round((Date.now() - start) / 1000)}s`); }
      });
      worker.on('error', reject); worker.on('exit', code => code === 0 ? resolve() : reject(new Error(`Worker ${id} exit ${code}`)));
    });
  });
  try { await Promise.all(jobs); }
  catch (e) { for (const w of workers) w.postMessage('cancel'); status('failed'); throw e; }
  if (JSON.stringify(before) !== JSON.stringify(hashes())) throw new Error('Source changed during rendering; output not released');
  status('muxing'); console.log('All frames encoded; muxing original audio.');
  const list = path.join(work, 'list.txt');
  fs.writeFileSync(list, results.map(r => `file '${r.segment.replaceAll('\\', '/').replaceAll("'", "'\\''")}'`).join('\n') + '\n');
  const temp = inside(path.join(path.dirname(out), stem + '.partial.mp4'));
  await run('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-ss', (n0 / fps).toFixed(6), '-i', audio,
    '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', ...(opt('--audio') ? ['-c:a', 'copy'] : ['-c:a', 'aac', '-b:a', '256k']), '-t', (frames / fps).toFixed(6), '-movflags', '+faststart', temp]);
  const info = await probe(temp), video = info.streams.find(s => s.codec_type === 'video');
  if (Number(video.nb_frames) !== frames || video.width !== 1920 || video.height !== 1080) throw new Error('Encoded dimensions or frame count mismatch');
  fs.renameSync(temp, out);
  const logs = results.flatMap(r => JSON.parse(fs.readFileSync(r.log, 'utf8')));
  const textlog = path.join(root, 'out', `textlog_${stem}.json`);
  fs.writeFileSync(textlog, JSON.stringify({ fps, from: n0 / fps, frames: logs }));
  const manifest = { output: out, frames, fps, from: n0 / fps, duration: frames / fps, audioSource: audio, audioCopied: !!opt('--audio'), textlog, sources: before, probe: info, elapsedSeconds: (Date.now() - start) / 1000, pageErrors: [] };
  fs.writeFileSync(path.join(root, 'out', `${stem}.render.json`), JSON.stringify(manifest, null, 2));
  // Delete only the known temporary files of this completed render.
  for (const r of results) for (const f of [r.segment, r.log]) fs.unlinkSync(inside(f));
  fs.unlinkSync(inside(list)); fs.rmdirSync(inside(work)); status('done');
  console.log(`Completed: ${out} (${frames} frames; ${(frames / fps).toFixed(3)} s)`);
}
if (isMainThread) main().catch(e => { console.error(e.stack || e); process.exitCode = 1; });
else renderWorker();
