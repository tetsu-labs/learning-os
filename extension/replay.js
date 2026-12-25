// Pure replay logic; the caller persists the record before sending.
async function deliver(item, request) {
  const all = await request("/concepts");
  let c = all.find(x => x.type === item.type && x.name.trim().toLowerCase() === item.name.toLowerCase());
  if (!c) {
    c = {concept_id:item.concept_id,name:item.name,type:item.type,category:item.category,definition:item.definition,importance:.9};
    try { await request("/concepts",c); }
    catch (error) {
      const latest=await request("/concepts");
      const match=latest.find(x=>x.type===item.type && x.name.trim().toLowerCase()===item.name.toLowerCase());
      if(!match) throw error;
      c=match;
    }
  }
  const event = {event_id:item.event_id,concept_id:c.concept_id,source:item.event==="encounter"?"web_reader":"pingt",event_type:item.event,timestamp:item.timestamp};
  if (item.event !== "encounter") {
    event.result = item.event === "correct_answer";
    event.context = {category:item.category || c.category || "general"};
  }
  await request("/events",event);
}
if(typeof module!=="undefined") module.exports={deliver};
