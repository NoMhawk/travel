/* Proven Routes: the My trip page. Reads the reader's picked days (or a shared
   link), fetches each trip page, and shows the picked days grouped by trip in
   route order, with my verdict for each trip and how I got between them. */
(function () {
  'use strict';
  var PR = window.ProvenRoutes;
  var out = document.getElementById('my-trip');
  var tools = document.getElementById('my-trip-tools');
  if (!PR || !out) return;

  var shared = null;
  var m = location.hash.match(/^#days=(.*)$/);
  if (m) {
    try { shared = decodeURIComponent(m[1]).split(';').filter(Boolean); } catch (e) { shared = null; }
  }

  function picks() { return shared || PR.load(); }
  function slugOf(key) { return key.split('|')[0]; }
  function titleOf(slug) {
    for (var i = 0; i < PR.TRIPS.length; i++) if (PR.TRIPS[i][0] === slug) return PR.TRIPS[i][1];
    return slug;
  }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  var cache = {};
  function getDoc(path) {
    if (!cache[path]) {
      cache[path] = fetch(path).then(function (r) {
        if (!r.ok) throw new Error(path);
        return r.text();
      }).then(function (t) { return new DOMParser().parseFromString(t, 'text/html'); });
    }
    return cache[path];
  }

  // "How I got there" rows from the Plan your route page, keyed "from>to".
  function connections() {
    return getDoc('/plan-your-route/').then(function (doc) {
      var map = {};
      doc.querySelectorAll('tbody tr').forEach(function (tr) {
        var tds = tr.querySelectorAll('td');
        if (tds.length < 3) return;
        var a = tds[0].querySelector('a'), b = tds[1].querySelector('a');
        if (!a || !b) return;
        var s = function (x) { return x.getAttribute('href').replace(/\.\.\//g, '').replace(/\//g, ''); };
        map[s(a) + '>' + s(b)] = tds[2].innerHTML;
      });
      return map;
    }).catch(function () { return {}; });
  }

  function render() {
    var list = picks();
    out.innerHTML = '';
    drawTools(list);
    if (!list.length) {
      out.appendChild(el('div', 'empty-trip',
        '<p><strong>Your trip is empty.</strong> Open any trip, then tap <strong>+ Add to my trip</strong> on the days you like. ' +
        'They\'ll show up here, in order along the coast, with my verdicts and tips.</p>' +
        '<p><a href="/#trips">Browse the trips</a> · <a href="/plan-your-route/">Plan your route</a></p>'));
      return;
    }

    // Group by trip, in route order.
    var groups = PR.TRIPS.map(function (t) {
      return { slug: t[0], keys: list.filter(function (k) { return slugOf(k) === t[0]; }) };
    }).filter(function (g) { return g.keys.length; });

    out.appendChild(el('p', 'loading', 'Loading your days…'));

    Promise.all([connections()].concat(groups.map(function (g) {
      return getDoc('/' + g.slug + '/').then(function (doc) { return { g: g, doc: doc }; },
        function () { return { g: g, doc: null }; });
    }))).then(function (res) {
      var conn = res[0];
      out.innerHTML = '';
      var seen = {}, total = 0, prev = null, tripCount = 0;
      var TAS = ['hobart-bruny-mt-field', 'tasman-peninsula-port-arthur', 'freycinet-bay-of-fires', 'launceston-cradle-mountain', 'strahan-west-coast'];
      var legKey = function (s) { return TAS.indexOf(s) !== -1 ? 'tasmania' : s; };

      res.slice(1).forEach(function (r) {
        var g = r.g;
        var sec = el('section', 'trip-block');
        sec.appendChild(el('h2', null, '<a href="/' + g.slug + '/">' + titleOf(g.slug) + '</a>'));

        if (prev) {
          var how = conn[prev + '>' + g.slug] || conn[legKey(prev) + '>' + legKey(g.slug)];
          if (legKey(prev) === 'tasmania' && legKey(g.slug) === 'tasmania') how = 'the hire car, on the Tasmania loop.';
          sec.appendChild(el('p', 'leg', '<strong>Getting here from ' + titleOf(prev) + ':</strong> ' +
            (how || 'see <a href="/plan-your-route/">Plan your route</a>, or this trip\'s "Getting there and away" section.')));
        }

        if (!r.doc) {
          sec.appendChild(el('p', null, 'This trip couldn\'t be loaded. <a href="/' + g.slug + '/">Open it here.</a>'));
          out.appendChild(sec); prev = g.slug; tripCount++; return;
        }

        var verdict = r.doc.querySelector('main .verdict');
        if (verdict) sec.appendChild(document.importNode(verdict, true));

        var days = Array.prototype.slice.call(r.doc.querySelectorAll('main .day'));
        var keys = PR.dayKeys(g.slug, days);
        var shown = 0;
        days.forEach(function (day, i) {
          if (g.keys.indexOf(keys[i]) === -1) return;
          // The Tasmania loop and its area pages share days: show each day once.
          var h3 = day.querySelector('h3');
          var sig = keys[i].split('|')[1] + '|' + (h3 ? h3.lastChild.textContent.trim() : '');
          if (seen[sig]) return;
          seen[sig] = true;
          var copy = document.importNode(day, true);
          if (!shared) {
            var rm = el('button', 'remove-day', 'Remove');
            rm.type = 'button';
            rm.addEventListener('click', function () {
              PR.save(PR.load().filter(function (k) { return k !== keys[i]; }));
              render();
            });
            copy.insertBefore(rm, copy.querySelector('h3').nextSibling);
          }
          sec.appendChild(copy);
          shown++;
        });
        if (!shown) return;
        total += shown;
        tripCount++;
        var more = el('p', 'trip-more', '<a href="/' + g.slug + '/">Costs, where I stayed and weather plan B for ' + titleOf(g.slug) + ' →</a>');
        sec.appendChild(more);
        out.appendChild(sec);
        prev = g.slug;
      });

      var summary = document.getElementById('my-trip-summary');
      if (summary) summary.textContent = total + (total === 1 ? ' day' : ' days') + ' across ' +
        tripCount + (tripCount === 1 ? ' trip' : ' trips') + '.';
    });
  }

  function drawTools(list) {
    tools.innerHTML = '';
    if (shared) {
      var p = el('p', 'shared-note', '<strong>This is a trip someone shared with you.</strong> ');
      var keep = el('button', null, 'Save it as my trip');
      keep.type = 'button';
      keep.addEventListener('click', function () {
        PR.save(shared.slice());
        shared = null;
        history.replaceState(null, '', location.pathname);
        render();
      });
      p.appendChild(keep);
      tools.appendChild(p);
    }
    if (!list.length) return;
    tools.appendChild(el('p', null, '<span id="my-trip-summary"></span>'));
    var row = el('p', 'builder-actions');
    var share = el('button', null, 'Copy a link to this trip');
    share.type = 'button';
    share.addEventListener('click', function () {
      var url = location.origin + location.pathname + '#days=' + encodeURIComponent(list.join(';'));
      var done = function () { share.textContent = 'Link copied'; setTimeout(function () { share.textContent = 'Copy a link to this trip'; }, 2000); };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { prompt('Copy this link:', url); });
      else prompt('Copy this link:', url);
    });
    var print = el('button', null, 'Print or save as PDF');
    print.type = 'button';
    print.addEventListener('click', function () { window.print(); });
    row.appendChild(share); row.appendChild(document.createTextNode(' ')); row.appendChild(print);
    if (!shared) {
      var clear = el('button', 'clear-trip', 'Start again');
      clear.type = 'button';
      clear.addEventListener('click', function () {
        if (confirm('Remove every day from your trip?')) { PR.save([]); render(); }
      });
      row.appendChild(document.createTextNode(' ')); row.appendChild(clear);
    }
    tools.appendChild(row);
  }

  render();
})();
