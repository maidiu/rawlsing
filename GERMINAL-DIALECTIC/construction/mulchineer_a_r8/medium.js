"use strict";
const clone=x=>JSON.parse(JSON.stringify(x));
const need=(x,m)=>{if(!x)throw Error(m);};
const t=term=>({term}),op=(op,...args)=>({op,args});
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const canonical=x=>JSON.stringify(x);
// Material apparatus. Nothing here calls a person safe, adult, father,
// religious, interested or afraid. The current semantic vocabulary is a
// projection of concrete relations and actual material operations.
class Encounter{
 constructor(spec){
  this.spec=clone(spec);this.facts=[];this.events=[];this.acts=[];this.n=0;this.stage="open";
  this.person=spec.person;this.object=spec.object;this.current="own-"+spec.id;
  this.add("context",op("located",t(this.current),t(spec.place)));
  this.add("independent",op("present",t(this.person)));
  if(spec.hand){
   this.add("own",op("handling",t(this.current),t(this.object)));
   if(spec.hand.incoming)this.add("independent",op("incoming_hand",t(this.person),t(this.object)));
   if(spec.hand.wait)this.add("independent",op("held_still",t(this.person),t(this.object)));
  }
  if(spec.voice){
   this.add("own",op("vocal_current",t(this.current),t(spec.voice.motif)));
   this.add("independent",op("responding_sound",t(this.person),t(spec.voice.motif)));
  }
  if(spec.music){
   this.add("own",op("tapping_pulse",t(this.current),t(spec.music.pulse)));
   this.add("independent",op("phrase_in_pulse",t(this.person),t(spec.music.phrase),t(spec.music.pulse)));
   this.add("independent",op("left_turn",t(this.person),t(spec.music.phrase)));
  }
 }
 add(origin,expr){const a={id:this.spec.id+"-f"+(++this.n),origin,expr};this.facts.push(a);this.events.push({kind:"material",...clone(a)});return a;}
 surface(){return {accessible:this.spec.access!==false,facts:clone(this.facts.map(f=>f.expr))};}
 get(name,...args){return this.facts.find(f=>eq(f.expr,op(name,...args.map(t))));}
 perform(a){
  if(this.spec.access===false||this.spec.body===false)return {state:"blocked",reason:"no access or exertion"};
  const person=a.target,o=a.object,c=a.current;let used=[],effect,params={};
  const use=f=>{if(!f)return false;used.push(f);return true;};
  if(a.op==="reach"||a.op==="reach_waiting"||a.op==="draw_back"){
   if(!use(this.get("handling",c,o))||!use(this.get("incoming_hand",person,o)))return {state:"blocked",reason:"material hand inputs unavailable"};
   if(a.op==="reach_waiting"&&!use(this.get("held_still",person,o)))return {state:"blocked",reason:"own-initiated contact needs a stationary hand"};
   if(a.op==="draw_back"){
    const grip=this.get("grip",person,o);if(grip)use(grip);
    effect={own:"hand withdrawn into own space",independent:"no further contact established"};
    if(grip)effect.independent=this.spec.hand.release?"grip released":"grip persists despite own exertion";
   }else{
    // The independent person determines the effect of actual contact.
    const settles=this.spec.hand.response;
    effect={own:a.op==="reach_waiting"?"own extension into a stationary hand":"own hand enters incoming contact",independent:settles==="grip"?"hand gripped and moved":settles==="exchange"?"object passed back":"contact refused"};
   }
  }else if(a.op==="voice_continue"){
   if(!use(this.get("vocal_current",c,o))||!use(this.get("responding_sound",person,o)))return {state:"blocked",reason:"no actual vocal exchange"};
   effect={own:"own continuation of "+o,independent:this.spec.voice.accept?"independent answering voice":"no further answer"};
  }else if(a.op==="phrase_answer"){
   const pulse=a.pulse;
   if(!use(this.get("tapping_pulse",c,pulse))||!use(this.get("phrase_in_pulse",person,o,pulse))||!use(this.get("left_turn",person,o)))return {state:"blocked",reason:"no actual phrased turn"};
   need(Array.isArray(a.offsets)&&a.offsets.length>0,"no formed phrase material");
   const pitch=this.spec.music.notes.at(-1);
   const notes=a.offsets.map(d=>pitch+d);params={offsets:clone(a.offsets)};
   effect={own:{notes,atPulse:this.spec.music.beats+1},independent:this.spec.music.accept?"independent next phrase":"no next phrase"};
  }else return {state:"blocked",reason:"unknown physical operation"};
  const act={id:this.spec.id+"-a"+(this.acts.length+1),state:"settled",operation:clone(a),inputs:used.map(f=>f.id),inputFacts:clone(used),effect,params};
  this.acts.push(act);this.events.push({kind:"own_act",...clone(act)});
  this.events.push({kind:"independent_settlement",act:act.id,effect:clone(effect.independent)});
  if(effect.independent==="hand gripped and moved")this.add("independent",op("grip",t(person),t(o)));
  return act;
 }
 couple(acts){
  // A further material act actually consumes both own settled products.
  // This is inherited compositional material physics, not a psychological trait.
  if(!this.spec.coupled||this.spec.body===false)return {state:"blocked",reason:"no coupled material surface"};
  const actual=acts.map(a=>this.acts.find(x=>x.id===a.id));
  if(actual.some(x=>!x))return {state:"blocked",reason:"no actual own products"};
  const hand=actual.find(x=>["reach","reach_waiting"].includes(x.operation.op)&&x.effect.independent==="object passed back");
  const voice=actual.find(x=>x.operation.op==="voice_continue"&&x.effect.independent==="independent answering voice");
  if(!hand||!voice||hand.operation.target!==voice.operation.target||hand.operation.current!==voice.operation.current)return {state:"blocked",reason:"no actual returned object and answering voice in the same activity"};
  const act={id:this.spec.id+"-a"+(this.acts.length+1),state:"settled",operation:{op:"coupled_exchange",target:hand.operation.target,current:hand.operation.current,object:hand.operation.object},inputs:[hand.id,voice.id],effect:{own:"own rhythmic pass of the actually returned object through the continuing vocal exchange",independent:this.spec.coupled.accept?"other catches and returns the object in the sounding turn":"other does not take up the combined pass"}};
  this.acts.push(act);this.events.push({kind:"own_act",...clone(act)});this.events.push({kind:"independent_settlement",act:act.id,effect:act.effect.independent});return act;
 }
 receipt(){return {id:this.spec.id,person:this.person,accessible:this.spec.access!==false,fullMaterial:clone(this.facts),events:clone(this.events),acts:clone(this.acts)};}
}
function fromAct(receipt,act){
 need(receipt.accessible&&act.state==="settled"&&receipt.acts.some(x=>eq(x,act)),"unqualified own receipt");
 need(receipt.events.some(e=>e.kind==="independent_settlement"&&e.act===act.id),"no independent settlement");
 const facts=act.inputs.map(id=>{const f=receipt.fullMaterial.find(f=>f.id===id);need(f,"lost actual input");return clone(f.expr);});
 return {contact:facts,operation:clone(act.operation),origin:{receipt:receipt.id,act:act.id,actualInputs:clone(act.inputs),effect:clone(act.effect)}};
}
function translateOperation(a,m){
 const out={};
 for(const [k,v] of Object.entries(a))out[k]=["target","current","object","pulse"].includes(k)?m[v]:clone(v);
 return Object.values(out).some(x=>x===undefined)?null:out;
}
function equivalent(sem,a,b){
 if(a.contact.length!==b.contact.length)return false;
 return sem.align(a,{facts:b.contact}).some(m=>eq(translateOperation(a.operation,m),b.operation));
}
function matching(sem,branch,present){
 return sem.align(branch,present).flatMap(m=>{
  const act=translateOperation(branch.operation,m);if(!act)return [];
  const bound=branch.contact.map(c=>sem.transport(c,m,{}));
  return [{act,bound,mapping:m,origin:branch.origin}];
 });
}
function subset(a,b){return a.every(x=>b.some(y=>eq(x,y)));}
class Medium{
 constructor(sem,state){this.sem=sem;this.state=state?clone(state):{nodes:{},roots:[],receipts:{},transactions:[],next:1};}
 bank(receipt){need(!this.state.receipts[receipt.id]||eq(this.state.receipts[receipt.id],receipt),"receipt identity collision");this.state.receipts[receipt.id]=clone(receipt);}
 id(){return "u"+this.state.next++;}
 addNode(node){const id=this.id();this.state.nodes[id]={id,...clone(node)};return id;}
 intern(receipt,act,meaning){
  this.bank(receipt);const candidate=fromAct(receipt,act);
  // Sharing is actual identity, not a similarity score or a label. Only
  // structurally equivalent witnessed operation+contact is interned here.
  const candidates=Object.values(this.state.nodes).filter(n=>n.kind==="constituent"&&n.versions.length===1&&equivalent(this.sem,n.versions[0].branches[0],candidate));
  need(candidates.length<=1,"ambiguous constituent identification");
  let id;
  if(candidates.length){id=candidates[0].id;this.state.nodes[id].occurrences.push(candidate.origin);}
  else id=this.addNode({kind:"constituent",occurrences:[candidate.origin],versions:[{version:0,meaning,branches:[candidate],cause:candidate.origin}]});
  this.state.transactions.push({kind:"formation",receipt:receipt.id,act:act.id,node:id,shared:candidates.length===1});
  return id;
 }
 compose(receipt,children,meaning,actualCombined=null){
  this.bank(receipt);need(children.length>0&&children.every(id=>this.state.nodes[id]),"no actual constituents");
  // This is a historical joint organization: the children were exercised
  // in this same receipt, not a taxonomic list of persons.
  const leaves=[...new Set(children.flatMap(id=>this.leaves(id)))];
  need(leaves.every(id=>this.state.nodes[id].occurrences.some(o=>o.receipt===receipt.id)),"composition not actually co-exercised");
  let product=null;
  if(actualCombined){
   need(receipt.acts.some(a=>eq(a,actualCombined))&&actualCombined.operation.op==="coupled_exchange"&&receipt.events.some(e=>e.kind==="independent_settlement"&&e.act===actualCombined.id),"unqualified combined act");
   need(actualCombined.inputs.every(actId=>leaves.some(id=>this.state.nodes[id].occurrences.some(o=>o.receipt===receipt.id&&o.act===actId))),"combined product did not actually consume the constituent acts");
   product={op:actualCombined.operation.op,origin:actualCombined.id,inputs:clone(actualCombined.inputs),effect:clone(actualCombined.effect)};
  }
  const id=this.addNode({kind:"composition",children,person:receipt.person,origin:receipt.id,meaning,...(product?{product}:{})});
  this.state.roots.push(id);return id;
 }
 leaves(id){const n=this.state.nodes[id];need(n,"unknown node "+id);return n.kind==="constituent"?[id]:n.children.flatMap(x=>this.leaves(x));}
 current(id){return this.state.nodes[id].versions.at(-1);}
 replace(id,receipt,priorAct,newAct,meaning){
  this.bank(receipt);const node=this.state.nodes[id],old=this.current(id);
  need(old.branches.length===1,"replace needs explicit branch scope");
  const before=fromAct(receipt,priorAct),after=fromAct(receipt,newAct);
  need(equivalent(this.sem,old.branches[0],before),"no actual prior exercise of target constitution");
  need(receipt.acts.indexOf(priorAct)<receipt.acts.indexOf(newAct),"no resumed own exertion");
  // A semantic construction, not logical consequence of a negative event:
  // transpose the actually performed recoil onto the earlier operative
  // contact, using the very same concrete own/other/material identities.
  const m=this.sem.align(before,{facts:old.branches[0].contact});
  need(m.length===1,"ambiguous historical correspondence");
  const revised=translateOperation(after.operation,m[0]);need(revised,"new act cannot be expressed on conserved contact");
  const branch={contact:clone(old.branches[0].contact),operation:revised,origin:after.origin,priorExercise:before.origin};
  node.versions.push({version:old.version+1,meaning,branches:[branch],cause:{receipt:receipt.id,before:before.origin,after:after.origin,scope:"semantic transposition of actual changed own proceeding, not deduced generalization"}});
  this.state.transactions.push({kind:"reconstitution",node:id,receipt:receipt.id,from:old.version,to:old.version+1});
 }
 differentiate(id,receipt,act,meaning){
  this.bank(receipt);const node=this.state.nodes[id],old=this.current(id),newBranch=fromAct(receipt,act);
  // The new relation must contain a witnessed stricter contact than a
  // retained existing branch. No individual person is an exception key.
  const applicable=old.branches.flatMap(b=>matching(this.sem,b,{facts:newBranch.contact}));
  need(applicable.some(x=>x.bound.length<newBranch.contact.length&&subset(x.bound,newBranch.contact)),"no witnessed differentiating relation");
  node.versions.push({version:old.version+1,meaning,branches:[...clone(old.branches),newBranch],cause:newBranch.origin});
  node.occurrences.push(newBranch.origin);this.state.transactions.push({kind:"differentiation",node:id,receipt:receipt.id,from:old.version,to:old.version+1});
 }
 candidates(id,present){
  const v=this.current(id),all=v.branches.flatMap(b=>matching(this.sem,b,present));
  // A more fully constituted local continuation replaces the less
  // articulated alternative ONLY within this very constituent, on the
  // same bound own/other/material relation. No global winner or score.
  const more=(x,y)=>x.act.target===y.act.target&&x.act.current===y.act.current&&x.act.object===y.act.object&&x.bound.length>y.bound.length&&subset(y.bound,x.bound);
  return all.filter(y=>!all.some(x=>more(x,y))).map(x=>({...x,node:id,version:v.version}));
 }
 realize(world){
  const present=world.surface();if(!present.accessible)return {productions:[],compositions:[],settlements:[],interference:[]};
  const reachable=[...new Set(this.state.roots.flatMap(id=>this.leaves(id)))];
  const byNode=Object.fromEntries(reachable.map(id=>[id,this.candidates(id,present)]));
  // Nested co-productions are resolved after actual leaf settlement.
  // Shared leaf identities are not counted repeatedly or given more votes.
  // A constituent is also productive outside its old whole when its actual
  // consumed relation is available. Its historical parents remain intact.
  const productions=Object.values(byNode).flat(),uniq=new Map();
  for(const x of productions){const key=canonical(x.act);if(!uniq.has(key))uniq.set(key,{act:x.act,consumers:[]});uniq.get(key).consumers.push({id:x.node,version:x.version,origin:x.origin});}
  const channels={};for(const x of uniq.values()){
   const channel=["reach","reach_waiting","draw_back"].includes(x.act.op)?"hand":x.act.op==="voice_continue"||x.act.op==="phrase_answer"?"voice":"unknown";
   (channels[channel]??=[]).push(x);
  }
  const settlements=[],interference=[];
  for(const [channel,x] of Object.entries(channels)){
   if(x.length>1){interference.push({channel,acts:x});continue;}
   settlements.push({production:x[0],actual:world.perform(x[0].act)});
  }
  const assembled=[],memo=new Map();
  const walk=id=>{
   if(memo.has(id))return memo.get(id);
   const n=this.state.nodes[id];let a=[];
   if(n.kind==="constituent"){
    a=settlements.filter(s=>s.actual.state==="settled"&&s.production.consumers.some(c=>c.id===id)).map(s=>s.actual);
   }else if(n.person===world.person){
    const groups=n.children.map(walk);
    if(groups.every(g=>g.length>0)){
     const input=[...new Map(groups.flat().map(x=>[x.id,x])).values()];
     const combined=n.product?world.couple(input):null;
     assembled.push({id,children:clone(n.children),actualConstituentActs:input.map(x=>x.id),combined});
     a=n.product?(combined.state==="settled"?[...input,combined]:[]):input;
    }
   }
   memo.set(id,a);return a;
  };
  for(const id of this.state.roots)walk(id);
  return {productions,compositions:assembled,settlements,interference};
 }
 snapshot(){return clone(this.state);}
}
return {Encounter,Medium,fromAct,equivalent,need,clone};
