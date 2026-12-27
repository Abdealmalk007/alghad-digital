"use strict";
/* Alghad Digital v2 — static, secure, responsive product catalog */
(function () {
  const data = Array.isArray(window.AL_GHAD_PRODUCTS) ? window.AL_GHAD_PRODUCTS : [];
  const get = id => document.getElementById(id);
  const catalog = get("catalog");
  const search = get("search");
  const filters = get("filters");
  const modal = get("product-modal");
  const modalBody = get("modal-body");
  const modalClose = get("modal-close");
  const menu = get("nav");
  const menuToggle = get("menu-toggle");
  const featured = get("featured-cards");
  const statusNames = {public: "مكتمل", dev: "قريبًا جدًا"};
  let filter = "all";
  let lastFocus = null;

  const escapeHtml = value => String(value == null ? "" : value).replace(/[&<>"']/g, character => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[character]);
  const tx = escapeHtml;
  const urlFor = value => {
    if (typeof value !== "string") return "";
    try {
      const url = new URL(value);
      return url.protocol === "https:" &&
        url.hostname === "github.com" &&
        /^\/Abdealmalk007\/[a-zA-Z0-9._-]+(?:\/releases(?:\/tag\/[a-zA-Z0-9._-]+)?)?$/.test(url.pathname)
        ? value : "";
    } catch (_) { return ""; }
  };
  const isComplete = p => p.status === "public" && !!urlFor(p.github);
  const releases = window.AL_GHAD_DOWNLOADS || {};
  const priority = ["masareef","hr","download","reports","astool","smart-excel","marble","protech-music","care","google-maps-reviews-tracker","stone","quotes","kitchen"];
  const readiness = p => {
    const entry=releases[p.id]||{}, state=String(p.displayStatus||"");
    if (!((entry.files||[]).length || String(p.release||entry.release||"").startsWith("https://github.com/"))) return 3;
    const preview=entry.channel==="preview" || /beta|preview|تجريب/i.test(state+" "+(p.releaseLabel||""));
    return !preview ? 0 : state==="مكتمل" ? 1 : 2;
  };
  const position = p => priority.includes(p.id) ? priority.indexOf(p.id) : 999;
  const featuredIds = (catalog.dataset.homeFeatured || "").trim().split(/\s+/).filter(Boolean);
  const featuredRank = id => featuredIds.includes(id) ? featuredIds.indexOf(id) : featuredIds.length;
  const ordered = data.slice().sort((a,b)=>featuredRank(a.id)-featuredRank(b.id)||readiness(a)-readiness(b)||position(a)-position(b)||a.id.localeCompare(b.id));
  const publicPreview = p => {
    const item = releases[p.id];
    return p.status==="public" && item?.channel==="preview" &&
      Array.isArray(item.files) && item.files.some(f=>f.recommended &&
        typeof f.url==="string" &&
        f.url.startsWith("https://github.com/Abdealmalk007/"+item.repository+"/releases/download/"));
  };
  const readinessText = p => publicPreview(p) ? "Beta · نسخة تجريبية" :
    isComplete(p) ? "مستودع منشور" : "قريبًا";
  const tag = p => '<span class="status ' + (isComplete(p) ? 'status-public' : 'status-dev') +
    '"><span class="status-dot" aria-hidden="true"></span>' + readinessText(p) + "</span>";
  const previewFor = p => {
    const path = String(p.preview || "");
    return /^assets\/previews\/[a-z0-9_-]+\.(?:svg|png)$/.test(path) ? path : "favicon.svg";
  };
  const label = p => tx(p.previewAlt || ("صورة توضيحية لبرنامج " + p.title));
  const searchable = p => [p.title,p.english,p.category,p.description,p.keywords,p.version,p.summary,p.features.join(" ")].concat(p.platforms).join(" ").toLocaleLowerCase();
  const matches = (p, term) => {
    const inGroup = filter === "all" ||
      filter === "public" && isComplete(p) ||
      filter === "dev" && !isComplete(p) ||
      filter === "windows" && p.platforms.includes("Windows") ||
      filter === "android" && p.platforms.some(x => x.startsWith("Android"));
    return inGroup && (!term || searchable(p).includes(term));
  };
  function card(p, index) {
    const chips = p.features.slice(0, 2).map(feature => '<li>' + tx(feature) + "</li>").join("");
    return [
      '<article class="product-card neo-card" data-id="', tx(p.id),'" style="--item-index:', index, '">',
      '<div class="card-cover"><img class="card-preview" src="',previewFor(p),'" alt="',label(p),'" loading="lazy" decoding="async" width="960" height="540">',
      '<span class="image-disclaimer">تصميم توضيحي</span><span class="card-top-badge">',tag(p),'</span></div>',
      '<div class="card-main"><div class="card-serial"><span>ALGHAD / ',tx(p.english),'</span><span class="card-serial-number">',String(index+1).padStart(2,"0"),'</span></div>',
      '<span class="card-category">',tx(p.category),'</span>',
      '<h3 class="card-title"><button class="card-title-open" type="button" data-detail="',tx(p.id),'" aria-label="تفاصيل ',tx(p.title),'">',tx(p.title),'</button></h3><p class="card-description">',tx(p.description),'</p>',
      '<ul class="card-highlights">',chips,'</ul>',
      '<div class="card-meta">',p.platforms.map(x=>'<span class="meta-chip" dir="auto">'+tx(x)+'</span>').join(""),
      '<span class="meta-chip">',tx(p.version==="—"?"قيد التحديد":/^v/i.test(p.version)?p.version:"v"+p.version),'</span></div></div>',
      '<div class="card-actions"><button class="program-details" type="button" data-detail="',tx(p.id),'" aria-label="تفاصيل ',tx(p.title),'">تفاصيل</button>',publicPreview(p) ? '' :
        '<span class="card-unavailable">' + (p.status==="public" ? 'التنزيل غير متاح' : 'التنزيل قريبًا') + '</span>',
      '</div></article>'
    ].join("");
  }
  let catalogReady = false, catalogObserver = null;
  function render() {
    catalogReady = true;
    if (catalogObserver) { catalogObserver.disconnect(); catalogObserver = null; }
    const term=(search.value||"").trim().toLocaleLowerCase();
    const matched=ordered.filter(p=>matches(p,term));
    const subset=featuredIds.length && !term && filter==="all" ? matched.slice(0,featuredIds.length) : matched;
    catalog.innerHTML=subset.map(card).join("");
    get("visible-count").textContent=subset.length.toLocaleString("ar-SA");
    get("empty-state").hidden=subset.length>0;
  }
  function openDetails(id) {
    const p=data.find(item=>item.id===id);
    if(!p)return;
    lastFocus=document.activeElement;
    const config=releases[p.id] || {};
    const primary=publicPreview(p) ? config.files.find(f=>f.recommended) : null;
    modalBody.innerHTML=[
      '<div class="modal-hero"><img src="',previewFor(p),'" alt="',label(p),'" width="960" height="540"><span class="modal-image-note">صورة توضيحية للتصميم</span></div>',
      '<div class="modal-content"><div class="modal-breadcrumb"><span>ALGHAD DIGITAL</span><span>/</span><span>',tx(p.category),'</span></div>',
      '<div class="modal-heading"><div><h2 id="modal-title">',tx(p.title),'</h2><p>',tx(p.summary || p.description),'</p></div>',tag(p),'</div>',
      '<p class="modal-description">',tx(p.details),'</p>',
      '<h3 class="modal-section-title">المميزات والخصائص</h3><ul class="modal-features">',
      p.features.map(feature=>'<li><span aria-hidden="true">✓</span>'+tx(feature)+'</li>').join(""),'</ul>',
      '<div class="modal-facts"><span>المنصة: ',tx(p.platforms.join(" / ")),'</span><span>الإصدار: ',tx(p.version),'</span><span>',isComplete(p)?"المصدر منشور على GitHub":"الإطلاق قريبًا جدًا",'</span></div>',
      '<div class="modal-actions">',
      '<a class="button button-secondary program-details" href="programs/',tx(p.id),'/">صفحة البرنامج والتوثيق</a>',
      primary ? '<a class="button button-primary" href="'+tx(primary.url)+'" target="_blank" rel="noopener noreferrer">↓ تنزيل مباشر</a>' :
        '<span class="card-unavailable">التنزيل غير متاح حاليًا</span>',
      '</div><p class="modal-disclaimer">',
      isComplete(p)?
        'تعني علامة «مكتمل» اكتمال رفع المشروع إلى GitHub، وليس اجتياز جميع اختبارات الإنتاج. تحقق من تعليمات الإصدار قبل التثبيت.' :
        'هذا المشروع قيد التطوير ولم يُنشر مستودعه العام بعد.',
      '</p><p class="program-rights">© 2026 ProTech · Alghad Digital. All Rights Reserved — جميع الحقوق محفوظة للمحتوى والأعمال الخاصة. ',
      p.status === 'public' ? 'ترخيص المصدر الحالي: All Rights Reserved. الإصدارات السابقة المنشورة تحت MIT تحتفظ بشروطها الأصلية؛ راجع LICENSE.' : 'هذا البرنامج خاص وقيد التطوير؛ تواصل معنا لطلب ترخيص الاستخدام.',
      '</p></div>'
    ].join("");
    if(typeof modal.showModal==="function")modal.showModal();
    else modal.setAttribute("open","");
    modalClose.focus();
  }
  function closeDetails() {
    if(typeof modal.close==="function")modal.close();
    else modal.removeAttribute("open");
    if(lastFocus&&document.contains(lastFocus)&&typeof lastFocus.focus==="function")lastFocus.focus();
  }
  function renderFeatured(){
    if(!featured||featured.dataset.v4Generic==="true")return;
    const ids=["smart-excel","stone","reports"];
    featured.innerHTML=ids.map((id,index)=>{
      const p=data.find(x=>x.id===id);
      if(!p)return "";
      return '<button class="spotlight-card spotlight-'+tx(id)+'" type="button" data-detail="'+tx(id)+'" aria-label="استعرض '+tx(p.title)+'">'+
        '<span class="spotlight-art"><img src="'+previewFor(p)+'" alt="'+label(p)+'" loading="'+(index?"lazy":"eager")+'" width="960" height="540"></span>'+
        '<span class="spotlight-text"><span class="spotlight-index">0'+(index+1)+' / SELECTED WORK</span>'+
        '<span class="spotlight-name">'+tx(p.title)+'</span>'+
        '<span class="spotlight-sub">'+tx(p.summary||p.description)+'</span>'+
        '<span class="spotlight-open"><span>'+ (publicPreview(p)?"نسخة Beta للتجربة":isComplete(p)?"مستودع منشور":"قريبًا") +'</span><span aria-hidden="true">↗</span></span></span></button>';
    }).join("");
  }
  document.addEventListener("click",event=>{
    const target=event.target.closest("[data-detail]");
    if(target)openDetails(target.dataset.detail);
  });
  modalClose.addEventListener("click",closeDetails);
  modal.addEventListener("click",event=>{if(event.target===modal)closeDetails();});
  modal.addEventListener("close",()=>{
    if(lastFocus&&document.contains(lastFocus))lastFocus.focus();
  });
  search.addEventListener("input",render);
  filters.addEventListener("click",event=>{
    const button=event.target.closest("[data-filter]");
    if(!button)return;
    filter=button.dataset.filter;
    filters.querySelectorAll("[data-filter]").forEach(item=>{
      const active=item===button;
      item.classList.toggle("active",active);
      item.setAttribute("aria-pressed",String(active));
    });
    render();
  });
  get("reset-filters").addEventListener("click",()=>{
    search.value="";
    filters.querySelector('[data-filter="all"]').click();
    search.focus();
  });
  document.addEventListener("keydown",event=>{
    if(event.key!=="/"||event.ctrlKey||event.altKey||event.metaKey||modal.open)return;
    if(["INPUT","TEXTAREA"].includes(document.activeElement.tagName)||document.activeElement.isContentEditable)return;
    event.preventDefault();search.focus();
  });
  menuToggle.addEventListener("click",()=>{
    const opened=menu.classList.toggle("open");
    menuToggle.setAttribute("aria-expanded",String(opened));
  });
  document.addEventListener("keydown",event=>{
    if(event.key==="Escape" && menu.classList.contains("open") && !modal.open &&
       !document.body.classList.contains("sitewide-search-open")) {
      menu.classList.remove("open");
      menuToggle.setAttribute("aria-expanded","false");
      menuToggle.focus({preventScroll:true});
    }
  });
  menu.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{
    menu.classList.remove("open");
    menuToggle.setAttribute("aria-expanded","false");
  }));
  const toggle=get("theme-toggle");
  function setTheme(value) {
    if(window.AlghadTheme){window.AlghadTheme.set(value);}else{document.documentElement.dataset.theme=value;}
    toggle.setAttribute("aria-label",value==="dark"?"تفعيل المظهر الفاتح":"تفعيل المظهر الداكن");
    try{localStorage.setItem("alghad-theme",value);}catch(_){}
  }
  let theme=window.AlghadTheme?.get()||"dark";
  try{theme=localStorage.getItem("alghad-theme")||theme;}catch(_){}
  if(!window.AlghadTheme)setTheme(theme);
  toggle.addEventListener("click",()=>setTheme(document.documentElement.dataset.theme==="dark"?"light":"dark"));
  get("year").textContent=new Date().getFullYear();
  get("stat-apps").textContent=String(data.length).padStart(2,"0");
  get("stat-github").textContent=String(data.filter(isComplete).length).padStart(2,"0");
  const upcoming=get("stat-upcoming");
  if(upcoming)upcoming.textContent=String(data.filter(p=>!isComplete(p)).length).padStart(2,"0");
  renderFeatured();
  // Preserve server-rendered links and avoid rebuilding the offscreen catalog at startup.
  const prerendered = catalog.querySelectorAll("[data-prerender-product]").length === data.length && data.length > 0;
  const deepLink = new URLSearchParams(location.search).has("app");
  if (!prerendered || deepLink || typeof IntersectionObserver !== "function" || search.value) {
    render();
  } else if (!document.querySelector(".approved-quick")) {
    catalogObserver = new IntersectionObserver(entries => {
      if (catalogReady || !entries.some(entry => entry.isIntersecting)) return;
      // Never replace the static link currently focused by a keyboard user.
      if (catalog.contains(document.activeElement)) return;
      render();
    }, {rootMargin:"320px 0px",threshold:0});
    catalogObserver.observe(catalog);
    catalog.addEventListener("focusout", () => {
      if (!catalogReady) requestAnimationFrame(() => {
        if (!catalogReady && !catalog.contains(document.activeElement)) render();
      });
    });
  }
})();
