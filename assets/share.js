"use strict";
/* Universal sharing. No SDKs, tracking, external requests before a visitor clicks. */
(() => {
  if (window.__alghadUniversalShare) return;
  window.__alghadUniversalShare = true;
  const en = document.documentElement.lang.toLowerCase().startsWith("en");
  const L = en ? {
    share:"Share", page:"Share this page", news:"Share news", options:"Sharing options",
    copy:"Copy link", copied:"Link copied", copyManual:"Select and copy the link",
    close:"Close", native:"Share on device", other:"Instagram, TikTok, Snapchat and Messenger: use device sharing or copy the link."
  } : {
    share:"مشاركة", page:"مشاركة هذه الصفحة", news:"مشاركة الخبر", options:"خيارات المشاركة",
    copy:"نسخ الرابط", copied:"تم نسخ الرابط", copyManual:"حدد الرابط وانسخه",
    close:"إغلاق", native:"المشاركة عبر الجهاز", other:"Instagram وTikTok وSnapchat وMessenger: استخدم مشاركة الجهاز أو انسخ الرابط."
  };
  const origin = "https://alghad.digital";
  let dialog, active, status, copyField;
  const cardSelector = [
    ".product-card[data-id]",".pre-product-card[data-prerender-product]",
    ".en-product-card",".pre-release-card",".en-release-card",".showcase-release[data-release-id]",".v6-card",".v6-release-row",
    ".directory-card",".tool-card",".hub-card",".hub-ms-row",".external-software-source",
    ".editorial-story",".news-article",".en-news-card",".pre-news-row",".top5-story"
  ].join(",");
  const newsSelector=".editorial-story,.news-article,.en-news-card,.pre-news-row,.top5-story";
  const headingSelector=".card-title,.pre-product-title,h2,h3,.v6-release-name,.hub-ms-row strong";
  function node(tag, cls, title) {
    const el=document.createElement(tag);
    if(cls)el.className=cls;
    if(title!==undefined)el.textContent=title;
    return el;
  }
  function safeUrl(value) {
    if(!value || typeof value!=="string")return "";
    try {
      const u=new URL(value,document.baseURI);
      if(u.username||u.password)return "";
      if(u.origin===location.origin){
        if(!["http:","https:"].includes(u.protocol))return "";
        return origin+u.pathname+u.search+u.hash;
      }
      return u.protocol==="https:"?u.href:"";
    }catch{return ""}
  }
  function pageUrl() {
    const href=document.querySelector('link[rel="canonical"]')?.getAttribute("href");
    return safeUrl(href)||origin+location.pathname;
  }
  function itemAnchor(card,title){
    if(!card.id){
      let hash=2166136261;
      for(const ch of title.normalize("NFKC").toLowerCase())hash=Math.imul(hash^ch.codePointAt(0),16777619);
      const slug=title.toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"").slice(0,50);
      const base="share-"+(slug||"item")+"-"+(hash>>>0).toString(36);
      let id=base,n=2;while(document.getElementById(id))id=base+"-"+n++;
      card.id=id;
    }
    const u=new URL(pageUrl());u.hash=card.id;return u.href;
  }
  function titleOf(card){
    return (card.querySelector(headingSelector)?.textContent||card.querySelector("strong")?.textContent||"").trim();
  }
  function meta(card){
    const title=titleOf(card);
    if(!title)return null;
    const news=card.matches(newsSelector);
    if(news){
      const link=card.querySelector(".top5-read[href],.editorial-headline-link[href],.pre-news-link[href],h2 a[href],h3 a[href],a[href]");
      const url=safeUrl(link?.getAttribute("href"));
      return url?{title,url,label:L.news}:null;
    }
    // Vendor cards have static first-party metadata for social previews.
    const item=safeUrl(card.dataset.itemShareUrl);
    if(item){
      const detail=new URL(item);
      if(detail.origin===origin && /^\/(?:en\/)?software\/windows\/apps\/[a-z0-9-]+\/$/.test(detail.pathname))
        return {title,url:detail.origin+detail.pathname,label:L.share};
    }
    // Existing software/course anchors are language-specific and stable.
    if(card.matches(".hub-card") && card.id)return {title,url:itemAnchor(card,title),label:L.share};
    // Share article and product detail pages rather than direct installer files.
    const link=card.querySelector("a.program-details[href],h2 a[href],h3 a[href],a[href*='/programs/']");
    const linked=safeUrl(link?.getAttribute("href"));
    if(linked&&new URL(linked).origin===origin&&!/\.(exe|msi|apk|iso|img|zip)$/i.test(new URL(linked).pathname))
      return {title,url:linked,label:L.share};
    const id=card.dataset.v6Priority||card.dataset.prerenderProduct||card.dataset.product||card.dataset.prerenderRelease||card.dataset.releaseId||(card.matches(".product-card")?card.dataset.id:"");
    if(id&&/^[a-z0-9-]+$/.test(id))return {title,url:origin+(en?"/en":"")+"/programs/"+id+"/",label:L.share};
    // Legacy vendor tools and Microsoft edition cards: share the exact site card.
    return {title,url:itemAnchor(card,title),label:L.share};
  }
  function register(target,details,after=false){
    if(!target||!details?.title||!details.url)return;
    let button=after?target.nextElementSibling:target.querySelector(":scope > .alghad-share-button");
    if(!button?.matches(".alghad-share-button")){
      button=node("button","alghad-share-button",details.label);
      button.type="button";button.setAttribute("aria-haspopup","dialog");
      button.setAttribute("aria-expanded","false");
      if(after){button.classList.add("alghad-page-share");target.after(button)}else target.append(button);
    }
    if(button.dataset.shareUrl!==details.url||button.dataset.shareTitle!==details.title){
      button.dataset.shareUrl=details.url;button.dataset.shareTitle=details.title;
      button.setAttribute("aria-label",details.label+": "+details.title);
    }
  }
  let initialHashHandled=false;
  function scan(){
    document.querySelectorAll(cardSelector).forEach(card=>{
      // Cards can contain nested cards; only decorate the leaf.
      if(card.querySelector(cardSelector))return;
      const target=card.querySelector(".hub-actions,.hub-ms-actions,.microsoft-direct-actions,.v6-actions,.card-actions,.pre-product-actions,.en-product-actions,.pre-release-actions,.showcase-release-actions,.brand-card-actions,.directory-actions,.editorial-story-footer,.top5-story-body")||card;
      if(card.matches("a"))register(card,meta(card),true);else register(target,meta(card));
    });
    const h=document.querySelector("main h1,h1");
    if(h)register(h,{title:h.textContent.trim()||document.title,url:pageUrl(),label:L.page},true);
    const modal=document.querySelector("#product-modal");
    const productId=modal?.dataset.currentProduct;
    if(productId&&/^[a-z0-9-]+$/.test(productId))
      register(modal.querySelector(".modal-actions"),{title:modal.querySelector("#modal-title")?.textContent.trim()||productId,url:origin+(en?"/en":"")+"/programs/"+productId+"/",label:L.share});
    if(!initialHashHandled){
      initialHashHandled=true;
      if(location.hash.startsWith("#share-"))document.getElementById(location.hash.slice(1))?.scrollIntoView({block:"start"});
    }
  }
  function platforms(title,url){
    const u=encodeURIComponent(url), t=encodeURIComponent(title), both=encodeURIComponent(title+"\n"+url);
    return [
      ["WhatsApp","https://api.whatsapp.com/send?text="+both],
      ["Telegram","https://t.me/share/url?url="+u+"&text="+t],
      ["X","https://twitter.com/intent/tweet?url="+u+"&text="+t],
      ["Facebook","https://www.facebook.com/sharer/sharer.php?u="+u],
      ["LinkedIn","https://www.linkedin.com/sharing/share-offsite/?url="+u],
      ["Reddit","https://www.reddit.com/submit?url="+u+"&title="+t],
      ["Threads","https://www.threads.net/intent/post?text="+both],
      ["Bluesky","https://bsky.app/intent/compose?text="+both],
      ["Pinterest","https://www.pinterest.com/pin/create/button/?url="+u+"&description="+t],
      ["Tumblr","https://www.tumblr.com/widgets/share/tool?canonicalUrl="+u+"&title="+t],
      [en?"Email":"البريد الإلكتروني","mailto:?subject="+t+"&body="+both],
      ["SMS","sms:?body="+both]
    ];
  }
  function hide(){
    if(!dialog?.open)return;
    if(typeof dialog.close==="function")dialog.close();else dialog.removeAttribute("open");
    if(active){active.setAttribute("aria-expanded","false");active.focus({preventScroll:true});active=null}
  }
  function ensureDialog(){
    if(dialog)return;
    dialog=node("dialog","alghad-share-panel");
    dialog.setAttribute("aria-labelledby","alghad-share-heading");
    dialog.addEventListener("cancel",e=>{e.preventDefault();hide()});
    dialog.addEventListener("click",e=>{if(e.target===dialog)hide()});
    document.body.append(dialog);
  }
  async function copy(url){
    try{
      if(!navigator.clipboard?.writeText)throw Error("Clipboard unavailable");
      await navigator.clipboard.writeText(url);status.textContent=L.copied;
    }catch{
      copyField.hidden=false;copyField.value=url;copyField.focus();copyField.select();
      let done=false;try{done=document.execCommand("copy")}catch{}
      status.textContent=done?L.copied:L.copyManual;
    }
  }
  function show(button){
    const url=safeUrl(button.dataset.shareUrl),title=button.dataset.shareTitle||document.title;
    if(!url)return;
    ensureDialog();
    if(dialog.open)hide();
    active=button;active.setAttribute("aria-expanded","true");
    const box=node("div","alghad-share-content");
    const head=node("div","alghad-share-head"),h=node("h2","",L.options);
    h.id="alghad-share-heading";
    const close=node("button","alghad-share-close",L.close);close.type="button";close.addEventListener("click",hide);
    const shareTitle=node("p","alghad-share-title",title);
    shareTitle.dir="auto";
    head.append(h,close);box.append(head,shareTitle);
    const grid=node("div","alghad-share-grid");
    for(const [label,destination] of platforms(title,url)){
      const a=node("a","alghad-share-option",label);a.href=destination;
      if(destination.startsWith("https:")){a.target="_blank";a.rel="noopener noreferrer"}
      grid.append(a);
    }
    const cp=node("button","alghad-share-option alghad-share-copy",L.copy);cp.type="button";
    cp.addEventListener("click",()=>copy(url));grid.append(cp);
    if(typeof navigator.share==="function"){
      const native=node("button","alghad-share-option",L.native);native.type="button";
      native.addEventListener("click",async()=>{try{await navigator.share({title,url});hide()}catch(err){if(err?.name!=="AbortError")status.textContent=L.copyManual}});
      grid.append(native);
    }
    copyField=node("input","alghad-share-link");copyField.type="text";copyField.readOnly=true;copyField.hidden=true;copyField.setAttribute("aria-label",L.copy);
    status=node("div","alghad-share-status");status.setAttribute("role","status");status.setAttribute("aria-live","polite");
    box.append(grid,node("p","alghad-share-help",L.other),copyField,status);
    dialog.replaceChildren(box);
    if(typeof dialog.showModal==="function")dialog.showModal();else dialog.setAttribute("open","");
    close.focus({preventScroll:true});
  }
  document.addEventListener("click",e=>{
    const button=e.target.closest(".alghad-share-button");
    if(button){e.preventDefault();show(button)}
  });
  document.addEventListener("keydown",e=>{if(e.key==="Escape"&&dialog?.open){e.preventDefault();hide()}});
  let queued=false;
  function scheduleScan(){
    if(queued)return;queued=true;
    requestAnimationFrame(()=>{queued=false;scan()});
  }
  scan();
  new MutationObserver(records=>{
    if(records.some(r=>!dialog?.contains(r.target)&&!r.target.closest?.(".alghad-share-button")&&[...r.addedNodes,...r.removedNodes].some(n=>n.nodeType===1&&!n.matches?.(".alghad-share-button,.alghad-share-panel"))))scheduleScan();
  }).observe(document.body,{childList:true,subtree:true});
})();
