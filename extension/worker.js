chrome.runtime.onInstalled.addListener(()=>chrome.contextMenus.create({id:"learn",title:"Learning OS に選択語句を送る",contexts:["selection"]}));
chrome.contextMenus.onClicked.addListener(async(info,tab)=>{
  if(info.menuItemId!=="learn")return;
  // Ping-t records must be entered independently, not copied from the site.
  for(const url of [info.pageUrl,info.frameUrl,tab?.url]){
    if(!url)continue;
    try{
      const host=new URL(url).hostname.toLowerCase();
      if(host==="ping-t.com"||host.endsWith(".ping-t.com"))return;
    }catch{return;}
  }
  if(!info.selectionText)return;
  await chrome.storage.local.set({selection:info.selectionText.slice(0,500)});
  await chrome.action.setBadgeText({text:"NEW"});
});
