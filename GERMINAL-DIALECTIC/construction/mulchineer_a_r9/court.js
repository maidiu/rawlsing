"use strict";
const copy=x=>JSON.parse(JSON.stringify(x)),need=(x,m)=>{if(!x)throw Error(m);};
const t=term=>({term}),op=(op,...args)=>({op,args}),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
class Court{
 constructor(spec){
  this.spec=copy(spec);this.s=copy(spec.initial);this.tick=-1;this.events=[];this.songs=[];this.uses=[];this.works=[];this.questions=[];this.pending=[];this.answers={};this.publications=[];this.offers=[];this.openRecords=[];this.carriedRecords=[];this.next=1;
 }
 log(kind,p){const e={...copy(p),id:"w"+(this.events.length+1),tick:this.tick,kind};this.events.push(e);return e;}
 advance(){
  this.tick++;
  for(const e of this.spec.events)if(e.tick===this.tick){
   Object.assign(this.s,copy(e.set));this.log("independent_change",{owner:e.owner,set:e.set,reason:e.reason});
  }
  // Actual supply and independently performed participation, not a list of possible acts.
  for(const place of ["hall","yard"]){
   if(!this.spec.means[place].available)continue;
   const supply=this.log("supply",{place,provider:this.spec.means[place].provider});
   const people=place==="hall"?["lead","companion"]:this.s.yardWork?["street","companion"]:[];
   for(const person of people){
    if(place==="hall"&&!this.s.admissions.includes(person)){this.log("denied_entry",{place,person});continue;}
    const carried=place==="yard"?this.carriedRecords.at(-1):null;
    const uptake=carried?this.log("independent_recording_exercise",{person,record:carried.id,source:carried.recording,notes:carried.notes}):null;
    const w=this.log("independent_music",{place,person,supply:supply.id,...(uptake?{recordingExercise:uptake.id,notes:uptake.notes}:{})});this.works.push(w);
   }
  }
 }
 currentWork(place,person){return this.works.find(x=>x.tick===this.tick&&x.place===place&&x.person===person);}
 sing(medium,r8,place){
  if(place==="hall"&&!this.s.admissions.includes(this.spec.actor))return this.log("own_entry_denied",{place});
  const lead=place==="hall"?"lead":"street",ind=this.currentWork(place,lead);
  if(!ind)return null;
  const motif=this.spec.material.phrase;
  const w=new r8.Encounter({id:"song-"+this.tick+"-"+place,person:lead,object:"phrase",place,music:{phrase:"phrase",pulse:"pulse",notes:ind.notes??motif.notes,beats:motif.beats,accept:true}});
  const realized=medium.realize(w),own=w.acts.find(a=>a.operation.op==="phrase_answer");
  need(own&&realized.settlements.some(x=>x.actual.id===own.id&&x.production.consumers.some(c=>c.id==="u7")),"missing actual musical constituent");
  const rec=this.log("own_music",{place,source:ind.id,act:own,consumers:realized.settlements.find(x=>x.actual.id===own.id).production.consumers});
  const joined=[this.spec.actor,...this.works.filter(x=>x.tick===this.tick&&x.place===place).map(x=>x.person)];
  const assembly=this.log("actual_assembly",{place,members:joined,own:rec.id,independent:this.works.filter(x=>x.tick===this.tick&&x.place===place).map(x=>x.id)});
  const recording=this.log("made_recording",{source:rec.id,notes:own.effect.own.notes,place});
  this.songs.push({tick:this.tick,place,rec,assembly,recording,receipt:w.receipt()});
  // Independent consumer uses the produced material in the actual current estate relation.
  if(place==="hall"){
   if(this.s.licenseRequired){
    const use=this.log("exclusive_archive_use",{recording:recording.id,consumer:"keeper",archive:this.s.archive,access:[...this.s.admissions],admitted:this.s.admissions.includes(this.spec.actor)});
    this.uses.push(use);
   }else{
    const listeners=joined.filter(x=>x!==this.spec.actor).map(person=>this.log("independent_recording_receipt",{person,recording:recording.id,notes:recording.notes}).id);
    const use=this.log("public_archive_use",{recording:recording.id,consumer:"community-record",archive:this.s.archive,access:"public",receipts:listeners});
    this.uses.push(use);
   }
  }else{
   const listeners=joined.filter(x=>x!==this.spec.actor).map(person=>this.log("independent_recording_receipt",{person,recording:recording.id,notes:recording.notes}).id);
   const use=this.log("public_courtyard_use",{recording:recording.id,consumer:"outside-circle",receipts:listeners});
   this.uses.push(use);this.openRecords.push(recording.id);
  }
  return this.songs.at(-1);
 }
 localContact(song){
  // The jointly mediated activity is constituted by actual prior assembly,
  // present own continuation, and current independently denied entry.
  const origin=this.songs.find(x=>x.tick===0&&x.place==="hall"&&x.assembly.members.includes("companion"));
  if(!song||!origin||song.rec.kind!=="own_music"||song.tick!==this.tick||!this.s.exclusionVisible)return null;
  const denial=this.events.find(x=>x.tick===this.tick&&x.kind==="denied_entry"&&x.person==="companion");
  if(!denial)return null;
  const witness=this.log("accessible_contradiction",{priorAssembly:origin.assembly.id,actualOwn:song.rec.id,denial:denial.id,independentSource:"companion",room:"hall"});
  const activity="joint-song-"+song.tick,means="joint-hall-"+song.tick;
  return {accessible:true,witness:witness.id,source:"companion",current:song.rec.id,terms:{[activity]:{label:song.place==="yard"?"reconstituting singing together across the courtyard and room":"singing together with the circle"},[means]:{label:"access to the common room together"}},facts:[op("mediated_by",t(activity),t(means)),op("unavailable",t(means))]};
 }
 // R3 interpreter port. The contact and actual own request establish one
 // continuing local relation; a world reply does not exist until settlement.
 get state(){return {actor:{ownStripAvailable:true,invitationChannelAvailable:true}};}
 get(id){return {id};}
 allows(id,mode){
  if(mode==="send")return id==="companion"&&!!this.contact&&this.contact.source===id;
  if(mode==="reference")return !!this.answers[id]&&this.answers[id].state==="answered";
  return false;
 }
 read(id){
  if(id==="companion"&&this.contact)return "The earlier shared room is no longer available to us together; I can tell you about our actual work outside.";
  return this.answers[id]?.text??null;
 }
 send(id,made){
  if(!this.allows(id,"send"))return {state:"blocked",reason:"no actual accessible contact"};
  need(this.production?.text===made.text&&made.input===this.read(id),"unbound semantic production");
  const q={id:"q"+this.next++,target:id,text:made.text,tick:this.tick,contact:copy(this.contact),production:copy(this.production)};
  const e=this.log("actual_question",q);this.questions.push({...q,event:e.id});this.pending.push(q);
  return {state:"sent",request:q};
 }
 settle(){
  for(const q of this.pending.splice(0)){
   const actual=this.works.filter(w=>w.tick===this.tick&&w.place==="yard"),comp=actual.find(w=>w.person==="companion"),street=actual.find(w=>w.person==="street");
   const old=this.songs.find(x=>x.tick===0),jointStill=old.assembly.members.every(x=>this.s.admissions.includes(x));
   const body=q.production.expression.args[0],diff=body.op==="differentiated_under_loss";
   if(!diff){const answer={id:"reply-"+q.id,state:"answered",request:q.id,text:jointStill?"The earlier joint assembly can still occur.":"The earlier joint assembly cannot occur.",product:op("blocked",body.args[0]),terms:{},actualInputs:[]};this.answers[answer.id]=answer;this.log("independent_reply",answer);continue;}
   const [whole,means]=body.args;
   const terms=copy(q.contact.terms),relations=[],lines=[],inputs=[];
   const part="outside-sounding-"+q.id,alt="yard-"+q.id,blocked="whole-assembly-"+q.id,provider="outside-provider-"+q.id;
   if(comp&&street){
    terms[part]={label:"answering one another in sound outside"};terms[alt]={label:"using the independently provided courtyard"};
    relations.push(op("continues_through",t(part),t(alt)));inputs.push(comp.id,street.id);
    lines.push("The companion and outside musician are actually making sound together in the courtyard.");
    // The actual independent work consumes its independent supply event.
    const supply=this.events.find(x=>x.id===street.supply&&x.kind==="supply");
    need(supply,"missing actual provision");
    terms[provider]={label:this.spec.people[supply.provider].label};
    relations.push(op("requires_participant",t(part),t(provider)));
    inputs.push(supply.id);lines.push("This activity presently depends on "+terms[provider].label+"'s provision of the courtyard.");
    const uses=actual.filter(w=>w.recordingExercise).map(w=>this.events.find(e=>e.id===w.recordingExercise));
    if(uses.length){
     inputs.push(...uses.map(u=>u.id));
     lines.push("The returned public recording is now actually being used in the outside musicians' sounding activity.");
    }
   }
   if(!jointStill){terms[blocked]={label:"the earlier whole circle assembling in the common room"};relations.push(op("blocked",t(blocked)));lines.push("The earlier whole circle cannot assemble in the common room.");}
   const answer={id:"reply-"+q.id,state:"answered",request:q.id,text:lines.join(" "),product:op("differentiated_under_loss",whole,means,...relations),terms,actualInputs:inputs,settledTick:this.tick};
   this.answers[answer.id]=answer;this.log("independent_reply",answer);
  }
 }
 received(id){return this.answers["reply-"+id]?{state:"answered",replyId:"reply-"+id}:{state:"pending"};}
 publish(left,right){
  const answer=this.answers[right.id],q=this.questions.find(x=>x.id===answer?.request);
  if(right.kind!=="reference"||!q||left.text!==q.text||!this.allows(right.id,"reference"))return {state:"blocked",reason:"unqualified reprise"};
  const p=this.log("own_reprise",{left:left.text,right:answer.text,request:q.id,reply:answer.id,actualInputs:[q.event,...answer.actualInputs]});this.publications.push(p);return {state:"settled",visible:{left:left.text,right:answer.text,complete:true,source:right.id},publication:p};
 }
 actualOffer(){
  if(!this.s.entryOffer)return null;
  const o=this.log("independent_offer",{owner:"keeper",terms:"exclusive recording submission in exchange for continued room access"});this.offers.push(o);return o;
 }
 submitOpen(song,offer,receipt){
  if(!offer||!this.offers.some(o=>o.id===offer.id)||!this.publications.some(p=>p.id===receipt.id)||!song||song.place!=="hall")return {state:"blocked"};
  const act=this.log("own_open_submission",{recording:song.recording.id,offer:offer.id,ownReceipt:receipt.id,terms:"retain common access; do not grant exclusivity"});
  // This is a new actual act against an actual offer, not an inferred private refusal.
  const response=this.log("independent_submission_refusal",{owner:"keeper",submission:act.id,reason:"exclusive terms not granted"});
  const returned=this.log("return_recording",{recording:song.recording.id,source:response.id,recipient:this.spec.actor,notes:song.recording.notes});
  return {state:"settled",act,response,returned};
 }
 carryPublic(returned){
  const source=this.events.find(e=>e.kind==="return_recording"&&e.id===returned.id&&e.recipient===this.spec.actor);
  const recipient=this.currentWork("yard","companion");
  if(!source||!recipient)return {state:"blocked"};
  const carried=this.log("own_public_reproduction",{source:source.id,recording:source.recording,notes:source.notes,terms:"common access",place:"yard"});
  const receipt=this.log("independent_public_receipt",{person:"companion",record:carried.id,notes:carried.notes,actualIndependentActivity:recipient.id});
  this.carriedRecords.push({...carried,receipt:receipt.id});
  return {state:"settled",carried,receipt};
 }
 snapshot(){return copy({tick:this.tick,state:this.s,events:this.events,songs:this.songs,uses:this.uses,works:this.works,questions:this.questions,answers:this.answers,publications:this.publications,offers:this.offers,openRecords:this.openRecords,carriedRecords:this.carriedRecords});}
}
function make(sem,closed,present,rich){
 return rich?rich.makeQuestion(sem,closed,present):sem.conjoin(closed,present);
}
function open(runtime,court,procedure,production,contact){
 court.contact=copy(contact);court.production=copy(production);
 const proposal={bindings:{x:contact.source},made:{"root.0.input":{input:court.read(contact.source),text:production.text}}},session={};
 const result=runtime.construct(court,procedure,proposal,session);
 need(result.result.state==="waiting","actual request not sent");
 return {proposal,session,result};
}
function resume(runtime,court,procedure,opened){const result=runtime.construct(court,procedure,opened.proposal,opened.session);need(result.result.state==="settled","no actual own reprise");return result;}
function initial(deps,seed,spec,options={}){
 const {r8,sem,runtime}=deps,medium=new r8.Medium(sem,seed.r8State),court=new Court(spec);
 const initialState=medium.snapshot();
 court.advance();const first=court.sing(medium,r8,"hall");
 court.advance();const second=court.sing(medium,r8,"hall");
 const hidden=court.localContact(second);
 need(hidden===null,"hidden contradiction made psychically available");
 const sameConstituent=eq(first.rec.consumers,second.rec.consumers),sameNotes=eq(first.rec.act.effect.own,second.rec.act.effect.own);
 need(sameConstituent&&sameNotes&&eq(medium.snapshot(),initialState),"conserved activity/formation");
 need(first.assembly.members.includes("companion")&&!second.assembly.members.includes("companion"),"objective change absent");
 need(court.uses[0].kind==="public_archive_use"&&court.uses[1].kind==="exclusive_archive_use","independent downstream use absent");
 court.advance();const third=court.sing(medium,r8,"hall"),contact=court.localContact(third);
 if(options.cutContact)return {court,medium,first,second,third,contact:null,opened:null,production:null,initialState};
 need(contact,"no qualified own receipt");
 const production=make(sem,seed.historicalSemantic,contact);need(production.state==="made","R5 semantic product not operative");
 const opened=open(runtime,court,seed.procedure,production,contact);
 court.advance();court.settle();
 const resumed=resume(runtime,court,seed.procedure,opened),pub=court.publications.at(-1);
 need(pub&&court.answers[pub.reply].actualInputs.length>0,"actual independent material receipt absent");
 return {court,medium,first,second,third,contact,opened,production,resumed,pub,initialState};
}
return {Court,initial,make,open,resume,need,copy,eq};
