/* The static page keeps every transcript and WAV link available without scripting. */
(() => {
  const section = document.querySelector('#synthesis');
  const sets = [...section.querySelectorAll('.synth-set')];
  const links = [...section.querySelectorAll('.synth-sets a')];
  const remembered = new Map();
  let current;

  const picker = document.createElement('div');
  picker.className = 'synth-picker';
  picker.innerHTML = '<label for="synth-choice">Example</label><select id="synth-choice"></select>' +
    '<div class="synth-step"><button type="button">Previous</button><button type="button">Next</button></div>';
  const select = picker.querySelector('select');
  const [previous, next] = picker.querySelectorAll('button');
  section.querySelector('.synth-sets').after(picker);

  function show(article) {
    if (article === current) return;
    const set = article.closest('.synth-set');
    const examples = [...set.querySelectorAll('.synth-example')];
    if (current) {
      for (const player of current.querySelectorAll('audio')) {
        player.pause();
        player.removeAttribute('src');
        player.load();
        player.remove();
      }
      current.querySelectorAll('.synth-wav').forEach(link => { link.hidden = false; });
      current.hidden = true;
    }
    if (!current || current.parentElement !== set) {
      sets.forEach(group => { group.hidden = group !== set; });
      links.forEach(link => {
        if (link.hash === '#' + set.id) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      });
      select.replaceChildren(...examples.map((example, i) => {
        const text = example.querySelector('.synth-target').textContent;
        const excerpt = text.length > 64 ? text.slice(0, 64) + '…' : text;
        return new Option((i + 1) + ' / ' + examples.length + ' · ' + excerpt, example.id);
      }));
      examples.forEach(example => { example.hidden = example !== article; });
    }
    current = article;
    article.hidden = false;
    remembered.set(set, article);
    select.value = article.id;
    previous.disabled = article === examples[0];
    next.disabled = article === examples[examples.length - 1];
    for (const link of article.querySelectorAll('.synth-wav')) {
      const audio = document.createElement('audio');
      audio.controls = true;
      audio.preload = 'metadata';
      audio.src = link.getAttribute('href');
      audio.setAttribute('aria-label', link.getAttribute('aria-label'));
      audio.addEventListener('error', () => { link.hidden = false; });
      link.hidden = true;
      link.after(audio);
    }
  }

  function choose(article, bookmark = article.id) {
    show(article);
    history.replaceState(null, '', '#' + bookmark);
  }

  links.forEach((link, i) => {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      const set = sets[i];
      choose(remembered.get(set) || set.querySelector('.synth-example'), set.id);
    });
  });
  select.addEventListener('change', () => choose(document.getElementById(select.value)));
  previous.addEventListener('click', () => choose(current.previousElementSibling));
  next.addEventListener('click', () => choose(current.nextElementSibling));
  function fromHash() {
    const target = document.getElementById(location.hash.slice(1));
    if (target?.classList.contains('synth-example')) show(target);
    else if (target?.classList.contains('synth-set')) show(target.querySelector('.synth-example'));
    else if (!current) show(sets[0].querySelector('.synth-example'));
  }
  fromHash();
  window.addEventListener('hashchange', fromHash);
})();
