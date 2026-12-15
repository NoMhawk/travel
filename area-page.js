/* Proven Routes: day cards on the area pages.
   Each day becomes a card you tap to open: shut, it shows the first photo
   (or a placeholder), the date, the title and the first line; open, it
   shows every photo for that day and the full text. Runs after site.js,
   so the "Add to my trip" button is already in place. Without JavaScript
   the days simply show in full. */
(function () {
  'use strict';
  if (!document.body.classList.contains('area-page')) return;

  var PH = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 18l5-7 4 5 3-4 6 6H3z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="16.5" cy="7.5" r="1.8" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';

  Array.prototype.forEach.call(document.querySelectorAll('main .day'), function (day, i) {
    var h3 = day.querySelector('h3');
    if (!h3) return;
    var add = day.querySelector('.add-day');
    var imgs = Array.prototype.slice.call(day.querySelectorAll('.photos img'));
    Array.prototype.forEach.call(day.querySelectorAll('.photos'), function (p) { p.parentNode.removeChild(p); });

    var body = document.createElement('div');
    body.className = 'day-body';
    body.id = (day.id || 'day-x' + i) + '-body';
    if (imgs.length) {
      var gallery = document.createElement('div');
      gallery.className = 'day-gallery';
      imgs.forEach(function (img) {
        img.loading = 'lazy';
        var a = document.createElement('a');
        a.href = img.getAttribute('src');
        a.appendChild(img);
        gallery.appendChild(a);
      });
      body.appendChild(gallery);
    }
    Array.prototype.slice.call(day.childNodes).forEach(function (n) {
      if (n !== h3 && n !== add && n !== body) body.appendChild(n);
    });

    var first = body.querySelector('p:not(.tip):not(.todo)');
    var head = document.createElement('div');
    head.className = 'day-head';
    var thumb = imgs.length
      ? '<span class="day-thumb"><img src="' + imgs[0].getAttribute('src') + '" alt="" loading="lazy"></span>'
      : '<span class="day-thumb ph">' + PH + '</span>';
    head.innerHTML = thumb + '<div class="day-titles"></div>' +
      '<span class="day-meta">' + (imgs.length ? imgs.length + (imgs.length > 1 ? ' photos' : ' photo') : 'No photos yet') +
      '<span class="chev" aria-hidden="true"></span></span>';
    var titles = head.querySelector('.day-titles');

    // The heading's text becomes a button, so the card works with a keyboard.
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'day-toggle';
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-controls', body.id);
    while (h3.firstChild) btn.appendChild(h3.firstChild);
    h3.appendChild(btn);
    titles.appendChild(h3);
    if (first) {
      var teaser = document.createElement('p');
      teaser.className = 'day-teaser';
      teaser.textContent = first.textContent;
      titles.appendChild(teaser);
    }

    day.insertBefore(head, day.firstChild);
    if (add) head.appendChild(add);
    day.appendChild(body);
    day.classList.add('day-card');
    body.hidden = true;

    function toggle(open) {
      body.hidden = !open;
      day.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    }
    btn.addEventListener('click', function (e) { e.stopPropagation(); toggle(body.hidden); });
    head.addEventListener('click', function (e) {
      if (e.target.closest('.add-day') || e.target === btn) return;
      toggle(body.hidden);
    });

    // Open a day when someone follows a "read the day" link to it.
    if (day.id && location.hash === '#' + day.id) toggle(true);
    window.addEventListener('hashchange', function () { if (day.id && location.hash === '#' + day.id) toggle(true); });
  });
})();
