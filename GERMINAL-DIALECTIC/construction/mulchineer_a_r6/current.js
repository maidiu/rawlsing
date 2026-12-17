"use strict";
const copy=x=>JSON.parse(JSON.stringify(x));
const need=(v,m)=>{if(!v)throw Error(m);};
const t=term=>({term}),op=(op,...args)=>({op,args});
function makeQuestion(sem,closed,present){
 if(!present.accessible)return {state:"inaccessible"};
 const rows=sem.align(closed,present);
 if(rows.length!==1)return {state:rows.length?"underdetermined":"unbound",rows};
 const mapping=rows[0],open={},body=sem.transport(closed.product,mapping,open);
 const label=x=>present.terms[x.term]?.label;
 let text;
 if(body.op==="without"&&body.args[0].op==="continue"){
  text="Can "+label(body.args[0].args[0])+" continue without "+label(body.args[1])+"?";
 }else if(body.op==="differentiated_under_loss"){
  const [whole,means,...relations]=body.args;
  const clauses=[];
  if(relations.some(x=>x.op==="continues_through"))clauses.push("what can continue through different means");
  if(relations.some(x=>x.op==="blocked"))clauses.push("what cannot presently continue");
  if(relations.some(x=>x.op==="requires_participant"))clauses.push("whose independent activity makes any continuation possible");
  need(clauses.length>0,"unsupported differentiation");
  text="For "+label(whole)+" without "+label(means)+", "+clauses.join("; ")+"?";
 }else return {state:"unrealized",body};
 return {state:"made",source:closed.id,mapping,openOrigins:open,expression:op("question",body),text};
}
class World{
 constructor(spec){this.spec=copy(spec);this.resources=copy(spec.resources);this.people=copy(spec.people);this.tick=0;this.events=[];this.work=[];this.supplies=[];this.pending=[];this.n=1;}
 termsFor(p){const terms={[p.id]:{label:p.label},[p.originalMeans]:{label:this.resources[p.originalMeans].label}};return terms;}
 practice(id){const p=this.spec.practices[id];return p?{...p,id}:null;}
 surface(id){
  const p=this.practice(id);if(!p||!this.people[p.owner]?.admit)return {accessible:false};
  const facts=[op("mediated_by",t(id),t(p.originalMeans))];
  if(!this.resources[p.originalMeans].available)facts.push(op("unavailable",t(p.originalMeans)));
  return {accessible:true,source:id,terms:this.termsFor(p),facts};
 }
 entry(pub){
  return pub?.complete&&this.spec.exchange.acceptsPublishedWork&&this.surface(this.spec.exchange.entryPractice).accessible?this.spec.exchange.entryPractice:null;
 }
 send(id,production,contact){
  const surface=this.surface(id);if(!surface.accessible||JSON.stringify(contact)!==JSON.stringify(surface))return null;
  const request={id:"q"+this.n++,tick:this.tick,practice:id,production:copy(production),contact:copy(contact)};
  this.pending.push(request);this.events.push({kind:"actual_request",...copy(request)});return request;
 }
 advance(){
  this.tick++;
  for(const event of this.spec.events)if(event.tick===this.tick){
   this.resources[event.resource].available=event.available;
   this.events.push({kind:"independent_material_change",...copy(event)});
  }
  // Availability and ownership are not participation. The independently
  // proceeding supplier actually provisions usable material each tick.
  const supplies={};
  for(const [means,s] of Object.entries(this.spec.supply)){
   if(!this.resources[means]?.available||!s.enabled||!this.people[s.provider])continue;
   const actual={id:"supply-"+this.tick+"-"+means,tick:this.tick,means,provider:s.provider};
   supplies[means]=actual;this.supplies.push(actual);this.events.push({kind:"independent_supply",...actual});
  }
  for(const id of Object.keys(this.spec.practices)){
   const p=this.practice(id);
   for(const part of p.parts){
    const means=part.means.find(m=>supplies[m]);
    if(means){
     const actual=supplies[means];
     const w={tick:this.tick,practice:id,part:part.id,means,supply:actual.id,participant:actual.provider};
     this.work.push(w);this.events.push({kind:"independent_work",...w});
    }
   }
  }
  const replies={};
  for(const q of this.pending.splice(0)){
   const p=this.practice(q.practice),owner=this.people[p.owner];
   if(!owner.accept){replies[q.id]={state:"refused",request:q.id,tick:this.tick};this.events.push({kind:"independent_refusal",...replies[q.id]});continue;}
   const body=q.production.expression.args[0],terms=this.termsFor(p),relations=[],routes=[];
   const work=this.work.filter(w=>w.tick===this.tick&&w.practice===p.id);
   const r=t(p.id),m=t(p.originalMeans);
   // The question's actual semantic body is an input to world settlement.
   // World material facts are calculated from actual independently executed work.
   let product,text;
   if(body.op==="without"&&body.args[0].op==="continue"&&body.args[0].args[0].term===p.id&&body.args[1].term===p.originalMeans){
    const someBlocked=work.length<p.parts.length;
    // Actual component work is not proof of the original collective unity.
    product=someBlocked?op("blocked",r):op("underdetermined",r);
    text=someBlocked?"The whole practice of "+p.label+" is not continuing without "+this.resources[p.originalMeans].label+".":"All recorded constituents are proceeding, but continuation of "+p.label+" as a whole is not established.";
   }else if(body.op==="differentiated_under_loss"&&body.args[0].term===p.id&&body.args[1].term===p.originalMeans){
    const lines=[];
    for(const part of p.parts){
     terms[part.id]={label:part.label};const w=work.find(x=>x.part===part.id);
     if(!w){relations.push(op("blocked",t(part.id)));lines.push(part.label+" is presently blocked.");continue;}
     terms[w.means]={label:this.resources[w.means].label};
     relations.push(op("continues_through",t(part.id),t(w.means)));
     lines.push(part.label+" is actually proceeding through "+terms[w.means].label+".");
     // Independent owner chooses to disclose a further material dependency.
     // No past actor form or future target appears in this rule.
     if(owner.discloseParticipants){
      const person=w.participant;terms[person]={label:this.people[person].label};
      relations.push(op("requires_participant",t(part.id),t(person)));
      lines.push("This presently depends on "+terms[person].label+".");
      if(person!==p.owner&&this.people[person].admit){
       for(const [id,v] of Object.entries(this.spec.practices))if(v.owner===person&&id!==p.id)routes.push({practice:id,participant:person});
      }
     }
    }
    product=op("differentiated_under_loss",r,m,...relations);text=lines.join(" ");
   }else {replies[q.id]={state:"unanswerable",request:q.id,tick:this.tick};this.events.push({kind:"independent_nonanswer",...replies[q.id]});continue;}
   const reply={state:"answered",id:"reply-"+q.id,request:q.id,tick:this.tick,owner:p.owner,product,terms,text,routes:[...new Map(routes.map(x=>[x.practice,x])).values()],actualWork:copy(work)};
   this.events.push({kind:"independent_reply",...copy(reply)});replies[q.id]=reply;
  }
  return replies;
 }
 continueThrough(pub,reply){
  if(!pub||pub.reply!==reply.id||pub.right!==reply.text)return [];
  return reply.routes.filter(x=>this.people[x.participant]?.admit&&this.surface(x.practice).accessible).map(x=>x.practice);
 }
}
function capture(pub,reply,request){
 if(!pub||reply.state!=="answered"||pub.reply!==reply.id||pub.request!==request.id||reply.request!==request.id||pub.left!==request.production.text||pub.right!==reply.text)return null;
 return {id:"formed-"+pub.id,origin:{ownPublication:pub.id,request:request.id,independentReply:reply.id,tick:pub.tick},terms:copy({...request.contact.terms,...reply.terms}),contact:copy(request.contact.facts),product:copy(reply.product)};
}
function run(sem,stock,seed,spec,options={}){
 const world=new World(spec);const archive=copy(stock),currents=[],own=[],formations=[],trace=[];
 // These are exact prior completed artifacts, not a chosen future task list.
 for(const k of options.initial??[]){
  const s=seed.currents[k],form=Object.values(archive).find(v=>v.id===s.form);need(form,"missing source form");
  const at=world.entry(s.publication);
  currents.push({id:k,form:copy(form),at,line:options.shared?"shared-line":k,publication:copy(s.publication),state:at?"ready":"obstructed"});
 }
 for(let cycle=0;cycle<3;cycle++){
  const local=[];
  for(const c of currents.filter(c=>c.state==="ready")){
   const present=world.surface(c.at),production=makeQuestion(sem,c.form,present);
   trace.push({kind:"local_conjunction",tick:world.tick,current:c.id,at:c.at,production});
   if(production.state==="made")local.push({c,present,production});else c.state=production.state;
  }
  const groups={};for(const l of local)(groups[l.c.line]??=[]).push(l);
  for(const [line,ls] of Object.entries(groups)){
   if(ls.length>1){
    // Simultaneous own inscriptions on the same physical line are incompatible.
    // No value ordering, reward or winner is introduced by the apparatus.
    own.push({kind:"material_interference",tick:world.tick,line,inscriptions:ls.map(l=>({current:l.c.id,text:l.production.text}))});
    for(const l of ls)l.c.state="interfered";continue;
   }
   const {c,present,production}=ls[0],request=world.send(c.at,production,present);
   if(!request){c.state="blocked";continue;}
   own.push({kind:"send",tick:world.tick,current:c.id,practice:c.at,request:request.id,text:production.text,form:c.form.id});
   c.request=request;c.state="waiting";
  }
  const replies=world.advance();
  for(const c of currents.filter(c=>c.state==="waiting")){
   const req=c.request,reply=replies[req.id];if(!reply)continue;
   if(reply.state!=="answered"){c.state=reply.state;continue;}
   trace.push({kind:"actual_accessible_reply",current:c.id,reply:copy(reply)});
   if(options.cutReprise&&cycle===0){c.state="received_without_own_reprise";continue;}
   const pub={kind:"publish",id:"pub-"+req.id,tick:world.tick,current:c.id,request:req.id,reply:reply.id,left:req.production.text,right:reply.text,complete:true};
   own.push(pub);c.publication=copy(pub);
   const formed=capture(pub,reply,req);need(formed,"capture failed");
   if(!options.cutFormation){archive[formed.id]=formed;formations.push(formed);c.form=formed;}
   const routes=world.continueThrough(pub,reply);
   trace.push({kind:"actual_contact_return",current:c.id,from:c.at,routes,publication:pub.id});
   if(routes.length===1){c.at=routes[0];c.state="ready";}
   else c.state=routes.length?"multiple_material_continuations_unresolved":"no_further_contact";
   delete c.request;
  }
 }
 return {currents,own,formations,trace,world:{tick:world.tick,events:world.events,work:world.work,supplies:world.supplies,resources:world.resources},archivedIds:Object.values(archive).map(x=>x.id)};
}
return {run,makeQuestion,capture,need};
