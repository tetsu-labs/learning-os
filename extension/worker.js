chrome.runtime.onInstalled.addListener(()=>chrome.contextMenus.create({id:"learn",title:"Learning OS に選択語句を送る",contexts:["selection"]}));
chrome.contextMenus.onClicked.addListener(async(info)=>{if(info.menuItemId==="learn"){await chrome.storage.local.set({selection:info.selectionText.slice(0,500)});await chrome.action.setBadgeText({text:"NEW"});}});

// Dictionary entries are a local, domain-scoped cache. Never overwrite learning events.
importScripts("glossary.js", "glossary-worker.js");
