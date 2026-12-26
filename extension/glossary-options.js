const $=id=>document.getElementById(id), G=globalThis.Glossary;
let all=[];
async function send(type,props={}){
  const r=await chrome.runtime.sendMessage({type:"glossary:"+type,...props});
  if(!r?.ok)throw Error(r?.error||"拡張機能に接続できません");return r;
}
function status(s){$("status").textContent=s;}
function plain(html){
  // Parse in inert template; only collect text, never attach source markup.
  const t=document.createElement("template");
  t.innerHTML=String(html).replace(/<br\s*\/?\s*>/gi,"\n");
  t.content.querySelectorAll("script,style,iframe,object,img,link").forEach(x=>x.remove());
  return t.content.textContent.trim();
}
function render(){
  const q=G.normalize($("search").value), filtered=all.filter(e=>!q||G.aliases(e.term).some(a=>a.includes(q)));
  $("count").textContent=all.length+"件登録 · "+filtered.length+"件一致（最大50件表示）";
  $("results").replaceChildren();
  for(const e of filtered.slice(0,50)){
    const a=document.createElement("article"), label=document.createElement("strong"), p=document.createElement("p"), edit=document.createElement("button"), del=document.createElement("button");
    label.textContent=e.term+" · "+e.domain+" · "+(e.source==="ai"?"AI生成（未校閲）":e.source);
    p.textContent=e.definition;edit.textContent="修正";del.textContent="削除";
    edit.onclick=()=>{$("editTerm").value=e.term;$("editDomain").value=e.domain;$("editDefinition").value=e.definition;$("editTerm").focus();};
    del.onclick=()=>run(async()=>{if(confirm(e.term+" を辞書から削除しますか？")){await send("delete",{term:e.term,domain:e.domain});await refresh();status("削除しました");}});
    a.append(label,p,edit," ",del);$("results").append(a);
  }
}
async function refresh(){const r=await send("list");all=r.entries;render();return r.settings;}
async function run(fn){try{await fn();}catch(e){status("エラー: "+e.message);}}
$("search").oninput=render;
$("save").onclick=()=>run(async()=>{await send("configure",{domain:$("domain").value,autoAI:$("auto").checked,enabled:$("enabled").checked});status("設定を保存しました");});
$("import").onclick=()=>run(async()=>{
  const files=[...$("files").files];if(!files.length)throw Error("ファイルを選択してください");
  const domain=$("importDomain").value;let input=[],skip=0;
  $("import").disabled=true;
  try{
    for(const f of files){if(f.size>5_000_000)throw Error("ファイルは5MB以下にしてください");const text=await f.text();const selected=domain==="auto"?G.domainForFile(f.name):domain;if(!selected)throw Error(f.name+" の分野を手動で選択してください");const r=G.entriesFromText(text,selected,plain,/\.csv$/i.test(f.name)?",":"\t");input.push(...r.entries);skip+=r.skipped;}
    const r=await send("import",{entries:input});await refresh();status("新規 "+r.added+" / AIからAnkiへ更新 "+r.replaced+" / 重複・対象外 "+(skip+r.skipped)+" / 合計 "+r.total+"件");
  }finally{$("import").disabled=false;}
});
$("edit").onclick=()=>run(async()=>{
  await send("edit",{entry:{term:G.cleanTerm($("editTerm").value),definition:$("editDefinition").value.trim(),domain:$("editDomain").value,source:"manual"}});
  await refresh();status("保存しました");
});
$("export").onclick=()=>{
  const blob=new Blob([JSON.stringify({version:1,entries:all},null,2)],{type:"application/json"});
  const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="learning-os-glossary.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
run(async()=>{const s=await refresh();$("domain").value=s.domain;$("auto").checked=s.autoAI;$("enabled").checked=s.enabled;});
