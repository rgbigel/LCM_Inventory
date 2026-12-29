/*
  Module: tests/lcm_display_tabs_edge.integration.mjs
  Purpose: Integration test of CRP-414 in Edge (operator 2026-12-20): headless Edge with a throw-away profile loads
           the Chromium build of the LCM Display Tabs extension; with /tools in a background tab and /home in front,
           POST /displays/activate for /tools?Audience=User must find that tab and load the URL there (no new tab);
           a display that is not open answers found = false.
  Path: LCM_Inventory/tests/lcm_display_tabs_edge.integration.mjs
  Authors: Rolf, Claude
  Version: 11.0.0
  Date: 2026-12-29 18:45:17
  Run: python LCM_Inventory/tools/lcm_browser_extension.py pack, then
       node LCM_Inventory/tests/lcm_display_tabs_edge.integration.mjs  (needs the DO daemon 10.2.18+ and Edge)
  Implementation Choices (CRP-414): node fetch carries browser markers (Sec-Fetch-Mode), so the daemon refuses it
  without its key (CRP-343); the test sends the key like an authorised local tool. Edge is found through the App
  Paths entry (reg query), the extension folder relative to this file. Exit 0 pass, 1 fail.
*/
import { spawn, execFileSync } from 'node:child_process';
import { mkdtempSync, rmSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
const extDir = resolve(here, '..', 'data', 'artifacts', 'extensions', 'chromium', 'lcm-display-tabs');
const appPaths = execFileSync('reg', ['query', 'HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\App Paths\\msedge.exe', '/ve'], { encoding: 'utf8' });
const edge = (appPaths.match(/REG_SZ\s+(.+)/) || [])[1].trim();
const profile = mkdtempSync(join(tmpdir(), 'lcm_ext_test_'));
const port = 9335;
const proc = spawn(edge, ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
  `--load-extension=${extDir}`, `--disable-extensions-except=${extDir}`, '--window-size=1200,800', 'about:blank'], { stdio: 'ignore' });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const KEY = readFileSync(join(process.env.LOCALAPPDATA, 'LCM', 'do.key'), 'utf8').trim(); // local tool, like PowerShell callers
const json = async (u, o) => (await fetch(u, o)).json();
let result = 1;
try {
  for (let i = 0; i < 50; i++) { try { await json(`http://127.0.0.1:${port}/json/version`); break; } catch { await sleep(200); } }
  await fetch(`http://127.0.0.1:${port}/json/new?http://127.0.0.1:9876/tools`, { method: 'PUT' });
  await sleep(1500);
  await fetch(`http://127.0.0.1:${port}/json/new?http://127.0.0.1:9876/home`, { method: 'PUT' });
  let status = {};
  for (let i = 0; i < 40; i++) { // extension service worker connects within its first poll
    status = await json('http://127.0.0.1:9876/ext/status');
    if (status.connected) break;
    await sleep(500);
  }
  console.log('ext/status', JSON.stringify(status));
  const targets = (await json(`http://127.0.0.1:${port}/json/list`)).filter((t) => t.type === 'service_worker' || t.type === 'background_page');
  console.log('extension workers', targets.map((t) => t.url).join(', ') || 'none');
  const want = 'http://127.0.0.1:9876/tools?Audience=User';
  const res = await json('http://127.0.0.1:9876/displays/activate', {
    method: 'POST', headers: { 'Content-Type': 'application/json', 'X-LCM-Key': KEY }, body: JSON.stringify({ url: want, waitMs: 4000 })
  });
  console.log('activate', JSON.stringify(res));
  await sleep(1000);
  const pages = (await json(`http://127.0.0.1:${port}/json/list`)).filter((t) => t.type === 'page' && t.url.startsWith('http://127.0.0.1:9876/')).map((t) => t.url);
  console.log('pages', JSON.stringify(pages));
  const second = await json('http://127.0.0.1:9876/displays/activate', {
    method: 'POST', headers: { 'Content-Type': 'application/json', 'X-LCM-Key': KEY }, body: JSON.stringify({ url: 'http://127.0.0.1:9876/rules', waitMs: 3000 })
  });
  console.log('activate not open', JSON.stringify(second));
  const ok = res.extension === true && res.found === true && pages.includes(want) && pages.length === 2 &&
    second.extension === true && second.found === false;
  console.log(ok ? 'RESULT PASS' : 'RESULT FAIL');
  result = ok ? 0 : 1;
} finally {
  proc.kill();
  await sleep(1500);
  try { rmSync(profile, { recursive: true, force: true }); } catch { /* profile locked shortly after exit */ }
}
process.exit(result);
