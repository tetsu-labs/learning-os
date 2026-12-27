(() => {
  // Only selected text / an explicitly hovered word; don't collect question pages.
  const host = document.createElement("div");
  host.style.cssText="position:fixed;z-index:2147483647;display:none;";
  const root=host.attachShadow({mode:"closed"});
  const style=document.createElement("style");
  style.textContent="section{box-sizing:border-box;width:min(340px,85vw);max-height:55vh;overflow:auto;padding:12px;background:#fff;color:#172133;border:1px solid #aebccc;border-radius:10px;box-shadow:0 6px 22px #16212b38;font:14px/1.55 system-ui}header{display:flex;gap:8px;justify-content:space-between;align-items:start}strong{overflow-wrap:anywhere}button{font:inherit;cursor:pointer;border:1px solid #c2cbd7;border-radius:5px;background:#f4f7fa;padding:5px 9px;color:#172133}small{color:#53657c}p{margin:7px 0;white-space:pre-wrap;overflow-wrap:anywhere}article+article{border-top:1px solid #e2e7ed;margin-top:8px;padding-top:8px}";
  const box=document.createElement("section"), head=document.createElement("header"), title=document.createElement("strong"), close=document.createElement("button"), body=document.createElement("div");
  close.textContent="閉じる"; close.setAttribute("aria-label","辞書を閉じる"); head.append(title,close); box.append(head,body);root.append(style,box);document.documentElement.append(host);
  let seq=0, lastHover="", timer;
  const hide=()=>{seq++;host.style.display="none";lastHover="";};
  close.onclick=hide;
  function position(x,y){host.style.display="block";host.style.left=Math.max(6,Math.min(x+12,innerWidth-host.offsetWidth-8))+"px";host.style.top=Math.max(6,Math.min(y+12,innerHeight-host.offsetHeight-8))+"px";}
  function message(text){const p=document.createElement("p");p.textContent=text;body.replaceChildren(p);}
  async function query(term,x,y,trigger,ai=false){
    const id=++seq;title.textContent=term;message(ai?"AIに問い合わせ中…":"辞書検索中…");position(x,y);
    try {
      const res=await chrome.runtime.sendMessage({type:ai?"glossary:ai":"glossary:lookup",term,trigger});
      if(id!==seq)return;
      if(!res?.ok)throw Error(res?.error||"辞書未接続");
      if(res.disabled){hide();return;}
      if(!res.matches?.length){
        message("辞書に未登録です。");
        const ask=document.createElement("button");ask.textContent="AIで調べて登録";
        ask.onclick=e=>{if(e.isTrusted)query(term,x,y,trigger,true);};body.append(ask);
      }else{
        body.replaceChildren();
        for(const item of res.matches){
          const card=document.createElement("article"), label=document.createElement("small"), p=document.createElement("p");
          label.textContent=item.term+" · "+item.domain+" · "+(item.source==="ai"?"AI生成（未校閲）":item.source==="anki"?"Anki":"手動");
          p.textContent=item.definition;card.append(label,p);body.append(card);
        }
      }
    }catch(e){if(id===seq){message(e.message);const retry=document.createElement("button");retry.textContent="再試行";retry.onclick=ev=>{if(ev.isTrusted)query(term,x,y,trigger,ai);};body.append(retry);}}
    if(id===seq)position(x,y);
  }
  function acceptable(t){return t && t.length<=100 && !/[\r\n?？。！？]/.test(t) && !t.includes("://");}
  function selection(e){
    if(!e.isTrusted||e.composedPath().includes(host)||e.target?.closest?.("input,textarea,[contenteditable=true]"))return;
    const s=getSelection(),t=s?.toString().trim();
    if(acceptable(t)&&s.rangeCount){const r=s.getRangeAt(0).getBoundingClientRect();query(t,r.right,r.bottom,"selection");}
  }
  document.addEventListener("mouseup",selection);
  document.addEventListener("keyup",e=>{if(e.key==="Escape")hide();else if(e.shiftKey&&e.key.startsWith("Arrow"))selection(e);});
  document.addEventListener("mousedown",e=>{if(!e.composedPath().includes(host))hide();});
  // Alt-hover is deliberately local-only; unknown words never trigger paid AI on hover.
  document.addEventListener("mousemove",e=>{
    clearTimeout(timer);
    if(!e.isTrusted||!e.altKey||e.composedPath().includes(host))return;
    const x=e.clientX,y=e.clientY;
    timer=setTimeout(()=>{
      const r=document.caretRangeFromPoint?.(x,y);
      if(!r||r.startContainer.nodeType!==Node.TEXT_NODE)return;
      const value=r.startContainer.textContent, offset=r.startOffset;
      const seg=new Intl.Segmenter("ja",{granularity:"word"}).segment(value).containing(Math.min(offset,value.length-1));
      // ASCII technical words preserve hyphens / slash / dots as part of term.
      const match=[...value.matchAll(/[A-Za-z0-9][A-Za-z0-9_.\/-]*/g)].find(m=>offset>=m.index&&offset<m.index+m[0].length);
      const term=match?.[0]||(seg?.isWordLike?seg.segment:"");
      if(acceptable(term)&&term!==lastHover){lastHover=term;query(term,x,y,"hover");}
    },250);
  });
})();
