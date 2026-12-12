/* Russ with Love — reviews carousel and request form. No tracking, no cookies. */
(function () {
  'use strict';
  document.documentElement.classList.add('js');

  /* Reviews: show a compact part of each review and expand it on demand. */
  var track = document.getElementById('rv-track');
  if (track) {
    var toggles = track.querySelectorAll('.rv-toggle');
    var fit = function () {
      toggles.forEach(function (btn) {
        var text = document.getElementById(btn.getAttribute('aria-controls'));
        if (btn.getAttribute('aria-expanded') === 'true') return;
        btn.hidden = text.scrollHeight <= text.clientHeight + 2;
      });
    };
    toggles.forEach(function (btn) {
      var more = btn.textContent, less = btn.getAttribute('data-less');
      btn.addEventListener('click', function () {
        var open = btn.getAttribute('aria-expanded') !== 'true';
        var text = document.getElementById(btn.getAttribute('aria-controls'));
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
        text.classList.toggle('open', open);
        btn.textContent = open ? less : more;
      });
    });
    fit();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    window.addEventListener('resize', fit);

    var nav = document.querySelector('.rv-nav');
    if (nav) {
      var prev = nav.querySelector('.rv-prev'), next = nav.querySelector('.rv-next');
      var step = function (dir) {
        var card = track.querySelector('.rv');
        var gap = parseFloat(getComputedStyle(track).columnGap) || 0;
        var w = card ? card.getBoundingClientRect().width + gap : track.clientWidth;
        var n = Math.max(1, Math.floor(track.clientWidth / w));
        track.scrollBy({ left: dir * n * w, behavior: 'smooth' });
      };
      var state = function () {
        var max = track.scrollWidth - track.clientWidth - 2;
        nav.hidden = max <= 0;
        prev.disabled = track.scrollLeft <= 2;
        next.disabled = track.scrollLeft >= max;
      };
      prev.addEventListener('click', function () { step(-1); });
      next.addEventListener('click', function () { step(1); });
      track.addEventListener('scroll', state, { passive: true });
      window.addEventListener('resize', state);
      state();
    }
  }

  /* Request form: send to the school's Google script without leaving the page. */
  var form = document.getElementById('request');
  if (form && window.fetch && window.URLSearchParams) {
    var status = form.querySelector('.form-status');
    var button = form.querySelector('button[type=submit]');
    var label = button.textContent;
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      if (!form.reportValidity()) return;
      button.disabled = true;
      button.textContent = form.getAttribute('data-sending');
      status.textContent = '';
      status.className = 'form-status';
      fetch(form.action, { method: 'POST', body: new URLSearchParams(new FormData(form)) })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          if (!data || !data.ok) throw new Error('not ok');
          form.reset();
          form.classList.add('sent');
          status.textContent = form.getAttribute('data-ok');
          status.className = 'form-status ok';
          status.focus && status.setAttribute('tabindex', '-1');
          status.focus && status.focus();
        })
        .catch(function () {
          status.textContent = form.getAttribute('data-err');
          status.className = 'form-status err';
        })
        .then(function () {
          button.disabled = false;
          button.textContent = label;
        });
    });
  }
})();
