"use strict";
function firstRecord(api,z){return {state:z.medium.snapshot(),court:z.court.snapshot(),contact:z.contact,production:z.production,resumed:z.resumed,pub:z.pub,initialStateConserved:api.eq(z.initialState,z.medium.snapshot())};}
function form(api,z,seed,patch,cutSemantic=false){
 const c=z.court,s=z.medium.state,p=z.pub,answer=c.answers[p.reply],q=c.questions.find(x=>x.id===p.request);
 api.need(p.id===patch.source.publication&&q.id===patch.source.request&&answer.id===patch.source.reply&&z.contact.current===patch.source.ownMusic&&z.contact.witness===patch.source.witness,"semantic receipt identity");
 api.need(c.events.some(e=>e.id===z.contact.current&&e.kind==="own_music"&&e.consumers.some(v=>v.id===seed.musicId)),"actual co-constituent absent");
 api.need(c.events.some(e=>e.id===z.contact.witness&&e.kind==="accessible_contradiction")&&p.actualInputs.includes(q.event)&&answer.actualInputs.every(id=>c.events.some(e=>e.id===id)),"unqualified independent receipt");
 api.need(api.eq(patch.semantic.closed.product,answer.product)&&api.eq(patch.semantic.closed.contact,q.contact.facts)&&api.eq(patch.semantic.closed.terms,answer.terms),"unwitnessed semantic relation");
 const id="u"+s.next++,whole="u"+s.next++;
 const base={version:0,closed:api.copy(seed.historicalSemantic),origin:seed.historicalSemantic.origin};
 const formed={version:1,closed:api.copy(patch.semantic.closed),origin:{publication:p.id,own:z.contact.current,actualInputs:api.copy(p.actualInputs)},meaning:patch.semantic.meaning};
 s.nodes[id]={id,kind:"semantic",versions:cutSemantic?[base]:[base,formed]};
 s.nodes[whole]={id:whole,kind:"semantic_composition",children:[seed.musicId,id],procedure:seed.procedure.id,origin:{publication:p.id,own:z.contact.current,witness:z.contact.witness},meaning:patch.composition.meaning};
 s.semanticRoots=[whole];
 s.transactions.push({kind:"semantic_composition",id:whole,children:s.nodes[whole].children,actualProduct:p.id});
 if(!cutSemantic)s.transactions.push({kind:"semantic_reconstitution",id,from:0,to:1,actualProduct:p.id});
 return {id,whole};
}
function recruit(api,deps,z,seed,song){
 const c=z.court,s=z.medium.state,contact=c.localContact(song);if(!contact)return null;
 const made=[];
 for(const id of s.semanticRoots??[]){
  const n=s.nodes[id],music=s.nodes[n.children[0]],semantic=s.nodes[n.children[1]],current=semantic.versions.at(-1);
  if(!song.rec.consumers.some(x=>x.id===music.id))continue;
  const production=api.make(deps.sem,current.closed,contact,deps.rich);
  if(production.state==="made")made.push({id,semantic:semantic.id,version:current.version,music:music.id,production,contact});
 }
 if(made.length!==1)return {state:made.length?"interference":"unbound",made};
 const one=made[0],opened=api.open(deps.runtime,c,seed.procedure,one.production,contact);
 return {state:"opened",...one,opened};
}
function run(api,deps,seed,spec,patch,options={}){
 const z=api.initial(deps,seed,spec),first=firstRecord(api,z),c=z.court;
 const formation=form(api,z,seed,patch,!!options.cutSemantic);
 const formedState=z.medium.snapshot();
 c.advance();
 const fourth=c.sing(z.medium,deps.r8,"hall"),offer=c.actualOffer();
 api.need(offer&&fourth.rec.kind==="own_music","no actual conjunction with independent offer");
 // The following material continuation is model-authored at the qualified
 // reception boundary, not mechanically entailed by the earlier meaning.
 const submission=options.noSubmission?null:c.submitOpen(fourth,offer,z.pub);
 c.advance();
 const denied=c.sing(z.medium,deps.r8,"hall");
 api.need(denied.kind==="own_entry_denied","independent denial");
 const carried=submission?c.carryPublic(submission.returned):null;
 const outside=c.sing(z.medium,deps.r8,"yard");
 const next=recruit(api,deps,z,seed,outside);
 api.need(next?.state==="opened","higher historical relation not exercised");
 c.advance();
 const later=c.sing(z.medium,deps.r8,"yard");
 c.settle();const resumed=api.resume(deps.runtime,c,seed.procedure,next.opened);
 const state=z.medium.snapshot(),pub=c.publications.at(-1),result={first,formation,formedState,state,court:c.snapshot(),submission,denied,carried,next,resumed,pub,later};
 api.need(api.eq(formedState,state),"unjustified later psychic rewrite");
 return result;
}
function exercise(api,deps,seed,spec,patch){
 const a=run(api,deps,seed,spec,patch),b=run(api,deps,seed,spec,patch,{cutSemantic:true}),c=run(api,deps,seed,spec,patch,{noSubmission:true});
 const n=api.need;
 n(Object.keys(seed.r8State.nodes).every(id=>api.eq(seed.r8State.nodes[id],a.state.nodes[id])),"inherited constituent rewritten");
 n(a.first.initialStateConserved&&a.formation.id===a.next.semantic&&a.next.version===1&&a.next.id===a.formation.whole,"actual newly formed semantic consumer");
 n(a.next.production.text.includes("whose independent activity")&&!b.next.production.text.includes("whose independent activity"),"new acquired semantic substance not causal");
 n(api.eq(a.next.contact.facts,b.next.contact.facts)&&api.eq(a.later.rec.act.effect.own,b.later.rec.act.effect.own),"semantic contrast changed the material field");
 n(a.submission.response.kind==="independent_submission_refusal"&&a.carried.state==="settled","actual refusal and re-publication");
 n(a.court.events.some(e=>e.kind==="independent_recording_exercise"&&e.source===a.carried.carried.recording),"returned artifact not actually consumed");
 n(a.later.rec.act.effect.own.notes.join(",")==="54,52,50"&&c.later.rec.act.effect.own.notes.join(",")==="58,56,54","actual independent appropriation did not alter further own production");
 n(c.denied.kind==="own_entry_denied"&&c.court.carriedRecords.length===0,"mere deprivation conflated with actual own continuation");
 n(a.pub.right.includes("returned public recording")&&!c.pub.right.includes("returned public recording"),"independent world receipt difference");
 n(a.court.songs.every(x=>x.rec.consumers.some(v=>v.id===seed.musicId)),"same historical music constituent");
 // Compact contrasts: the main history remains complete; comparison forks
 // do not enter the actual continuing formative record.
 const brief=x=>({question:x.next.production.text,semanticVersion:x.next.version,notes:x.later.rec.act.effect.own.notes,denied:x.denied.kind,carried:x.carried?.state??null,independentUses:x.court.events.filter(e=>e.kind==="independent_recording_exercise"),reply:x.pub.right});
 return {history:a,contrasts:{semanticCut:brief(b),noSubmission:brief(c)}};
}
return {firstRecord,form,recruit,run,exercise};
