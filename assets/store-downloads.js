"use strict";
(() => {
  const mapping=window.AL_GHAD_STORE_LINKS || {};
  if (!Object.keys(mapping).length) return;
  const label=document.documentElement.lang==="en"?"Get it from Microsoft Store":"تنزيل من Microsoft Store";
  function enhance(root) {
    for (const link of root.querySelectorAll('a[href]')) {
      if (link.classList.contains('store-download-cta') || link.previousElementSibling?.classList.contains('store-download-cta')) continue;
      const url=mapping[link.href];
      if (!/^https:\/\/apps\.microsoft\.com\/detail\/[A-Z0-9]{12}$/.test(url || "")) continue;
      const store=document.createElement("a");
      store.className="store-download-cta";store.href=url;store.target="_blank";store.rel="noopener noreferrer";store.textContent=label;
      link.before(store);
    }
  }
  enhance(document);
  const containers=[document.getElementById("catalog"),document.getElementById("release-showcase")].filter(Boolean);
  for (const container of containers) new MutationObserver(()=>enhance(container)).observe(container,{childList:true,subtree:true});
})();
