(() => {
  "use strict";
  const rows = [...document.querySelectorAll("a[data-win10-lang]")];
  if (!rows.length) return;
  const arabic = document.documentElement.lang === "ar";
  const names = {ar:"Arabic",en:"English"};
  const official = new Map(rows.map(a => [a,a.href]));
  let links = {};
  function valid(lang, item) {
    try {
      const u = new URL(item.url);
      return u.origin === "https://software.download.prss.microsoft.com" &&
        u.pathname === "/dbazure/Win10_22H2_"+names[lang]+"_x64v1.iso" &&
        Number(u.searchParams.get("P1")) * 1000 > Date.now()+120000 &&
        Number.isFinite(item.bytes) && item.bytes > 4000000000;
    } catch { return false; }
  }
  function show(a) {
    const lang=a.dataset.win10Lang, item=links[lang];
    if(valid(lang,item)) {
      a.href=item.url;
      a.textContent=(lang==="ar"?"العربية":"English")+" · "+(item.bytes/1e9).toFixed(2)+" GB · ISO";
      return true;
    }
    a.href=official.get(a);
    a.textContent=arabic?(lang==="ar"?"صفحة ISO العربية":"صفحة ISO الإنجليزية"):(lang==="ar"?"Arabic ISO page":"English ISO page");
    return false;
  }
  async function refresh() {
    const r=await fetch("/assets/win10-pro-links.json",{cache:"no-store",credentials:"same-origin"});
    if(!r.ok) throw new Error("Download links unavailable");
    links=await r.json();
    rows.forEach(show);
  }
  const ready=refresh().catch(()=>{});
  for(const a of rows) {
    a.addEventListener("click",async e=>{
      if(show(a)) return;
      e.preventDefault();
      await ready;
      if(!show(a)) {
        try { await refresh(); } catch {}
      }
      if(show(a)) location.assign(a.href);
      else {
        const msg=arabic?"رابط ISO المباشر غير متاح مؤقتًا. اضغط مرة أخرى لفتح صفحة Microsoft الرسمية.":"Direct ISO temporarily unavailable. Click again for the official Microsoft page.";
        if(a.dataset.fallbackReady==="1") location.assign(official.get(a));
        else {a.dataset.fallbackReady="1";a.title=msg;alert(msg);}
      }
    });
  }
})();
