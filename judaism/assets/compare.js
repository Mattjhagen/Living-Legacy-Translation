/* Rooted Apologetics — shared reader behaviour
   1. Footnote markers (.fn[data-note]) open a bottom sheet built from #note-<id>.
   2. Highlight: tap or click a .row to mark it. Saved in localStorage per page.
   3. Difference markers (.diff[data-diff]) open the note #note-<id> too.
   No build step. Works without JavaScript: the notes are already in the page. */

(function () {
  'use strict';

  var KEY = 'rooted-compare-marks-v1';
  var sheet, overlay, body, titleEl, lastFocus;

  function marks() {
    try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; }
  }
  function saveMarks(all) {
    try { localStorage.setItem(KEY, JSON.stringify(all)); } catch (e) { /* ignore quota */ }
  }
  function pageKey() { return location.pathname; }

  function buildSheet() {
    if (document.getElementById('compare-sheet')) return;
    overlay = document.createElement('div');
    overlay.className = 'sheet-overlay';
    overlay.id = 'compare-overlay';
    sheet = document.createElement('div');
    sheet.className = 'sheet';
    sheet.id = 'compare-sheet';
    sheet.setAttribute('role', 'dialog');
    sheet.setAttribute('aria-modal', 'true');
    sheet.setAttribute('aria-labelledby', 'compare-sheet-title');
    sheet.setAttribute('aria-hidden', 'true');
    sheet.innerHTML =
      '<div class="sheet-head"><span class="sheet-title" id="compare-sheet-title">Note</span>' +
      '<button type="button" class="sheet-close" aria-label="Close note">&times;</button></div>' +
      '<div class="sheet-body"></div>';
    body = sheet.querySelector('.sheet-body');
    document.body.appendChild(overlay);
    document.body.appendChild(sheet);

    sheet.querySelector('.sheet-close').addEventListener('click', close);
    overlay.addEventListener('click', close);
    document.addEventListener('keydown', function (e) {
      if (!sheet.classList.contains('open')) return;
      if (e.key === 'Escape') close();
      if (e.key === 'Tab') {
        var f = sheet.querySelectorAll('button, a[href]');
        if (!f.length) return;
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  }

  function open(id, label) {
    var note = document.getElementById('note-' + id);
    if (!note) return;
    buildSheet();
    lastFocus = document.activeElement;
    titleEl = sheet.querySelector('.sheet-title');
    titleEl.textContent = label || 'Note';
    body.innerHTML = note.innerHTML;
    sheet.classList.add('open');
    overlay.classList.add('open');
    sheet.setAttribute('aria-hidden', 'false');
    sheet.querySelector('.sheet-close').focus({ preventScroll: true });
    note.classList.remove('flash');
    void note.offsetWidth;
    note.classList.add('flash');
  }

  function close() {
    if (!sheet || !sheet.classList.contains('open')) return;
    sheet.classList.remove('open');
    overlay.classList.remove('open');
    sheet.setAttribute('aria-hidden', 'true');
    if (lastFocus && lastFocus.isConnected) lastFocus.focus({ preventScroll: true });
  }

  function initMarkers() {
    document.addEventListener('click', function (e) {
      var marker = e.target.closest('.fn[data-note], .diff[data-diff]');
      if (marker) {
        e.preventDefault();
        e.stopPropagation();
        var id = marker.dataset.note || marker.dataset.diff;
        var label = marker.dataset.label || (marker.classList.contains('diff') ? 'Where the texts differ' : 'Footnote');
        open(id, label);
        return;
      }
      var row = e.target.closest('.row[data-key]');
      if (row && !window.getSelection().toString()) {
        var all = marks();
        var k = pageKey() + '#' + row.dataset.key;
        if (all[k]) { delete all[k]; row.classList.remove('marked'); }
        else { all[k] = 1; row.classList.add('marked'); }
        saveMarks(all);
      }
    });
  }

  function restoreMarks() {
    var all = marks();
    var prefix = pageKey() + '#';
    Object.keys(all).forEach(function (k) {
      if (k.indexOf(prefix) !== 0) return;
      var row = document.querySelector('.row[data-key="' + k.slice(prefix.length) + '"]');
      if (row) row.classList.add('marked');
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    initMarkers();
    restoreMarks();
  });

  window.RootedCompare = { open: open, close: close };
})();
