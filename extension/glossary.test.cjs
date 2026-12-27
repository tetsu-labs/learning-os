const test=require("node:test"), assert=require("node:assert/strict"),G=require("./glossary.js");
test("Anki TSV headers, quoted HTML and question filtering",()=>{
 const t='#separator:tab\n#html:true\n#tags column:3\nOSPF（Open Shortest Path First）\t"経路制御<br><img src=""a.jpg"">"\tCCNA\nVPCとは\t仮想ネットワーク\tAWS\n何を確認する？\tログ\tX\n';
 const {entries,skipped}=G.entriesFromText(t,"ccna",s=>s.replace(/<[^>]+>/g,""));
 assert.equal(entries.length,2); assert.equal(skipped,1);
 assert.equal(G.lookup(entries,"ospf","ccna")[0].definition,"経路制御");
 assert.equal(G.lookup(entries,"ＶＰＣ","ccna")[0].term,"VPC");
 assert.equal(G.lookup(entries,"Open Shortest Path First","ccna").length,1);
});
test("quoted CSV, BOM, newlines and validation",()=>{
 assert.deepEqual(G.parseDelimited('\uFEFF"long, term","line 1\nline 2"\r\n',","),[["long, term","line 1\nline 2"]]);
 assert.throws(()=>G.parseDelimited('"unfinished'));
 assert.equal(G.validTerm("What is this?"),false);
 assert.equal(G.validTerm("https://example.com"),false);
});
test("scoped lookup and authoritative Anki replaces AI only",()=>{
 let old=[{term:"ACL",definition:"ai",domain:"ccna",source:"ai"},{term:"ACL",definition:"aws",domain:"aws",source:"anki"}];
 const next=G.merge(old,[{term:"acl",definition:"network",domain:"ccna",source:"anki"},{term:"ACL",definition:"bad",domain:"aws",source:"ai"}]);
 assert.equal(next.replaced,1);assert.equal(next.skipped,1);
 assert.equal(G.lookupDomain(next.entries,"ACL","ccna")[0].definition,"network");
 assert.equal(G.lookupDomain(next.entries,"ACL","linux").length,0);
});
test("worker mock: local lookup, AI miss, persisted cache, error and sender validation",async()=>{
 const vm=require("node:vm"),fs=require("node:fs");
 let store={glossaryEntriesV1:[{term:"OSPF",domain:"ccna",source:"anki",definition:"ルーティング"}]},calls=0, fail=false,handler;
 const fake={runtime:{id:"a".repeat(32),onMessage:{addListener(f){handler=f}}},storage:{local:{async get(k){return {[k]:store[k]}},async set(x){Object.assign(store,x)}}}};
 const ctx=vm.createContext({Glossary:G,chrome:fake,URL,AbortSignal,fetch:async()=>{calls++;return fail?{ok:false,status:503}:{ok:true,json:async()=>({definition:"新しい定義"})}}});
 vm.runInContext(fs.readFileSync(__dirname+"/glossary-worker.js","utf8"),ctx);
 const page={id:fake.runtime.id,url:"https://mondai.ping-t.com/questions/1",tab:{id:1}}, options={id:fake.runtime.id,url:"chrome-extension://"+fake.runtime.id+"/glossary-options.html"};
 const msg=(type,props={},sender=page)=>new Promise(resolve=>handler({type:"glossary:"+type,...props},sender,resolve));
 assert.equal((await msg("lookup",{term:"ospf",trigger:"selection"})).matches[0].source,"anki");
 assert.equal(calls,0);
 assert.equal((await msg("lookup",{term:"VXLAN",trigger:"selection"})).matches.length,0);
 assert.equal(calls,0);
 assert.equal((await msg("configure",{domain:"ccna",autoAI:true},options)).ok,true);
 assert.equal((await msg("lookup",{term:"VXLAN",trigger:"hover"})).matches.length,0);
 assert.equal(calls,0);
 const [a,b]=await Promise.all([msg("lookup",{term:"VXLAN",trigger:"selection"}),msg("ai",{term:"vxlan"})]);
 assert.equal(a.matches[0].source,"ai");assert.equal(b.matches[0].source,"ai");assert.equal(calls,1);
 assert.equal((await msg("lookup",{term:"VXLAN",trigger:"selection"})).matches[0].source,"ai");assert.equal(calls,1);
 fail=true;assert.equal((await msg("ai",{term:"missing"})).ok,false);assert.equal(store.glossaryEntriesV1.length,2);
 assert.equal((await msg("import",{entries:[]})).ok,false);
 assert.equal((await msg("ai",{term:"rogue"},{id:fake.runtime.id,url:"https://evil.example/"})).ok,false);
 assert.equal((await msg("configure",{domain:"ccna",autoAI:false,enabled:false},options)).ok,true);
 assert.equal((await msg("lookup",{term:"OSPF"})).disabled,true);
});
