/*
  Module: assets/lcm-display-nav.js
  Purpose: Hierarchical Back of every standard display (CRP-410 T3): Back opens the registered parent display (or the
           subsystem group of the home page) instead of the browser history.
  Path: LCM_Inventory/assets/lcm-display-nav.js
  Authors: Rolf, Claude
  Version: 10.8.0
  Date: 2026-12-15
  Implementation Choices (CRP-410): the DO daemon injects <meta name="lcm-display-parent" content="<url>"> and this
  script into every served display page (target from table standard_displays). Existing page-level Back controls
  (class btn-back-nav, or a button / link whose text is just "Back") are redirected; controls inside a modal and
  controls marked data-lcm-back="keep" keep their own action. A page without a Back control gets one in its header.
  The home page has no parent and therefore no Back.
*/
(function () {
  'use strict';
  function target() {
    var meta = document.querySelector('meta[name="lcm-display-parent"]');
    return meta ? meta.getAttribute('content') : '';
  }
  function insideModal(el) {
    for (var n = el.parentElement; n; n = n.parentElement) {
      var tag = ((n.id || '') + ' ' + (typeof n.className === 'string' ? n.className : '')).toLowerCase();
      if (tag.indexOf('modal') >= 0 || n.getAttribute('role') === 'dialog') return true;
    }
    return false;
  }
  function isBackControl(el) {
    if (el.getAttribute('data-lcm-back') === 'keep' || insideModal(el)) return false;
    var cls = typeof el.className === 'string' ? el.className : '';
    if (/\bbtn-back-nav\b/.test(cls)) return true;
    var text = (el.textContent || '').replace(/[^A-Za-z]+/g, ' ').trim().toLowerCase();
    return text === 'back';
  }
  function go(url) {
    return function (ev) {
      ev.preventDefault();
      ev.stopImmediatePropagation();
      window.location.href = url;
    };
  }
  function apply() {
    var url = target();
    if (!url) return;
    var found = 0;
    var controls = document.querySelectorAll('button, a');
    for (var i = 0; i < controls.length; i++) {
      var el = controls[i];
      if (!isBackControl(el)) continue;
      el.removeAttribute('onclick');
      if (el.tagName === 'A') el.setAttribute('href', url);
      el.setAttribute('title', 'Back to the parent display (' + url + ')');
      el.disabled = false;
      el.addEventListener('click', go(url), true);
      found++;
    }
    if (found) return;
    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'btn-back-nav lcm-display-nav-back';
    button.textContent = '← Back';
    button.title = 'Back to the parent display (' + url + ')';
    button.style.cssText = 'padding:4px 10px;font-size:12px;border-radius:5px;border:1px solid currentColor;background:transparent;color:inherit;cursor:pointer;margin-right:10px;';
    button.addEventListener('click', go(url), true);
    var header = document.querySelector('header.topbar') || document.querySelector('header');
    if (header) {
      header.insertBefore(button, header.firstChild);
    } else {
      button.style.cssText += 'position:fixed;top:8px;left:8px;z-index:9999;background:#fff;color:#000;';
      document.body.appendChild(button);
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', apply);
  } else {
    apply();
  }
})();
