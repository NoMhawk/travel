/* Proven Routes: the map at the top of each area page.
   Reads the numbered places on the page (li.place with data-lat, data-lng)
   and draws them on Esri's topographic map with Leaflet. Each pin has the
   place's name; tapping it shows a short note and a link to the place below.
   Without JavaScript the numbered list of places still works on its own. */
(function () {
  'use strict';
  var el = document.getElementById('area-map');
  if (!el || !window.L) return;

  var places = Array.prototype.slice.call(document.querySelectorAll('.place[data-lat][data-lng]'));
  if (!places.length) { el.style.display = 'none'; return; }

  var map = L.map(el, { scrollWheelZoom: false, tap: true });
  L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}', {
    maxZoom: 19,
    attribution: 'Tiles &copy; Esri, HERE, Garmin, USGS, NGA and others'
  }).addTo(map);

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
  }

  var pts = [];
  places.forEach(function (li) {
    var n = li.getAttribute('data-n');
    var name = li.getAttribute('data-name') || (li.querySelector('h3') || li).textContent.trim();
    var dir = li.getAttribute('data-label') || 'right';
    var lat = parseFloat(li.getAttribute('data-lat')), lng = parseFloat(li.getAttribute('data-lng'));
    if (isNaN(lat) || isNaN(lng)) return;
    var icon = L.divIcon({ className: 'map-pin', html: '<b>' + esc(n) + '</b>', iconSize: [30, 30], iconAnchor: [15, 15] });
    var m = L.marker([lat, lng], { icon: icon, title: name, keyboard: true }).addTo(map);
    var off = dir === 'top' ? [0, -14] : dir === 'bottom' ? [0, 14] : [dir === 'left' ? -14 : 14, 0];
    m.bindTooltip(esc(name), { permanent: true, direction: dir, offset: off, className: 'map-label', interactive: true });
    var note = li.getAttribute('data-note') || '';
    m.bindPopup('<b>' + esc(n) + '. ' + esc(name) + '</b>' + (note ? '<br>' + esc(note) : '') +
      '<br><a href="#' + li.id + '">Read more</a>');
    pts.push([lat, lng]);
  });

  if (pts.length === 1) map.setView(pts[0], 13);
  else map.fitBounds(pts, { padding: [45, 45], maxZoom: 14 });

  // Highlight the card when someone follows a pin's link.
  el.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#place-"]');
    if (a) map.closePopup();
  });
})();
