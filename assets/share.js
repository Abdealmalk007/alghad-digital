"use strict";
/* Universal sharing. No SDKs, tracking, external requests before a visitor clicks. */
(() => {
  if (window.__alghadUniversalShare) return;
  window.__alghadUniversalShare = true;
  const en = document.documentElement.lang.toLowerCase().startsWith("en");
  const L = en ? {
    share:"Share", page:"Share this page", news:"Share news", options:"Sharing options",
    copy:"Copy link", copied:"Link copied", copyManual:"Select and copy the link",
    close:"Close", more:"More options", rail:"Share this app", native:"Share on device", networks:"Open accounts and platforms", youtube:"Open YouTube", other:"Available apps depend on your device. You can always copy the link."
  } : {
    share:"مشاركة", page:"مشاركة هذه الصفحة", news:"مشاركة الخبر", options:"خيارات المشاركة",
    copy:"نسخ الرابط", copied:"تم نسخ الرابط", copyManual:"حدد الرابط وانسخه",
    close:"إغلاق", more:"خيارات إضافية", rail:"مشاركة هذا التطبيق", native:"المشاركة عبر الجهاز", networks:"فتح الحسابات والمنصات", youtube:"فتح يوتيوب", other:"تختلف تطبيقات المشاركة حسب جهازك. وتقدر دائمًا تنسخ الرابط."
  };
  const origin = "https://alghad.digital";
  let dialog, active, status, copyField;
  const cardSelector = [
    ".product-card[data-id]",".pre-product-card[data-prerender-product]",
    ".en-product-card",".pre-release-card",".en-release-card",".showcase-release[data-release-id]",".v6-card",".v6-release-row",
    ".directory-card",".tool-card",".hub-card",".hub-ms-row",".external-software-source",
    ".news-stream-row",".editorial-story",".news-article",".en-news-card",".pre-news-row",".top5-story"
  ].join(",");
  const newsSelector=".news-stream-row,.editorial-story,.news-article,.en-news-card,.pre-news-row,.top5-story";
  const headingSelector=".news-stream-headline,.card-title,.pre-product-title,h2,h3,.v6-release-name,.hub-ms-row strong";
  function node(tag, cls, title) {
    const el=document.createElement(tag);
    if(cls)el.className=cls;
    if(title!==undefined)el.textContent=title;
    return el;
  }
  const svgParts = {
    facebook:[["path","M14 22v-8h3l.5-3H14V9c0-1 .4-1.5 1.8-1.5h2V4.3a23 23 0 0 0-2.7-.2c-2.9 0-4.8 1.7-4.8 4.8V11H7v3h3.3v8Z"]],
    x:[["path","M3 3h4.7l5 7L19 3h2l-7.4 8.5L21.5 21h-4.7l-5.6-7.4L4.6 21H2.5l7.7-8.9L3 3Zm3 1.6 11.7 14.8h1.5L7 4.6H6Z"]],
    telegram:[["path","M21.2 3.1 2.6 10.5c-.9.3-1 1.1-.1 1.4l4.7 1.5 1.9 5.7c.3.8.9 1 1.5.4l2.7-2.6 4.6 3.5c.8.6 1.6.3 1.8-.8l3.1-15.4c.2-1.1-.4-1.6-1.6-1.1ZM8.3 13l10.4-6.4-8.6 8-.7 3.1Z"]],
    whatsapp:[["path","M12 2.3a9.4 9.4 0 0 0-8.1 14.1L2.5 21.6l5.3-1.4A9.4 9.4 0 1 0 12 2.3Zm0 17.2a7.7 7.7 0 0 1-3.8-1l-.3-.1-3.1.8.8-3-.2-.4A7.7 7.7 0 1 1 12 19.5Zm4.1-5.7-1.6-.8c-.3-.1-.5-.1-.7.2l-.7.9c-.1.2-.3.2-.6.1a6.7 6.7 0 0 1-3-2.6c-.2-.3-.1-.4.1-.6l.5-.6c.2-.3.2-.5.1-.7L9.5 8c-.1-.4-.3-.5-.6-.5h-.5c-.3 0-.6.2-.8.5-.3.3-.7.9-.7 1.9 0 1.2.8 2.5 1 2.7 1.4 2 3.2 3.3 5.4 4 .7.2 1.4.2 2 .1.6-.1 1.4-.6 1.5-1.2.2-.6.2-1 .1-1.1 0-.2-.3-.3-.8-.6Z"]],
    share:[["path","M8.5 10.5l7-4m-7 7 7 4"],["circle","5 12 3"],["circle","18.5 5 3"],["circle","18.5 19 3"]],
    copy:[["path","M9 8h10v12H9zM5 16H3V4h12v2"]]
  };
  const rails=[["Facebook","facebook"],["X","x"],["WhatsApp","whatsapp"],["Telegram","telegram"]];
  function icon(key) {
    const ns="http://www.w3.org/2000/svg", svg=document.createElementNS(ns,"svg");
    svg.setAttribute("viewBox","0 0 24 24");svg.setAttribute("aria-hidden","true");
    svg.setAttribute("focusable","false");svg.classList.add("alghad-share-icon");
    const outline=key==="share"||key==="copy";
    svg.setAttribute("fill",outline?"none":"currentColor");
    if(outline){svg.setAttribute("stroke","currentColor");svg.setAttribute("stroke-width","1.75");svg.setAttribute("stroke-linecap","round");svg.setAttribute("stroke-linejoin","round")}
    for(const [tag,data] of svgParts[key]){
      const part=document.createElementNS(ns,tag);
      if(tag==="path"){part.setAttribute("d",data);part.setAttribute("fill-rule","evenodd")}
      else{const [cx,cy,r]=data.split(" ");part.setAttribute("cx",cx);part.setAttribute("cy",cy);part.setAttribute("r",r)}
      svg.append(part);
    }
    return svg;
  }
  function circle(key){const shape=node("span","alghad-share-circle alghad-share-"+key);shape.append(icon(key));return shape}
  function optionLink(label,destination,key) {
    const a=node("a","alghad-share-option");
    if(key)a.append(circle(key),node("span","alghad-share-name",label));else a.textContent=label;
    a.href=destination;
    if(destination.startsWith("https:")){a.target="_blank";a.rel="noopener noreferrer"}
    return a;
  }
  function addAppRail(h,title,url){
    if(!h||document.querySelector(".alghad-share-dock"))return;
    const u=new URL(url);
    if(u.origin!==origin||!/^\/(?:en\/)?(?:programs\/[a-z0-9-]+|software\/windows\/apps\/[a-z0-9-]+)\/$/.test(u.pathname))return;
    const dock=node("nav","alghad-share-dock");dock.setAttribute("aria-label",L.rail);
    const items=Object.fromEntries(platforms(title,url));
    for(const [label,key] of rails){
      const a=optionLink(label,items[label],key);a.setAttribute("aria-label",label);a.title=label;dock.append(a);
    }
    const b=node("button","alghad-share-button alghad-dock-more");
    b.type="button";b.dataset.shareUrl=url;b.dataset.shareTitle=title;b.title=L.options;
    b.setAttribute("aria-label",L.options);b.setAttribute("aria-haspopup","dialog");b.setAttribute("aria-expanded","false");
    b.append(circle("share"));dock.append(b);
    document.body.classList.add("has-app-share-dock");document.body.append(dock);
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
      const link=card.querySelector(".top5-read[href],.editorial-headline-link[href],.pre-news-link[href],.news-stream-headline a[href],h2 a[href],h3 a[href],a[href]");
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
      button=node("button","alghad-share-button");
      button.append(icon("share"),node("span","",details.label));
      button.type="button";button.setAttribute("aria-haspopup","dialog");
      button.setAttribute("aria-expanded","false");
      if(after){button.classList.add("alghad-page-share");target.after(button)}else target.append(button);
    }
    if(button.hasAttribute("data-static-share"))button.disabled=false;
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
    if(h){const title=h.textContent.trim()||document.title,url=pageUrl();register(h,{title,url,label:L.page},true);addAppRail(h,title,url);}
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
  function networkSection(){
    const section=node("section","alghad-share-networks");
    const label=node("h3","alghad-share-help",L.networks);
    label.id="alghad-share-networks-heading";
    section.setAttribute("aria-labelledby",label.id);
    const grid=node("div","alghad-share-grid");
    // Reuse the published account links rather than keeping a second set of handles.
    const hosts=new Set(["www.facebook.com","x.com","www.instagram.com","www.tiktok.com","t.me"]);
    for(const account of document.querySelectorAll(".alghad-social-links a[href]")){
      const url=new URL(account.href,document.baseURI);
      const name=account.getAttribute("aria-label");
      if(name&&url.protocol==="https:"&&!url.username&&!url.password&&hosts.has(url.host))
        grid.append(optionLink(name+" ↗",url.href));
    }
    // This is a platform shortcut, not a claim that a channel or share endpoint is configured.
    grid.append(optionLink(L.youtube+" ↗","https://www.youtube.com/"));
    section.append(label,grid);
    return section;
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
    const grid=node("div","alghad-share-grid alghad-share-primary");
    const opts=platforms(title,url), targets=Object.fromEntries(opts);
    for(const [label,key] of rails) grid.append(optionLink(label,targets[label],key));
    const cp=node("button","alghad-share-option alghad-share-copy");cp.type="button";
    cp.append(circle("copy"),node("span","alghad-share-name",L.copy));
    cp.addEventListener("click",()=>copy(url));grid.append(cp);
    const more=node("details","alghad-share-more"), moreGrid=node("div","alghad-share-grid");
    more.append(node("summary","",L.more),moreGrid);
    const featured=new Set(rails.map(x=>x[0]));
    for(const [label,destination] of opts)if(!featured.has(label))moreGrid.append(optionLink(label,destination));
    if(typeof navigator.share==="function"){
      const native=node("button","alghad-share-option",L.native);native.type="button";
      native.addEventListener("click",async()=>{try{await navigator.share({title,url});hide()}catch(err){if(err?.name!=="AbortError")status.textContent=L.copyManual}});
      moreGrid.prepend(native);
    }
    copyField=node("input","alghad-share-link");copyField.type="text";copyField.readOnly=true;copyField.hidden=true;copyField.setAttribute("aria-label",L.copy);
    status=node("div","alghad-share-status");status.setAttribute("role","status");status.setAttribute("aria-live","polite");
    more.append(node("p","alghad-share-help",L.other));
    box.append(grid,networkSection(),more,copyField,status);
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
