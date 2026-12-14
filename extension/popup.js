const form=document.querySelector("#form"),status=document.querySelector("#status"),base="http://127.0.0.1:8000/api/v2";
const retry=document.querySelector("#retry"),submit=form.querySelector("button");
async function request(path,body){const r=await fetch(base+path,body===undefined?{signal:AbortSignal.timeout(10000)}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body),signal:AbortSignal.timeout(10000)});if(!r.ok)throw Error("HTTP "+r.status+" "+await r.text());return r.json()}
let busy=false;
async function run(create){
 if(busy)return;busy=true;submit.disabled=retry.disabled=true;
 try {
  let {pendingCapture:item}=await chrome.storage.local.get("pendingCapture");
  if(item && create){status.textContent="未送信記録があります。先に再送してください";return}
  if(!item && !create){status.textContent="未送信記録はありません";return}
  if(!item){
   const d=Object.fromEntries(new FormData(form));d.name=d.name.trim();
   if(!d.name)throw Error("語句を入力してください");
   item={...d,concept_id:crypto.randomUUID(),event_id:crypto.randomUUID(),timestamp:new Date().toISOString()};
   await chrome.storage.local.set({pendingCapture:item});
  }
  await deliver(item,request);
  await chrome.storage.local.remove("pendingCapture");
  const {selection}=await chrome.storage.local.get("selection");
  if(selection===item.name){await chrome.storage.local.remove("selection");await chrome.action.setBadgeText({text:""});}
  status.textContent="保存しました";
 }catch(err){status.textContent="保存未完了。未送信記録を再送してください: "+err.message}
 finally{busy=false;submit.disabled=retry.disabled=false}
}
chrome.storage.local.get(["selection","pendingCapture"]).then(({selection,pendingCapture})=>{
 if(selection)form.elements.name.value=selection;
 if(pendingCapture)status.textContent="未送信記録があります: "+pendingCapture.name;
});
form.onsubmit=e=>{e.preventDefault();run(true)};
retry.onclick=()=>run(false);
