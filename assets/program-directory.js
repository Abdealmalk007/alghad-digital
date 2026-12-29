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
  query.dir = 'auto';
  for (const card of cards) {
    const heading = card.querySelector('h2,h3');
    const links = [...card.querySelectorAll('a[href*="/releases/download/"]')];
    for (const link of links) {
      link.setAttribute('aria-label', [link.textContent.trim(), heading?.textContent.trim(), 'GitHub Releases'].join(' - '));
    }
  }
  const aliases = new Map([
    ['astool', 'أسطول fleet vehicles مركبات سيارات'],
    ['hr', 'الموارد البشرية شؤون الموظفين human resources'],
    ['masareef', 'مصاريف بلس المقاضي فواتير budget expenses'],
    ['smart-excel', 'تحليل اكسل تحليل إكسل spreadsheet analytics'],
    ['kitchen', 'تصميم مطابخ kitchen cad'],
  ]);
  function keywords(card) {
    const link = card.querySelector('a[href]');
    const slug = card.dataset.product || link?.pathname?.split('/').filter(Boolean).pop();
    return aliases.get(slug) || '';
  }
  const entries = cards.map(card => ({
    card,
    text: normalize([keywords(card), card.textContent, card.dataset.platforms, card.dataset.search].join(' ')),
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
  toolbar.querySelectorAll("input:disabled,button:disabled,select:disabled").forEach(el=>el.disabled=false);
  render();
})();
