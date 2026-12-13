(() => {
  const toolbar = document.querySelector('.ui-program-toolbar');
  if (!toolbar) return;
  const query = document.getElementById('program-query');
  const available = document.getElementById('program-downloadable');
  const platform = document.getElementById('program-platform');
  const reset = document.getElementById('program-reset');
  const results = document.getElementById('program-results');
  const empty = document.getElementById('program-empty');
  const cards = [...document.querySelectorAll('main .directory-card, main .en-product-card')];
  const normalize = value => value.toLowerCase().normalize('NFKD')
    .replace(/[\u064b-\u065f\u0670]/g, '').replace(/[أإآ]/g, 'ا').trim();
  const english = document.documentElement.lang === 'en';
  results.setAttribute('role', 'status');
  query.dir = 'auto';
  for (const card of cards) {
    const heading = card.querySelector('h2,h3');
    const links = [...card.querySelectorAll('a[href*="/releases/download/"]')];
    const tags = links.map(a => a.pathname.split('/releases/download/')[1].split('/')[0]);
    const facts = [];
    if (!english) {
      const systems = (card.dataset.platforms || '').split(/\s+/);
      if (systems.includes('windows')) facts.push('Windows');
      if (systems.includes('android')) facts.push(systems.includes('8+') ? 'Android 8+' : 'Android');
    }
    if (tags.some(tag => /(?:^|[-.])(beta|preview)(?:[-.]|$)/i.test(tag))) {
      facts.push(english ? 'Beta / Preview' : '\u0646\u0633\u062e\u0629 \u062a\u062c\u0631\u064a\u0628\u064a\u0629');
    }
    if (heading && facts.length) {
      const row = document.createElement('div');
      row.className = 'release-facts';
      for (const fact of facts) {
        const badge = document.createElement('bdi');
        badge.textContent = fact;
        row.append(badge);
      }
      heading.after(row);
    }
    for (const link of links) {
      link.setAttribute('aria-label', [link.textContent.trim(), heading?.textContent.trim(), 'GitHub Releases'].join(' - '));
    }
  }
  const entries = cards.map(card => ({
    card,
    text: normalize([card.textContent, card.dataset.platforms, card.dataset.search].join(' ')),
    downloadable: Boolean(card.querySelector('a[href*="/releases/download/"]')),
    platforms: (card.dataset.platforms || '').split(/\s+/),
  }));
  const render = () => {
    const terms = normalize(query.value).split(/\s+/).filter(Boolean);
    let count = 0;
    for (const entry of entries) {
      const visible = (!available.checked || entry.downloadable)
        && (!platform || platform.value === 'all' || entry.platforms.includes(platform.value))
        && terms.every(term => entry.text.includes(term));
      entry.card.hidden = !visible;
      count += Number(visible);
    }
    results.textContent = `${count} / ${cards.length}`;
    empty.hidden = count !== 0;
  };
  query.addEventListener('input', render);
  available.addEventListener('change', render);
  platform?.addEventListener('change', render);
  reset.addEventListener('click', () => {
    query.value = '';
    available.checked = false;
    if (platform) platform.value = 'all';
    render();
    query.focus();
  });
  toolbar.hidden = false;
  render();
})();
