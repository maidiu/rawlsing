"use strict";
const cp=x=>JSON.parse(JSON.stringify(x)),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(x,m)=>{if(!x)throw Error(m);};
const t=term=>({term}),op=(op,...args)=>({op,args});
function load(deps,seed,prior){
 const actual=deps.runner.exercise(deps.api,deps,prior.seed,prior.spec,prior.patch);
 need(eq(actual,prior.result),"exact inherited R9 replay");
 const h=actual.history;
 need(h.court.tick===seed.frontier.tick&&h.pub.id===seed.frontier.publication&&h.carried.carried.id===seed.frontier.record,"not the R9 frontier");
 const court=new deps.api.Court(prior.spec);
 court.tick=h.court.tick;court.s=cp(h.court.state);
 for(const k of ["events","songs","uses","works","questions","answers","publications","offers","openRecords","carriedRecords"])court[k]=cp(h.court[k]);
 court.next=court.questions.length+1;
 return {court,medium:new deps.r8.Medium(deps.sem,h.state),inherited:h};
}
class Press {
 constructor(deps,seed,prior,field){
  Object.assign(this,load(deps,seed,prior));this.deps=deps;this.field=cp(field);this.seed=seed;
  this.events=[];this.sheets=[];this.joints=[];this.prints=[];this.frames=[];this.current=null;
 }
 log(kind,p){const e={...cp(p),id:"p"+(this.events.length+1),tick:this.court.tick,kind};this.events.push(e);return e;}
 advance(){
  this.court.advance();const tick=this.court.tick,policy=this.field.events.find(x=>x.tick===tick);
  need(policy,"no independent world policy");this.policy=policy;
  const supply=this.log("independent_paper_supply",{provider:"street",units:this.field.allowance});
  const song=this.court.sing(this.medium,this.deps.r8,"yard");
  need(song?.rec?.kind==="own_music"&&song.rec.consumers.some(c=>c.id===this.seed.frontier.musicId),"no actual own continuation");
  const channel=this.log("independent_writing_access",{person:policy.person,available:policy.access});
  const notice=policy.statement?this.log("accessible_independent_statement",{person:policy.person,text:policy.statement}):null;
  // An independent writer can use earlier sheets only. Own act is not allowed to manufacture a response.
  for(const j of this.joints.filter(j=>j.state==="open")){
   if(policy.response==="fill"&&policy.access&&j.person===policy.person){
    const received=this.log("independent_inscription",{person:j.person,joint:j.id,sheet:j.reserve,notes:policy.notes,access:channel.id});
    j.independent=received;j.state="filled";this.sheets.find(s=>s.id===j.reserve).state="independently_inscribed";
   }else if(policy.response==="refuse"&&policy.person===j.person){
    this.log("independent_nonparticipation",{joint:j.id,statement:notice.id,person:j.person});
   }
  }
  const own="own-"+tick,record=song.recording.id,slot="slot-"+tick,other=policy.person,stock="stock-"+tick;
  const facts=[op("own_recording",t(own),t(record)),op("supplied_printing_material",t(stock)),...(policy.access?[op("independent_writable_turn",t(other),t(slot))]:[])];
  const frame={tick,accessible:true,facts,own,record,slot,other,stock,supply,channel,notice,song,remaining:supply.units,ownActs:[]};
  this.current=frame;this.frames.push(frame);return frame;
 }
 consume(frame,count){
  need(this.current===frame&&frame.remaining>=count,"material allowance exceeded");frame.remaining-=count;
  const ids=[];
  for(let i=0;i<count;i++){const e=this.log("material_sheet",{supply:frame.supply.id,state:"allocated"});const sheet={id:e.id,state:"allocated",supply:frame.supply.id};this.sheets.push(sheet);ids.push(sheet.id);}
  return ids;
 }
 receiveNotice(frame){
  if(!frame.notice)return null;
  need(this.current===frame&&this.events.some(e=>e.id===frame.notice.id&&e.kind==="accessible_independent_statement"),"no actual accessible statement");
  // Granted ordinary reading and inscription of the accessible words;
  // this is not proof of a belief or a normative judgement.
  frame.noticeReceipt=this.log("own_statement_receipt",{source:frame.notice.id,person:frame.notice.person,text:frame.notice.text});
  return frame.noticeReceipt;
 }
 open(frame,binding,consumer=null){
  need(this.current===frame&&frame.channel.available&&binding.own===frame.own&&binding.record===frame.record&&binding.other===frame.other&&binding.slot===frame.slot&&binding.stock===frame.stock,"unbound present material");
  const [own,reserve]=this.consume(frame,2);
  this.sheets.find(s=>s.id===own).state="own_inscribed";this.sheets.find(s=>s.id===reserve).state="reserved_for_independent_inscription";
  const a=this.log("own_prospective_print",{recording:frame.record,notes:frame.song.recording.notes,ownSheet:own,independentSheet:reserve,person:frame.other,actualInputs:{own:frame.song.rec.id,record:frame.song.recording.id,supply:frame.supply.id,channel:frame.channel.id,...(frame.noticeReceipt?{statement:frame.noticeReceipt.id}:{})},binding:cp(binding),contact:cp(frame.facts),consumer,accessibleStatement:frame.notice?.id??null,...(frame.noticeReceipt?{ownInscriptionOfStatement:frame.noticeReceipt.text}:{})});
  const j={id:a.id,person:frame.other,own,reserve,ownNotes:cp(a.notes),state:"open",opening:a,independent:null};
  this.joints.push(j);frame.ownActs.push(a.id);return j;
 }
 ordinary(frame){
  while(frame.remaining>0){
   const [sheet]=this.consume(frame,1);this.sheets.find(s=>s.id===sheet).state="ordinary_inscribed";
   const e=this.log("ordinary_own_print",{sheet,recording:frame.record,notes:frame.song.recording.notes,...(frame.noticeReceipt?{statementReceipt:frame.noticeReceipt.id,ownInscriptionOfStatement:frame.noticeReceipt.text}:{})});frame.ownActs.push(e.id);this.prints.push(e);
  }
 }
 publish(j){
  need(j.state==="filled"&&this.events.some(e=>e.id===j.independent.id&&e.kind==="independent_inscription"),"unqualified own reprise");
  const consumer=j.opening.consumer;
  if(consumer){
   const body=consumer.expression;
   need(body.op==="joint_publication"&&body.args[0].op==="own_prospective_print"&&body.args[1].op==="independent_inscription","unknown completion expression");
   need(body.args[1].args[0].term===j.independent.person&&body.args[1].args[1].term===j.opening.binding.slot&&j.independent.sheet===j.reserve&&j.independent.joint===j.id,"actual independent contribution does not fill the retained relation");
  }
  const p=this.log("own_joint_publication",{joint:j.id,own:j.own,reserve:j.reserve,parts:[j.ownNotes,j.independent.notes],inputs:[j.opening.id,j.independent.id],...(consumer?{consumer:cp(consumer)}:{})});
  j.state="published";j.publication=p;this.sheets.find(s=>s.id===j.reserve).state="joint_publication";return p;
 }
 snapshot(){
  return cp({court:this.court.snapshot(),medium:this.medium.snapshot(),events:this.events,sheets:this.sheets,joints:this.joints,prints:this.prints,frames:this.frames});
 }
}
function first(deps,seed,prior,field){
 const p=new Press(deps,seed,prior,field),f=p.advance();
 const b={own:f.own,record:f.record,other:f.other,slot:f.slot,stock:f.stock};
 const j=p.open(f,b); // granted first own exertion, no historical new form yet
 p.ordinary(f);
 const f2=p.advance();need(j.state==="filled","no actual independent contribution");
 const publication=p.publish(j);p.ordinary(f2);
 return {p,j,publication,result:p.snapshot()};
}
function form(deps,p,j,publication,patch){
 need(publication.id===patch.source.publication&&j.id===patch.source.opening&&j.independent.id===patch.source.independent,"wrong receipt");
 need(publication.inputs[0]===j.opening.id&&publication.inputs[1]===j.independent.id&&j.opening.tick<j.independent.tick,"no qualified prospective own production");
 const state=p.medium.state,id="u"+state.next++;
 // Extract contact from the actual consumed earlier opening inputs, NOT from the later independent inscription.
 // The material relation is closed; no variable or future actor category is saved.
 const b=j.opening.binding;
 const actual=[op("own_recording",t(b.own),t(b.record)),op("supplied_printing_material",t(b.stock)),op("independent_writable_turn",t(b.other),t(b.slot))];
 need(eq(actual,j.opening.contact),"unwitnessed contact");
 const node={id,kind:"prospective_composition",children:[p.seed.frontier.musicId],versions:[{version:0,origin:cp(patch.source),closed:{contact:actual,product:op("joint_publication",op("own_prospective_print",t(b.own),t(b.record),t(b.stock)),op("independent_inscription",t(b.other),t(b.slot))),bindings:cp(b)},meaning:patch.meaning}],actualProduct:publication.id};
 state.nodes[id]=node;state.prospectiveRoots=[...(state.prospectiveRoots??[]),id];
 state.transactions.push({kind:"prospective_composition",id,source:cp(patch.source),actualProduct:publication.id});
 return id;
}
function recruit(deps,p,frame){
 const candidates=[];
 for(const id of p.medium.state.prospectiveRoots??[]){
  const node=p.medium.state.nodes[id],v=node.versions.at(-1);
  if(!node.children.every(id=>frame.song.rec.consumers.some(x=>x.id===id)))continue;
  for(const m of deps.sem.align(v.closed,frame)){
   const expression=deps.sem.transport(v.closed.product,m,{});
   if(expression.op!=="joint_publication"||expression.args.length!==2)continue;
   const [own,independent]=expression.args;
   // Finite expression interpreter: the actual product, not merely the
   // matched contact or node kind, determines the operation and operands.
   if(own.op!=="own_prospective_print"||independent.op!=="independent_inscription"||own.args.length!==3||independent.args.length!==2)continue;
   const binding={own:own.args[0].term,record:own.args[1].term,stock:own.args[2].term,other:independent.args[0].term,slot:independent.args[1].term};
   if(Object.values(binding).some(x=>!x))continue;
   candidates.push({binding,id,version:v.version,expression});
  }
 }
 if(candidates.length===1){
  const c=candidates[0];return p.open(frame,c.binding,{id:c.id,version:c.version,expression:c.expression});
 }
 if(candidates.length>1)p.log("material_interference",{candidates});
 return null;
}
function continueHistory(deps,seed,prior,field,patch,cut=false){
 const a=first(deps,seed,prior,field),p=a.p;
 const node=cut?null:form(deps,p,a.j,a.publication,patch);
 const formed=p.medium.snapshot();
 for(let tick=9;tick<=11;tick++){
  const frame=p.advance();
  p.receiveNotice(frame);
  // Actual independently filled continuations are available for own reprise.
  for(const j of p.joints.filter(x=>x.state==="filled"))p.publish(j);
  // Exercise all actually available prospective compositions against present material, no forecast input.
  // A still-open material product is already the current; it does not require another reservation.
  if(!p.joints.some(j=>j.state==="open"))recruit(deps,p,frame);
  p.ordinary(frame);
 }
 return {first:a.result,node,formed,final:p.snapshot()};
}
function exercise(deps,seed,prior,field,patch){
 const a=continueHistory(deps,seed,prior,field,patch),b=continueHistory(deps,seed,prior,field,patch,true);
 const at=(z,t)=>z.final.events.filter(e=>e.tick===t),open=z=>at(z,9).find(e=>e.kind==="own_prospective_print");
 const pa=open(a);need(pa&&pa.consumer.id===a.node&&pa.accessibleStatement&&pa.actualInputs.statement&&pa.ownInscriptionOfStatement,"no actual historically acquired expenditure with actual own statement receipt");
 need(eq(a.final.frames.find(x=>x.tick===9).noticeReceipt,b.final.frames.find(x=>x.tick===9).noticeReceipt),"different own receipt of refusal");
 need(a.final.joints.find(j=>j.id===pa.id).publication?.consumer.id===a.node,"stored expression did not reach actual completion");
 need(at(a,9).filter(e=>e.kind==="ordinary_own_print").length===0&&at(b,9).filter(e=>e.kind==="ordinary_own_print").length===2,"no opportunity cost");
 need(eq(a.first,b.first),"changed prior receipt");
 need(eq(a.final.frames.find(x=>x.tick===9).facts,b.final.frames.find(x=>x.tick===9).facts),"changed actual contact");
 need(eq(a.final.frames.find(x=>x.tick===9).notice,b.final.frames.find(x=>x.tick===9).notice),"changed refusal information");
 need(at(a,10).some(e=>e.kind==="independent_nonparticipation"&&e.joint===pa.id),"no actual failed continuation");
 need(a.final.joints.find(j=>j.id===pa.id).publication?.tick===11,"no actual deferred independent contribution");
 need(a.final.joints.find(j=>j.id===pa.id).independent.tick===11,"retroactive fulfillment");
 need(!open(b),"formation cut produced reservation");
 need(Object.keys(a.first.medium.nodes).every(id=>eq(a.first.medium.nodes[id],a.final.medium.nodes[id])),"inherited node rewritten");
 return {history:a,contrast:{firstIdentical:eq(a.first,b.first),events:b.final.events.filter(e=>e.tick>=9),frames:b.final.frames.filter(f=>f.tick>=9).map(f=>({tick:f.tick,facts:f.facts,notice:f.notice,remaining:f.remaining,ownActs:f.ownActs})),joints:b.final.joints,sheets:b.final.sheets}};
}
return {first,form,recruit,exercise,need,eq};
