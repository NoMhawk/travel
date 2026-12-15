/* Proven Routes: "Build your own trip".
   Adds an "Add to my trip" button to every day on the trip pages, keeps the
   reader's picks in their own browser (localStorage, no accounts, no cookies),
   and adds a "My trip" link to the header. The /my-trip/ page shows the picks. */
(function () {
  'use strict';

  var KEY = 'proven-routes-my-trip';

  // Route order and titles. The My trip page groups days by trip in this order.
  var TRIPS = [
    ['sydney', 'Sydney'],
    ['blue-mountains', 'The Blue Mountains'],
    ['tasmania', 'Tasmania: the 12-day loop'],
    ['hobart-bruny-mt-field', 'Hobart, Bruny Island and Mt Field'],
    ['tasman-peninsula-port-arthur', 'The Tasman Peninsula and Port Arthur'],
    ['freycinet-bay-of-fires', 'Freycinet and the Bay of Fires'],
    ['launceston-cradle-mountain', 'Launceston and Cradle Mountain'],
    ['strahan-west-coast', 'Strahan and the west coast'],
    ['gold-coast', 'The Gold Coast'],
    ['byron-bay', 'Byron Bay'],
    ['brisbane', 'Brisbane'],
    ['sunshine-coast-noosa', 'The Sunshine Coast and Noosa'],
    ['kgari', "K'gari"],
    ['whitsundays', 'The Whitsundays'],
    ['magnetic-island-mission-beach', 'Magnetic Island and Mission Beach'],
    ['cairns', 'Cairns'],
    ['port-douglas-daintree', 'Port Douglas and the Daintree']
  ];

  function load() {
    try {
      var a = JSON.parse(localStorage.getItem(KEY));
      return Array.isArray(a) ? a : [];
    } catch (e) { return []; }
  }
  function save(list) {
    try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) {}
    updateNav();
  }
  function has(id) { return load().indexOf(id) !== -1; }
  function add(id) { var l = load(); if (l.indexOf(id) === -1) { l.push(id); save(l); } }
  function remove(id) { save(load().filter(function (x) { return x !== id; })); }

  // A day's key is its page plus the date part of its label, e.g.
  // "kgari|28 April". Dates don't change when days are renumbered.
  function dayKeys(slug, days) {
    var seen = {};
    return days.map(function (d) {
      var span = d.querySelector('.date');
      var label = span ? span.textContent : '';
      var part = label.split('·').pop().trim() || 'day';
      var key = slug + '|' + part;
      if (seen[key]) { seen[key] += 1; key += ' (' + seen[key] + ')'; } else { seen[key] = 1; }
      return key;
    });
  }

  function updateNav() {
    var n = load().length;
    document.querySelectorAll('.my-trip-count').forEach(function (el) {
      el.textContent = n ? ' (' + n + ')' : '';
    });
  }

  function addNavLink() {
    var nav = document.querySelector('.site-nav');
    if (!nav || nav.querySelector('.my-trip-link')) return;
    var a = document.createElement('a');
    a.href = '/my-trip/';
    a.className = 'my-trip-link';
    a.innerHTML = 'My trip<span class="my-trip-count"></span>';
    nav.appendChild(a);
  }

  function setButton(btn, on) {
    btn.classList.toggle('added', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    btn.textContent = on ? '✓ In my trip' : '+ Add to my trip';
  }

  function enhanceTripPage(slug) {
    var days = Array.prototype.slice.call(document.querySelectorAll('main .day'));
    if (!days.length) return;
    var keys = dayKeys(slug, days);
    var buttons = [];

    days.forEach(function (day, i) {
      var key = keys[i];
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'add-day';
      setButton(btn, has(key));
      btn.addEventListener('click', function () {
        if (has(key)) { remove(key); setButton(btn, false); }
        else { add(key); setButton(btn, true); }
        refreshBar();
      });
      var h3 = day.querySelector('h3');
      if (h3 && h3.nextSibling) day.insertBefore(btn, h3.nextSibling); else day.appendChild(btn);
      buttons.push([key, btn]);
    });

    // A short bar under the facts list explaining the feature.
    var bar = document.createElement('div');
    bar.className = 'builder-bar';
    bar.innerHTML =
      '<p><strong>Build your own trip.</strong> Pick the days you like the look of, from this trip or any other, ' +
      'and see them together on one page with my verdicts and tips.</p>' +
      '<p class="builder-actions"><button type="button" class="add-all"></button> ' +
      '<a class="see-trip" href="/my-trip/">See my trip</a></p>';
    // Map-first pages keep this lower down, in #builder-slot.
    var slot = document.getElementById('builder-slot');
    var anchor = document.querySelector('main .ad-note') || document.querySelector('main .facts');
    if (slot) slot.appendChild(bar);
    else if (anchor) anchor.parentNode.insertBefore(bar, anchor.nextSibling);
    var allBtn = bar.querySelector('.add-all');

    function refreshBar() {
      var all = buttons.every(function (b) { return has(b[0]); });
      allBtn.textContent = all ? 'Remove every day on this page' : '+ Add every day on this page';
      allBtn.dataset.all = all ? '1' : '';
    }
    allBtn.addEventListener('click', function () {
      var removing = allBtn.dataset.all === '1';
      var list = load();
      buttons.forEach(function (b) {
        var i = list.indexOf(b[0]);
        if (removing && i !== -1) list.splice(i, 1);
        if (!removing && i === -1) list.push(b[0]);
        setButton(b[1], !removing);
      });
      save(list);
      refreshBar();
    });
    refreshBar();
  }

  var slug = location.pathname.split('/').filter(Boolean)[0] || '';
  addNavLink();
  if (TRIPS.some(function (t) { return t[0] === slug; })) enhanceTripPage(slug);
  updateNav();

  // Shared with the My trip page.
  window.ProvenRoutes = { KEY: KEY, TRIPS: TRIPS, load: load, save: save, dayKeys: dayKeys };
})();
