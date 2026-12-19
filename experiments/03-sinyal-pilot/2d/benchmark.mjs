import http from 'node:http';
import { spawn, execFile } from 'node:child_process';
import { mkdir, writeFile } from 'node:fs/promises';
import { createReadStream, existsSync } from 'node:fs';
import { resolve, dirname, join, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { performance } from 'node:perf_hooks';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../..');
const assets = join(root, 'renders');
const output = resolve(process.argv[2] || join(assets, 'pilot-2d'));
const extended = process.argv.includes('--extended');
const frameCount = extended ? 480 : 192;
const startFrame = Number(process.argv[3] || 1);
const endFrame = Number(process.argv[4] || frameCount);
if (!Number.isInteger(startFrame) || !Number.isInteger(endFrame) || startFrame < 1 || endFrame > frameCount || endFrame < startFrame) {
  throw new Error(`Frame range must be within 1–${frameCount}`);
}
const expectedFrames = endFrame - startFrame + 1;
const chrome = process.env.CHROME_PATH || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
await mkdir(output, { recursive: false });
const profile = join(output, 'chrome-profile');
const frames = new Set();
const types = {'.html':'text/html', '.js':'text/javascript', '.json':'application/json', '.glb':'model/gltf-binary'};
let browser;
let finished = false;
let browserPeakRAMMiB = 0, boardPeakVRAMMiB = null;
let frameBytes = 0;
let ramSamples = 0, vramSamples = 0;
let resolveRun, rejectRun;
const done = new Promise((resolve, reject) => { resolveRun = resolve; rejectRun = reject; });

function sample() {
  if (!browser?.pid || finished) return;
  const script = `$ids=@(${browser.pid}); $procs=Get-CimInstance Win32_Process; do { $before=$ids.Count; $ids+=@($procs | Where-Object { $ids -contains $_.ParentProcessId -and $ids -notcontains $_.ProcessId } | Select-Object -ExpandProperty ProcessId) } while ($before -ne $ids.Count); $sum=($procs | Where-Object { $ids -contains $_.ProcessId } | Measure-Object WorkingSetSize -Sum).Sum; Write-Output ([math]::Round($sum / 1MB))`;
  execFile('powershell.exe', ['-NoProfile','-NonInteractive','-Command',script], {windowsHide:true}, (error, stdout) => {
    if (!error && stdout.trim() && Number.isFinite(Number(stdout))) {
      browserPeakRAMMiB = Math.max(browserPeakRAMMiB, Number(stdout)); ramSamples++;
    }
  });
  execFile('nvidia-smi.exe',['--query-gpu=memory.used','--format=csv,noheader,nounits'], {windowsHide:true}, (error, stdout) => {
    if (!error) {
      const usage = stdout.trim().split(/\r?\n/).map(Number).filter(Number.isFinite);
      if (usage.length) { boardPeakVRAMMiB = Math.max(boardPeakVRAMMiB || 0, ...usage); vramSamples++; }
    }
  });
}

async function handle(req, res) {
  res.setHeader('Connection', 'close');
  const path = new URL(req.url, 'http://localhost').pathname;
  if (req.method === 'POST') {
    const buffers = [];
    for await (const chunk of req) buffers.push(chunk);
    const body = Buffer.concat(buffers);
    const match = /^\/frame\/(\d+)$/.exec(path);
    if (match) {
      const number = Number(match[1]);
      if (number < startFrame || number > endFrame || body.length < 24 || body.readUInt32BE(16) !== 1920 || body.readUInt32BE(20) !== 1080) throw new Error('Invalid frame');
      if (!frames.has(number)) {
        await writeFile(join(output, `frame-${String(number).padStart(4,'0')}.png`), body);
        frames.add(number);
        frameBytes += body.length;
        if (frames.size % 12 === 0) console.log(`Captured ${frames.size}/${expectedFrames} frames`);
      }
    } else if (path === '/complete') {
      if (frames.size !== expectedFrames) throw new Error(`Only ${frames.size} frames received`);
      resolveRun(JSON.parse(body));
    } else if (path === '/error') {
      rejectRun(new Error(JSON.parse(body).message));
    } else { res.writeHead(404); res.end(); return; }
    res.writeHead(200); res.end('ok'); return;
  }
  let file;
  if (path === '/') file = join(here, 'index.html');
  else if (path === '/render.js') file = join(here, 'render.js');
  if (!file || !existsSync(file)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, {'Content-Type':types[extname(file)] || 'application/octet-stream'});
  createReadStream(file).pipe(res);
}

const server = http.createServer((req,res) => handle(req,res).catch(error => {res.writeHead(500); res.end(String(error)); rejectRun(error);}));
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const url = `http://127.0.0.1:${server.address().port}/?start=${startFrame}&end=${endFrame}&extended=${Number(extended)}`;
const browserLog = [];
const launch = performance.now();
browser = spawn(chrome, ['--headless=new','--enable-gpu','--use-angle=d3d11','--disable-software-rasterizer','--no-first-run','--enable-logging=stderr',`--user-data-dir=${profile}`,url], {windowsHide:true,stdio:['ignore','pipe','pipe']});
browser.stderr.on('data', data => browserLog.push(data));
browser.on('error', rejectRun);
browser.on('exit', code => { if (!finished) rejectRun(new Error(`Chrome exited early: ${code}`)); });
sample();
const samples = setInterval(sample, 500);
const timeout = setTimeout(() => rejectRun(new Error('Render timed out')), 480_000);
try {
  const result = await done;
  const benchmark = {
    ...result,
    WallSeconds: Math.round((performance.now() - launch) / 10) / 100,
    SampledBrowserTreePeakRAMMiB: browserPeakRAMMiB,
    SampledBoardPeakVRAMMiB: boardPeakVRAMMiB,
    RAMSamples: ramSamples,
    VRAMSamples: vramSamples,
    StartFrame: startFrame, EndFrame: endFrame, Frames: frames.size, FrameBytes: frameBytes,
  };
  await writeFile(join(output, 'benchmark.json'), JSON.stringify(benchmark, null, 2));
  console.log(benchmark);
} finally {
  finished = true;
  clearTimeout(timeout); clearInterval(samples);
  if (browser.pid) execFile('taskkill.exe', ['/PID', String(browser.pid), '/T', '/F'], {windowsHide:true});
  browser.kill();
  server.closeAllConnections(); server.close();
  await writeFile(join(output,'chrome.log'), Buffer.concat(browserLog));
}
