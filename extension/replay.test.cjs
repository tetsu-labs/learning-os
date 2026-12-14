const {test}=require("node:test");
const assert=require("node:assert/strict");
const {deliver}=require("./replay.js");
const item={concept_id:"c1",event_id:"e1",name:"OSPF",type:"ccna",category:"routing",definition:"link state",event:"wrong_answer",timestamp:"2026-01-01T00:00:00Z"};
test("retry after lost event response preserves identity",async()=>{
 const concepts=[],events=new Map();let fail=true;
 async function request(path,body){
  if(path==="/concepts"&&!body)return concepts;
  if(path==="/concepts"){concepts.push(body);return {}}
  events.set(body.event_id,body);
  if(fail){fail=false;throw Error("connection lost")}
  return {};
 }
 await assert.rejects(deliver(item,request));
 await deliver(item,request);
 assert.equal(concepts.length,1);assert.equal(events.size,1);
 assert.equal(events.get("e1").timestamp,item.timestamp);
 assert.equal(events.get("e1").source,"pingt");
});
test("existing concept is reused without overwrite",async()=>{
 const existing={concept_id:"existing",name:"ospf",type:"ccna"};
 await deliver(item,async(path,body)=>{
  if(path==="/concepts"){assert.equal(body,undefined);return [existing]}
  assert.equal(body.concept_id,"existing");assert.equal(body.event_id,"e1");
 });
});
test("lost registration response is recovered",async()=>{
 const concepts=[];
 await deliver(item,async(path,body)=>{
  if(path==="/concepts"&&!body)return concepts;
  if(path==="/concepts"){concepts.push(body);throw Error("lost response")}
  assert.equal(body.concept_id,"c1");
 });
 assert.equal(concepts.length,1);
});
