const G = globalThis.Glossary;
const DICT = "glossaryEntriesV1", SETTINGS = "glossarySettingsV1";
const limit = 10000;
let queue = Promise.resolve();
const inFlight = new Map();
const locked = fn => {
  const job = queue.then(fn);
  queue = job.catch(()=>{});
  return job;
};
const settings = async () => {
  const s = (await chrome.storage.local.get(SETTINGS))[SETTINGS] || {};
  return {domain:G.domains.includes(s.domain)?s.domain:"ccna", autoAI:s.autoAI===true, enabled:s.enabled!==false};
};
const entries = async () => (await chrome.storage.local.get(DICT))[DICT] || [];
function validEntry(e) {
  return e && G.domains.includes(e.domain) && G.validTerm(e.term) && typeof e.definition==="string" &&
    e.definition.trim() && e.definition.length<=2500 && ["anki","ai","manual"].includes(e.source);
}
async function saveEntries(input) {
  if (!Array.isArray(input) || input.length>limit || !input.every(validEntry)) throw Error("辞書データが不正です");
  return locked(async()=>{
    const result=G.merge(await entries(),input);
    if(result.entries.length>limit) throw Error("辞書の上限（10,000語）に達しました");
    await chrome.storage.local.set({[DICT]:result.entries});
    return {added:result.added,replaced:result.replaced,skipped:result.skipped,total:result.entries.length};
  });
}
async function requestAI(term, domain) {
  const key=domain+"|"+G.normalize(term);
  if(inFlight.has(key)) return inFlight.get(key);
  if(inFlight.size>=3) throw Error("AI問い合わせが混雑しています。少し待ってください");
  const job=(async()=>{
    const first=G.lookupDomain(await entries(),term,domain);
    if(first.length) return {matches:first,cached:true};
    const r=await fetch("http://127.0.0.1:8000/api/v2/glossary/define",{
      method:"POST",headers:{"Content-Type":"application/json","X-Learning-OS-Glossary":"1"},
      body:JSON.stringify({term,domain}),signal:AbortSignal.timeout(60000)
    });
    if(!r.ok) {
      if(r.status===503) throw Error("AI未設定です。辞書設定でChatGPTに接続してください");
      if(r.status===401||r.status===403) throw Error("ChatGPT認証・利用許可を確認してください");
      if(r.status===429) throw Error("問い合わせ上限です。少し待ってください");
      throw Error("AI問い合わせに失敗しました (HTTP "+r.status+")");
    }
    const {definition}=await r.json();
    const item={term,domain,definition,source:"ai"};
    if(!validEntry(item)) throw Error("AI回答が不正です。登録していません");
    await saveEntries([item]);
    return {matches:G.lookupDomain(await entries(),term,domain),cached:false};
  })();
  inFlight.set(key,job);
  try{return await job;}finally{inFlight.delete(key);}
}
function senderKind(sender) {
  if(sender.id!==chrome.runtime.id) return "";
  try {
    const u=new URL(sender.url||"");
    if(u.protocol==="chrome-extension:" && u.hostname===chrome.runtime.id) return "extension";
    if(sender.tab && u.protocol==="https:" && (u.hostname==="ping-t.com"||u.hostname.endsWith(".ping-t.com"))) return "pingt";
  } catch {}
  return "";
}
async function handle(msg, sender) {
  const kind=senderKind(sender);
  if(!kind) throw Error("許可されていない送信元です");
  const s=await settings();
  if(msg.type==="glossary:settings") return {settings:s};
  if(msg.type==="glossary:lookup" || msg.type==="glossary:ai") {
    if(kind==="pingt"&&!s.enabled) return {disabled:true,matches:[]};
    if(typeof msg.term!=="string" || !G.validTerm(msg.term)) throw Error("語句だけを選択してください（100文字以内）");
    const term=G.cleanTerm(msg.term), domain=s.domain;
    const matches=G.lookupDomain(await entries(),term,domain);
    if(matches.length) return {matches,cached:true,term,domain};
    // Automatic lookup only for a user-selected term, and only after opt-in.
    if(msg.type==="glossary:ai" || (s.autoAI && msg.trigger==="selection")) {
      return {...await requestAI(term,domain),term,domain};
    }
    return {matches:[],term,domain};
  }
  if(kind!=="extension") throw Error("設定操作は拡張機能内で行ってください");
  if(["glossary:authStatus","glossary:authStart","glossary:authSignout"].includes(msg.type)) {
    const action={"glossary:authStatus":"status","glossary:authStart":"start","glossary:authSignout":"signout"}[msg.type];
    const r=await fetch("http://127.0.0.1:8000/api/v2/glossary/auth/"+action,{
      method:"POST",headers:{"X-Learning-OS-Glossary":"1"},signal:AbortSignal.timeout(25000)
    });
    if(!r.ok) throw Error("ChatGPT接続操作に失敗しました (HTTP "+r.status+")");
    return await r.json();
  }
  if(msg.type==="glossary:import") return saveEntries(msg.entries);
  if(msg.type==="glossary:list") return {entries:await entries(),settings:s};
  if(msg.type==="glossary:configure") {
    if(!G.domains.includes(msg.domain)) throw Error("分野が不正です");
    await chrome.storage.local.set({[SETTINGS]:{domain:msg.domain,autoAI:msg.autoAI===true,enabled:msg.enabled!==false}});
    return {ok:true};
  }
  if(msg.type==="glossary:edit") {
    const e=msg.entry;
    if(!validEntry(e)||e.source!=="manual") throw Error("語句・定義を確認してください");
    return locked(async()=>{
      const all=await entries(), k=e.domain+"|"+G.normalize(e.term);
      const next=all.filter(x=>x.domain+"|"+G.normalize(x.term)!==k);
      next.push(e);
      if(next.length>limit) throw Error("辞書の上限です");
      await chrome.storage.local.set({[DICT]:next});return {ok:true};
    });
  }
  if(msg.type==="glossary:delete") {
    if(!G.domains.includes(msg.domain)||!G.validTerm(msg.term)) throw Error("語句が不正です");
    return locked(async()=>{
      const all=(await entries()).filter(e=>!(e.domain===msg.domain&&G.normalize(e.term)===G.normalize(msg.term)));
      await chrome.storage.local.set({[DICT]:all});return {ok:true};
    });
  }
  throw Error("未対応操作です");
}
chrome.runtime.onMessage.addListener((msg,sender,respond)=>{
  if(!msg||typeof msg.type!=="string"||!msg.type.startsWith("glossary:")) return;
  handle(msg,sender).then(x=>respond({ok:true,...x}),err=>respond({ok:false,error:err.message||"辞書エラー"}));
  return true;
});
