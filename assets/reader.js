/* Floating "Human / Machine" switch.
   Machine shows the page's plain-text version (index.md) in place of the page,
   so a person can see exactly what an AI agent reads. Agents themselves never
   need this script: they follow the link, the <link rel="alternate"> or /llms.txt.
   A page opened with #machine in its address starts in the machine view. */
(function () {
  var box = document.querySelector('.reader');
  var main = document.getElementById('main');
  if (!box || !main || !window.fetch) return;

  var opts = box.querySelectorAll('.reader-opt');
  var machine = box.querySelector('[data-view="machine"]');
  var view = null;

  function mark(mode) {
    for (var i = 0; i < opts.length; i++) {
      var on = opts[i].getAttribute('data-view') === mode;
      opts[i].classList.toggle('is-on', on);
      if (on) opts[i].setAttribute('aria-current', 'true'); else opts[i].removeAttribute('aria-current');
    }
  }

  function setHash(on) {
    if (!window.history || !history.replaceState) return;
    history.replaceState(null, '', location.pathname + location.search + (on ? '#machine' : ''));
  }

  function showHuman() {
    if (view) { view.parentNode.removeChild(view); view = null; }
    document.body.classList.remove('is-machine');
    main.hidden = false;
    mark('human');
    setHash(false);
    window.scrollTo(0, 0);
  }

  function showMachine() {
    if (view) { window.scrollTo(0, 0); return; }
    fetch(machine.getAttribute('href'))
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
      .then(function (text) {
        var tokens = Math.max(1, Math.round(text.length / 4 / 100) * 100);
        view = document.createElement('section');
        view.className = 'agent-view';
        view.innerHTML = '<div class="wrap"><p class="agent-bar"></p><pre tabindex="0"></pre></div>';
        view.querySelector('.agent-bar').textContent =
          'What a machine reads on this page · about ' + tokens.toLocaleString() + ' tokens';
        view.querySelector('pre').textContent = text;
        main.parentNode.insertBefore(view, main);
        main.hidden = true;
        document.body.classList.add('is-machine');
        mark('machine');
        setHash(true);
        window.scrollTo(0, 0);
      })
      .catch(function () { window.location.href = machine.href; });
  }

  box.addEventListener('click', function (e) {
    var link = e.target.closest ? e.target.closest('.reader-opt') : null;
    if (!link) return;
    e.preventDefault();
    if (link.getAttribute('data-view') === 'machine') showMachine(); else showHuman();
  });

  if (location.hash === '#machine') showMachine();
})();
