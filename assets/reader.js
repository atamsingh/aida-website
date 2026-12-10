/* "Read as: Human / AI agent" switch in the footer.
   Shows the page's plain-text version (index.md) in place of the page, so a
   person can see exactly what an AI agent reads. Agents themselves never need
   this script: they follow the link, the <link rel="alternate"> or /llms.txt. */
(function () {
  var box = document.querySelector('.reader');
  var main = document.getElementById('main');
  if (!box || !main || !window.fetch) return;

  var opts = box.querySelectorAll('.reader-opt');
  var view = null;

  function mark(mode) {
    for (var i = 0; i < opts.length; i++) {
      var on = opts[i].getAttribute('data-view') === mode;
      opts[i].classList.toggle('is-on', on);
      if (on) opts[i].setAttribute('aria-current', 'true'); else opts[i].removeAttribute('aria-current');
    }
  }

  function showHuman() {
    if (view) { view.parentNode.removeChild(view); view = null; }
    main.hidden = false;
    mark('human');
    window.scrollTo(0, 0);
  }

  function showAgent(link) {
    if (view) { window.scrollTo(0, 0); return; }
    fetch(link.getAttribute('href'))
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (text) {
        view = document.createElement('section');
        view.className = 'agent-view';
        view.innerHTML = '<div class="wrap"><div class="agent-bar"><p class="eyebrow">What an AI agent reads on this page</p>' +
          '<button type="button" class="btn btn-small">Back to the page</button></div><pre tabindex="0"></pre></div>';
        view.querySelector('pre').textContent = text;
        view.querySelector('button').addEventListener('click', showHuman);
        main.parentNode.insertBefore(view, main);
        main.hidden = true;
        mark('agent');
        window.scrollTo(0, 0);
      })
      .catch(function () { window.location.href = link.href; });
  }

  box.addEventListener('click', function (e) {
    var link = e.target.closest ? e.target.closest('.reader-opt') : null;
    if (!link) return;
    e.preventDefault();
    if (link.getAttribute('data-view') === 'agent') showAgent(link); else showHuman();
  });
})();
