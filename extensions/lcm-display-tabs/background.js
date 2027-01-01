/*
  Module: extensions/lcm-display-tabs/background.js
  Purpose: Background page of the LCM Display Tabs extension (CRP-414): long-polls the DO daemon and brings an
           already open LCM standard display tab to the front when a local tool asks for it.
  Path: LCM_Inventory/extensions/lcm-display-tabs/background.js
  Authors: Rolf, Claude
  Version: 11.0.2
  Date: 2027-01-01 16:10:00
  Implementation Choices (BUG-499): match patterns carry no port, Firefox-based browsers reject one; the port is
  checked in the code, so only tabs of the daemon port are read or changed.
  Implementation Choices (CRP-414, operator 2026-12-20: daemon endpoint): GET /ext/poll with the header X-LCM-Ext
  (the daemon's only extension route; GET passes its browser guard without an exception); the result of a request
  rides on the next poll (done, found, title). A display matches by host and path (/ and /home are one display);
  when the asked URL differs (query, hash) the existing tab loads it; review tables also match by item (BUG-539). Only tabs of http://127.0.0.1:9876/ (and
  localhost) are read or changed. The tab title is reported after the load, so the daemon can raise the browser
  window by its title (Windows does not let a browser raise itself from the background).
  Implementation Choices (CRP-414, operator 2026-12-20: Edge too): one script for both builds. Firefox-based
  browsers run it as a persistent Manifest V2 background page (namespace browser); Chromium browsers (Edge, Chrome)
  as a Manifest V3 service worker (namespace chrome, promise-based APIs), which the browser suspends when idle: an
  alarm every 30 s (the shortest period Chromium allows) wakes it and restarts the poll loop when it is not running.
*/
'use strict';

const api = globalThis.browser || globalThis.chrome;
const DAEMON = 'http://127.0.0.1:9876';
const DAEMON_PORT = new URL(DAEMON).port;
const TAB_PATTERNS = ['http://127.0.0.1/*', 'http://localhost/*'];
const VERSION = api.runtime.getManifest().version;
let polling = false;

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function displayKey(raw) {
  const u = new URL(raw);
  let path = u.pathname.replace(/\/+$/, '').toLowerCase();
  if (path === '' || path === '/home') path = '/home';
  // a review table page shows one item: each item is its own display (BUG-539)
  if (path.endsWith('review_table') || path.endsWith('review-table.html')) path += '?item=' + (u.searchParams.get('item') || '').toUpperCase();
  return u.port + path;
}

async function waitForLoad(tabId, ms) {
  const end = Date.now() + ms;
  for (;;) {
    const tab = await api.tabs.get(tabId);
    if (tab.status === 'complete' || Date.now() > end) return tab;
    await sleep(100);
  }
}

async function activate(target) {
  const key = displayKey(target);
  const tabs = await api.tabs.query({ url: TAB_PATTERNS });
  const matches = tabs.filter((t) => t.url && new URL(t.url).port === DAEMON_PORT && displayKey(t.url) === key);
  if (!matches.length) return { found: false, title: '' };
  matches.sort((a, b) => (b.lastAccessed || 0) - (a.lastAccessed || 0));
  const tab = matches[0];
  if (tab.url !== target) {
    await api.tabs.update(tab.id, { url: target, active: true });
  } else {
    await api.tabs.update(tab.id, { active: true });
  }
  await api.windows.update(tab.windowId, { focused: true });
  const loaded = await waitForLoad(tab.id, 1500);
  return { found: true, title: loaded.title || '' };
}

async function pollLoop() {
  if (polling) return;
  polling = true;
  let done = 0;
  let found = false;
  let title = '';
  for (;;) {
    try {
      const query = new URLSearchParams({ v: VERSION });
      if (done) {
        query.set('done', String(done));
        query.set('found', found ? '1' : '0');
        query.set('title', title);
      }
      const response = await fetch(DAEMON + '/ext/poll?' + query.toString(), {
        headers: { 'X-LCM-Ext': '1' },
        cache: 'no-store'
      });
      done = 0;
      if (response.status === 200) {
        const request = await response.json();
        let result = { found: false, title: '' };
        try {
          result = await activate(request.url);
        } catch (error) {
          console.warn('LCM Display Tabs: activation failed', error);
        }
        done = request.id;
        found = result.found;
        title = result.title;
      } else if (response.status !== 204) {
        await sleep(5000);
      }
    } catch (error) {
      await sleep(5000); // daemon not running: try again later
    }
  }
}

if (api.alarms) {
  // Chromium service worker: woken by the alarm, the loop is restarted when the worker was suspended
  api.alarms.create('lcm-display-tabs-keepalive', { periodInMinutes: 0.5 });
  api.alarms.onAlarm.addListener(() => { pollLoop(); });
}
pollLoop();
