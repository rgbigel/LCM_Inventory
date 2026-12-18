/*
  Module: assets/lcm-display-nav.js
  Purpose: Common navigation layer of every standard display (CRP-410): hierarchical Back, Refresh, one uniform
           group of the standard header buttons, keyboard scrolling of the main table area, and a marker on the last
           visible column header when more columns lie to the right.
  Path: LCM_Inventory/assets/lcm-display-nav.js
  Authors: Rolf, Claude
  Version: 10.8.0
  Date: 2026-12-18
  Implementation Choices (CRP-410): the DO daemon injects this script into every served display page, with
  <meta name="lcm-display-parent" content="<url>"> (target from table standard_displays; none for the home page) and,
  for a renderable display, <meta name="lcm-display-refresh-id" content="<display id>">.
  - Back (T3): page-level Back controls (class btn-back-nav, or a control whose text starts with "Back") open the
    registered parent instead of the browser history; a page without one gets one.
  - Refresh (operator live test 2026-12-18, RULE-DSP-003): a page's own Refresh control (text "Refresh") is kept; every
    other page gets one. It uses the page's revision adapter (lcm-display-freshness.js) when present, else
    POST /displays/refresh/<id> and a reload, else a plain reload. F5 does the same on pages without the adapter.
  - Uniform header buttons (live test O4 / O9): Theme, Print, Refresh, Help and Back (recognized by their text) are
    moved, in this order and with one common style, into a group at the right end of the page header; controls inside
    a dialog, a table or marked data-lcm-keep stay where they are; other header buttons stay in place.
  - Keyboard (O12): when the page itself does not scroll, the largest scrolling area gets the focus at load, so
    Up / Down / Page Up / Page Down / Home / End scroll it.
  - More columns (O7): a table wider than its visible area marks the header of its last visible column with an arrow.
*/
(function () {
  'use strict';
  var KINDS = ['theme', 'print', 'refresh', 'help', 'back'];
  var BUTTON_CSS = 'display:inline-flex;align-items:center;gap:4px;padding:4px 10px;margin:0;font-size:12px;' +
    'line-height:1.4;font-weight:600;border-radius:5px;border:1px solid currentColor;background:transparent;' +
    'color:inherit;cursor:pointer;white-space:nowrap;text-decoration:none;width:auto;height:auto;min-width:0;' +
    'box-shadow:none;';
  function meta(name) {
    var el = document.querySelector('meta[name="' + name + '"]');
    return el ? el.getAttribute('content') : '';
  }
  function within(el, test) {
    for (var n = el.parentElement; n; n = n.parentElement) {
      if (test(n)) return true;
    }
    return false;
  }
  function insideModal(el) {
    return within(el, function (n) {
      var tag = ((n.id || '') + ' ' + (typeof n.className === 'string' ? n.className : '')).toLowerCase();
      return tag.indexOf('modal') >= 0 || tag.indexOf('drawer') >= 0 || n.getAttribute('role') === 'dialog' ||
        n.tagName === 'DIALOG';
    });
  }
  function insideTable(el) {
    return within(el, function (n) { return n.tagName === 'TABLE'; });
  }
  function wordOf(el) {
    return (el.textContent || '').replace(/[^A-Za-z]+/g, ' ').trim().toLowerCase();
  }
  function kindOf(el) {
    if (el.getAttribute('data-lcm-keep') !== null || insideModal(el) || insideTable(el)) return '';
    var cls = typeof el.className === 'string' ? el.className : '';
    var word = wordOf(el);
    if (/\bbtn-back-nav\b/.test(cls) || /^back\b/.test(word)) return 'back';
    if (/^(theme|toggle theme|light|dark|light mode|dark mode|light theme|dark theme)$/.test(word)) return 'theme';
    if (/^print\b/.test(word)) return 'print';
    if (word === 'refresh') return 'refresh';
    if (/^help\b/.test(word)) return 'help';
    return '';
  }
  function visible(el) {
    return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
  }
  function header() {
    var selectors = ['header.topbar', 'header.top-bar', 'body > header', '.container > header', 'header',
      '.header-container', '.topbar', '.top-bar'];
    for (var i = 0; i < selectors.length; i++) {
      var list = document.querySelectorAll(selectors[i]);
      for (var j = 0; j < list.length; j++) {
        if (!insideModal(list[j])) return list[j];
      }
    }
    return null;
  }
  function makeButton(text, title, cls) {
    var button = document.createElement('button');
    button.type = 'button';
    button.className = cls;
    button.textContent = text;
    button.title = title;
    return button;
  }
  function go(url) {
    return function (ev) {
      ev.preventDefault();
      ev.stopImmediatePropagation();
      window.location.href = url;
    };
  }
  var refreshButton = null;
  function refresh() {
    if (window.LcmDisplay && typeof window.LcmDisplay.refresh === 'function') {
      window.LcmDisplay.refresh();
      return;
    }
    var id = meta('lcm-display-refresh-id');
    if (!id) {
      window.location.reload();
      return;
    }
    if (refreshButton) {
      refreshButton.disabled = true;
      refreshButton.textContent = '\u21bb Refreshing...';
    }
    fetch('/displays/refresh/' + encodeURIComponent(id), { method: 'POST', cache: 'no-store' })
      .then(function (response) { return response.json(); })
      .then(function (status) {
        if (status && status.state === 'Failed') throw new Error(status.error || 'render failed');
        window.location.reload();
      })
      .catch(function (error) {
        if (!refreshButton) return;
        refreshButton.disabled = false;
        refreshButton.textContent = '\u21bb Refresh failed';
        refreshButton.title = 'Refresh failed: ' + error.message + ' (click to retry)';
      });
  }
  function collect() {
    var found = { theme: [], print: [], refresh: [], help: [], back: [] };
    var controls = document.querySelectorAll('button, a');
    for (var i = 0; i < controls.length; i++) {
      var kind = kindOf(controls[i]);
      if (kind) found[kind].push(controls[i]);
    }
    return found;
  }
  function applyNav() {
    var found = collect();
    var parent = meta('lcm-display-parent');
    if (parent) {
      found.back.forEach(function (el) {
        el.removeAttribute('onclick');
        if (wordOf(el) !== 'back') el.textContent = '\u2190 Back'; // e.g. "Back to CM Hub": the target is the parent
        if (el.tagName === 'A') el.setAttribute('href', parent);
        el.setAttribute('title', 'Back to the parent display (' + parent + ')');
        el.disabled = false;
        el.addEventListener('click', go(parent), true);
      });
      if (!found.back.length) {
        var back = makeButton('\u2190 Back', 'Back to the parent display (' + parent + ')', 'btn-back-nav lcm-display-nav-back');
        back.addEventListener('click', go(parent), true);
        found.back.push(back);
      }
    }
    if (!found.refresh.length) {
      refreshButton = makeButton('\u21bb Refresh', 'Re-render this display from its current data (F5)', 'lcm-display-nav-refresh');
      refreshButton.addEventListener('click', function (ev) { ev.preventDefault(); refresh(); }, true);
      found.refresh.push(refreshButton);
    }
    var group = document.createElement('div');
    group.className = 'lcm-std-controls';
    group.style.cssText = 'display:flex;align-items:center;gap:6px;flex-wrap:nowrap;flex:0 0 auto;margin-left:auto;' +
      'width:fit-content;';
    KINDS.forEach(function (kind) {
      var el = found[kind].filter(function (c) { return !c.isConnected || visible(c); })[0];
      if (!el) return;
      el.style.cssText = BUTTON_CSS;
      group.appendChild(el);
    });
    var h = header();
    if (h) {
      var badge = h.querySelector('#lcm-display-status');
      if (badge) h.insertBefore(group, badge); else h.appendChild(group);
    } else {
      group.style.cssText += 'position:fixed;top:6px;right:8px;z-index:9999;padding:4px;border-radius:6px;' +
        'background:rgba(255,255,255,.92);color:#111;';
      document.body.appendChild(group);
    }
  }
  function scrollsY(el) {
    return el.scrollHeight > el.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(el).overflowY);
  }
  function focusMainScroller() {
    var doc = document.scrollingElement || document.documentElement;
    if (doc.scrollHeight > doc.clientHeight + 2) return;
    var active = document.activeElement;
    if (active && active !== document.body && active !== document.documentElement) return;
    var best = null;
    var bestArea = 0;
    var all = document.body.getElementsByTagName('*');
    for (var i = 0; i < all.length; i++) {
      var el = all[i];
      if (!el.clientHeight || !scrollsY(el) || insideModal(el)) continue;
      var area = el.clientHeight * el.clientWidth;
      if (area > bestArea) { best = el; bestArea = area; }
    }
    if (!best) return;
    if (!best.hasAttribute('tabindex')) best.setAttribute('tabindex', '-1');
    best.style.outline = 'none';
    best.focus({ preventScroll: true });
  }
  function horizontalScroller(table) {
    for (var n = table.parentElement; n && n !== document.body; n = n.parentElement) {
      if (n.scrollWidth > n.clientWidth + 2 && /auto|scroll|hidden/.test(getComputedStyle(n).overflowX)) return n;
    }
    return null;
  }
  var markScheduled = false;
  function markMoreColumns() {
    markScheduled = false;
    var tables = document.querySelectorAll('table');
    for (var i = 0; i < tables.length; i++) {
      var table = tables[i];
      var row = table.tHead && table.tHead.rows[0];
      if (!row || !visible(table)) continue;
      var scroller = horizontalScroller(table);
      var right = scroller ? scroller.getBoundingClientRect().right - (scroller.offsetWidth - scroller.clientWidth)
        : document.documentElement.clientWidth;
      var target = null;
      if (table.getBoundingClientRect().right > right + 2) {
        for (var c = 0; c < row.cells.length; c++) {
          var rect = row.cells[c].getBoundingClientRect();
          if (rect.width && rect.left < right - 8) target = row.cells[c];
        }
      }
      var marks = row.querySelectorAll('.lcm-more-right');
      for (var m = 0; m < marks.length; m++) {
        if (marks[m].parentElement !== target) marks[m].parentElement.removeChild(marks[m]);
      }
      if (target && !target.querySelector('.lcm-more-right')) {
        if (getComputedStyle(target).position === 'static') target.style.position = 'relative';
        var mark = document.createElement('span');
        mark.className = 'lcm-more-right';
        mark.textContent = '\u25b6';
        mark.setAttribute('aria-hidden', 'true');
        target.appendChild(mark);
      }
    }
  }
  function scheduleMark() {
    if (markScheduled) return;
    markScheduled = true;
    window.requestAnimationFrame(markMoreColumns);
  }
  function installStyle() {
    var style = document.createElement('style');
    style.textContent = '.lcm-more-right{position:absolute;right:3px;top:50%;transform:translateY(-50%);' +
      'font-size:11px;line-height:1;color:var(--accent,#2f81f7);opacity:.9;pointer-events:none;}' +
      '@media print{.lcm-more-right,.lcm-std-controls{display:none!important;}}';
    document.head.appendChild(style);
  }
  window.addEventListener('keydown', function (ev) {
    if (ev.key !== 'F5' || window.LcmDisplay) return;
    ev.preventDefault();
    refresh();
  });
  function apply() {
    installStyle();
    applyNav();
    window.setTimeout(focusMainScroller, 300);
    scheduleMark();
    window.addEventListener('resize', scheduleMark);
    document.addEventListener('scroll', scheduleMark, true);
    document.addEventListener('click', function () { window.setTimeout(scheduleMark, 50); }, true);
    if (window.MutationObserver) {
      new MutationObserver(function (records) {
        for (var i = 0; i < records.length; i++) {
          var t = records[i].target;
          if (!(t.classList && t.classList.contains('lcm-more-right')) && !(records[i].addedNodes[0] &&
            records[i].addedNodes[0].className === 'lcm-more-right')) { scheduleMark(); return; }
        }
      }).observe(document.body, { childList: true, subtree: true });
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', apply);
  } else {
    apply();
  }
})();
