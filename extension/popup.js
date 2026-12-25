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

// Reports query only the existing local Learning OS service.
const reportStatus=document.querySelector("#reportStatus"), ranking=document.querySelector("#ranking");
let reportBusy=false;
function downloadReport(data,filename,type){
  const url=URL.createObjectURL(new Blob([data],{type}));
  const a=document.createElement("a");
  a.href=url;a.download=filename;document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
}
async function getReport(kind){
  if(reportBusy)return;
  reportBusy=true;
  const buttons=["progress","json","csv"].map(id=>document.getElementById(id));
  buttons.forEach(b=>b.disabled=true);
  reportStatus.textContent="取得中…";
  try{
    if(kind==="csv"){
      const response=await fetch(base+"/pingt/ccna/csv",{signal:AbortSignal.timeout(10000)});
      if(!response.ok)throw Error("HTTP "+response.status);
      downloadReport(await response.arrayBuffer(),"pingt-ccna.csv","text/csv;charset=utf-8");
    }else{
      const report=await request("/pingt/ccna");
      if(kind==="json")downloadReport(JSON.stringify(report,null,2),"pingt-ccna.json","application/json");
      ranking.replaceChildren();
      const topicRanking=document.querySelector("#topicRanking");
      topicRanking.replaceChildren();
      for(const [target, rows] of [[ranking,report.categories],[topicRanking,report.topics.slice(0,10)]]){
      for(const row of rows){
        const li=document.createElement("li");
        li.textContent=row.label+"：誤答 "+row.incorrect+"/"+row.attempts+"、正答率 "+row.accuracy_pct+"%"+(row.low_sample?"（5件未満）":"");
        target.append(li);
      }}
      if(kind==="progress"){
        reportStatus.textContent=report.attempts===0?"CCNAの本人記録がまだありません。":report.attempts+"件・正答率 "+report.accuracy_pct+"%（誤答数順、未記録分は対象外）";
        return;
      }
    }
    reportStatus.textContent="保存ダイアログまたはダウンロード履歴を確認してください";
  }catch(err){reportStatus.textContent="取得失敗："+err.message+"。Learning OSのローカルサーバーを確認してください。"}
  finally{reportBusy=false;buttons.forEach(b=>b.disabled=false);}
}
document.querySelector("#progress").onclick=()=>getReport("progress");
document.querySelector("#json").onclick=()=>getReport("json");
document.querySelector("#csv").onclick=()=>getReport("csv");
