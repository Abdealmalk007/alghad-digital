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
  const entries = cards.map(card => ({
    card,
    text: normalize(card.textContent),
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
