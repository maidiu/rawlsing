function postureCourt(){
 const clone=x=>JSON.parse(JSON.stringify(x)),rnd=x=>Math.round(x*1e6)/1e6,clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sum=x=>x.reduce((a,b)=>a+b,0),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const checks=[],check=(name,actual,expected)=>checks.push({name,actual,expected,match:eq(actual,expected)});
 // Continuous, currently available relational characteristics, not adult identities or moral classes.
 // 0..1: sound abruptness, incoming movement, rhythmic contour, body-scale, visual contrast.
 const cues={
  father:[.15,.55,.80,.85,.20],
  visitor:[.25,.65,.72,.82,.26],
  sharp:[.72,.80,.66,.84,.30],
  aunt:[.28,.46,.75,.55,.25],
  unrelated:[.10,.05,.12,.10,.91],
  changed:[.20,.25,.75,.80,.22],
  across:[.10,.04,.75,.36,.22]
 };
 const source=(id,features,policy)=>({id,features:clone(features),policy});
 const sources={
  father:source("father",cues.father,"responsive"),
  stranger:source("stranger",cues.visitor,"aversive"),
  aunt:source("aunt",cues.aunt,"responsive"),
  unfamiliar:source("unfamiliar",cues.changed,"responsive"),
  sharp:source("sharp",cues.sharp,"aversive"),
  object:source("object",cues.unrelated,"quiet"),
  across:source("father",cues.across,"responsive")
 };
 const opts=["near","edge","away"];
 const depth={near:1,edge:.45,away:0};
 // All state changes use actual receipts, never provider interpretation or source's hidden policy.
 // Opportunity is separately supplied by the physical encounter.
 function similarity(a,b){
  return Math.exp(-4*sum(a.map((v,i)=>(v-b[i])**2))/a.length);
 }
 function contextual(a,b){
  // Product of continuous overlap and independently experienced relation of bodily distance.
  return similarity(a.features,b.features)*Math.exp(-3*(depth[a.route]-depth[b.route])**2);
 }
 class Actor{
  constructor(state=null){Object.assign(this,state?clone(state):{t:0,serial:0,episodes:[],exposures:[],links:[],carry:{a:0,w:0},ledger:[]})}
  state(){return clone({t:this.t,serial:this.serial,episodes:this.episodes,exposures:this.exposures,links:this.links,carry:this.carry,ledger:this.ledger})}
  tick(dt=1){this.t+=dt;this.carry={a:rnd(this.carry.a*.55**dt),w:rnd(this.carry.w*.68**dt)}}
  fields(features,route,{cut=null,noLinks=false,noCarry=false,localOnly=false}={}){
   const context={features,route},parts=[];
   for(const e of this.episodes){
    if(cut===e.id)continue;
    const k=contextual(context,e);
    // Trace-specific modulation retained independently of trace itself. A new actual episode
    // can become a signed condition of expression of an old episode in a similar situation.
    const suppression=[0,0];
    if(!noLinks)for(const l of this.links)if(l.target===e.id&&l.from!==cut){
     const p=this.episodes.find(v=>v.id===l.from);if(!p)continue;
     const local=contextual(context,p);
     suppression[l.channel]+=l.amount*local;
    }
    const eff=e.mass.map((m,j)=>m*k*Math.exp(-suppression[j]));
    parts.push({id:e.id,k:rnd(k),raw:e.mass.map(m=>rnd(m*k)),eff:eff.map(rnd),suppression:suppression.map(rnd)});
   }
   const totals=[0,1].map(j=>sum(parts.map(p=>p.eff[j])));
   const carry=noCarry?[0,0]:[this.carry.a,this.carry.w];
   // Saturating movement fields, not mutually exclusive probabilities.
   const a=1-Math.exp(-(totals[0]+carry[0])*.55),w=1-Math.exp(-(totals[1]+carry[1])*.55);
   return {a:rnd(a),w:rnd(w),parts,totals:totals.map(rnd),carry};
  }
  offer(features,{proposals=opts,cut=null,noLinks=false,noCarry=false,force=null}={}){
   const f=Object.fromEntries(opts.map(r=>[r,this.fields(features,r,{cut,noLinks,noCarry})]));
   // Basal availability and a simple material recruitment rule are granted; no social goals.
   // Near needs positive recruitment and tolerable withdrawal; edge can remain available
   // even while near is obstructed. Away is an actual possible action, not negative reward.
   const scores={near:rnd(.12+1.05*f.near.a-1.42*f.near.w),
     edge:rnd(.09+.75*f.edge.a-.68*f.edge.w),away:rnd(.03+.38*(proposals.includes("near")?f.near.w:proposals.includes("edge")?f.edge.w:0))};
   const available=opts.filter(r=>proposals.includes(r));
   let route=force??available.reduce((best,r)=>best===null||scores[r]>scores[best]?r:best,null);
   return {route,fields:f,scores,proposals:clone(proposals),externallyForced:force!==null};
  }
  receive({features,source,offer,settlement,dt=1,learn=true}){
   const {route,fields}=offer;
   // Access and actual effect separate from event occurrence, prior offer, or author intent.
   const actual=settlement.received;
   if(!actual){this.ledger.push({t:this.t,source,route,actual:null,offer:{scores:offer.scores},formed:null});return null}
   const context={features:clone(features),route};
   const opportunity=clamp(actual.opportunity),movement=[clamp(actual.support,0,4),clamp(actual.disruption,0,4)];
   // Novelty depends on past actual accessible encounters, not source identity or semantic tags.
   const prior=this.exposures.map(e=>contextual(context,e));
   const density=sum(prior),novelty=1/(1+.22*density);
   // Intensity nonlinearity grants a possible high-impact center; repetition accumulates with
   // decreasing increment, but neither novelty nor count is a reward.
   const mass=movement.map(m=>rnd(opportunity*(.35*m+.48*m*m)*(.38+.62*novelty)));
   const existing=fields[route];const formed={id:`e${++this.serial}`,t:this.t,source,features:clone(features),route,
       movement,mass,novelty:rnd(novelty),opportunity,receipt:clone(actual)};
   const newLinks=[];
   if(learn){
    this.episodes.push(formed);this.exposures.push(context);
    // Actual contradiction of an expressed movement in an adequately sampled encounter:
    // if one channel is strongly solicited but materially absent, and another is actually
    // realized, the new event becomes a local countercondition on the prior expression.
    // Same rule for both channels; no "safe person"/"repair" marker. No link through no access.
    for(let j=0;j<2;j++){
     if(movement[1-j]<.35||movement[j]>.15||opportunity<.6)continue;
     for(const part of existing.parts){
      if(part.eff[j]<.055)continue;
      const amount=rnd(Math.min(1.25,.68*movement[1-j]*opportunity*part.k));
      if(amount>0){const l={from:formed.id,target:part.id,channel:j,amount,t:this.t};this.links.push(l);newLinks.push(l)}
     }
    }
   }
   // Short-lived actual bodily/postural carry survives encounter boundaries, but not indefinite time.
   this.carry={a:rnd(clamp(this.carry.a+.28*movement[0]*opportunity,0,3)),w:rnd(clamp(this.carry.w+.45*movement[1]*opportunity,0,3))};
   this.ledger.push({t:this.t,source,route,actual:clone(actual),offer:{scores:offer.scores},formed:learn?formed.id:null,newLinks,carry:clone(this.carry)});
   return {formed:learn?formed:null,newLinks,carry:clone(this.carry)};
  }
 }
 class World{
  constructor(state=null){Object.assign(this,state?clone(state):{t:0,ledger:[],people:{father:{offers:0,contacts:0},stranger:{offers:0,contacts:0},aunt:{offers:0,contacts:0},unfamiliar:{offers:0,contacts:0},sharp:{offers:0,contacts:0},object:{offers:0,contacts:0}}})}
  state(){return clone({t:this.t,ledger:this.ledger,people:this.people})}
  advance(src,route,{dt=1,policy=null,block=false,intensity=1,openEdge=false,interrupted=false,remote=false}={}){
   this.t+=dt;const person=this.people[src.id],p=policy??src.policy;person.offers++;
   // Distinct independent sources, allowed to refuse or initiate and vary consequences.
   // No access to psychic state. World material effect is not an inferred motive.
   let outcome=null;
   if(route!==null&&!block){
    if(p==="responsive"){
     if(route==="near"){outcome={support:1.1*intensity,disruption:0,opportunity:1};person.contacts++}
     else if(route==="edge"&&openEdge)outcome={support:.8*intensity,disruption:0,opportunity:.85};
     else if(route==="edge")outcome={support:.35*intensity,disruption:0,opportunity:.35};
     else if(route==="away"&&remote)outcome={support:.8*intensity,disruption:0,opportunity:.7,mediation:"independently-received-at-distance"};
    }else if(p==="aversive"){
     if(route==="near"){outcome={support:0,disruption:3.2*intensity,opportunity:1};person.contacts++}
     else if(route==="edge"){outcome={support:0,disruption:.8*intensity,opportunity:.65}}
     // An independent loud movement can materially reach a withdrawing child.
     else if(interrupted)outcome={support:0,disruption:.8*intensity,opportunity:.55};
    }else if(p==="mixed"&&route==="near"){
     outcome={support:1.1*intensity,disruption:1.2*intensity,opportunity:1};person.contacts++;
    }else if(p==="quiet"&&route!=="away")outcome={support:0,disruption:0,opportunity:.8};
   }
   const event={t:this.t,source:src.id,offered:clone(src.features),route,policy:p,received:outcome,person:clone(person)};
   this.ledger.push(event);return event;
  }
 }
 function step(a,w,src,config={}){
  const dt=config.dt??1;a.tick(dt);
  const offer=a.offer(src.features,config);const settlement=w.advance(src,offer.route,config);
  const update=a.receive({features:src.features,source:src.id,offer,settlement,learn:config.learn??true});
  return {source:src.id,t:a.t,route:offer.route,offer,settlement,update};
 }
 function short(x){return {source:x.source,t:x.t,route:x.route,a:x.offer.fields.near.a,w:x.offer.fields.near.w,edgeA:x.offer.fields.edge.a,edgeW:x.offer.fields.edge.w,scores:x.offer.scores,actual:x.settlement.received,formation:x.update?.formed?.id??null}}
 function seed(){
  const a=new Actor(),w=new World(),trace=[];
  // Repeated actual positive coactivity. First route is materially supported by basal
  // availability; exploration and bodily positioning are not treated as prior preference.
  for(let i=0;i<5;i++)trace.push(step(a,w,sources.father,{dt:3,force:i===0?"near":null}));
  return {actor:a.state(),world:w.state(),trace};
 }
 const initial=seed();
 function fork(s){return [new Actor(s.actor),new World(s.world)]}
 function probe(a,src,opts={}){const b=new Actor(a.state());b.tick(opts.dt??5);const p=b.offer(src.features,opts);return {route:p.route,a:p.fields.near.a,w:p.fields.near.w,edgeA:p.fields.edge.a,edgeW:p.fields.edge.w,scores:p.scores,parts:p.fields.near.parts}}
 function snapshot(a){return Object.fromEntries(Object.entries(sources).map(([k,s])=>[k,probe(a,s,{dt:6})]))}
 function run({shock="strong",repair="none",count=0,noLearning=false,shockSource="stranger",mixed=false}={}){
  const [a,w]=fork(initial),trace=[];
  // One encounter from the independently proceeding source; own participation supplied only
  // in a diagnostic bodily-position intervention if it would otherwise not occur.
  const shockCfg={force:"near",dt:4,intensity:shock==="mild"?.25:1,policy:shock==="null"?"quiet":mixed?"mixed":"aversive",learn:!noLearning};
  if(shock!=="none")trace.push(step(a,w,sources[shockSource],shockCfg));
  const beforeRepair=snapshot(a),shockState=a.state(),shockWorld=w.state();
  for(let i=0;i<count;i++){
   const across=["across","acrossBlocked","acrossRefused","acrossOther","remote","remoteOther","remoteBlocked","remoteRefused"].includes(repair);
   const remote=repair.startsWith("remote");
   const src=across?((repair==="acrossOther"||repair==="remoteOther")?{...sources.across,id:"aunt"}:sources.across):repair==="other"?sources.aunt:repair==="unrelated"?sources.object:sources.father;
   const cfg={dt:3,openEdge:repair==="adapted"||across,block:["blocked","acrossBlocked","remoteBlocked"].includes(repair),remote,...(across?{proposals:["edge","away"]}:{})};
   if(repair==="acrossRefused"||repair==="remoteRefused")cfg.policy="refuse";
   if(repair==="forced")cfg.force="near"; // diagnostic external opportunity, not spontaneous choice.
   if(repair==="silence")cfg.policy="refuse";
   trace.push(step(a,w,src,cfg));
  }
  return {trace,shockState,shockWorld,beforeRepair,after:snapshot(a),actor:a.state(),world:w.state()};
 }
 const live=run(),nullArm=run({shock:"null"}),mild=run({shock:"mild"}),mixed=run({mixed:true}),
 noReceipt=run({noLearning:true}),noShock=run({shock:"none"}),
 repair=run({repair:"adapted",count:10}),ordinary=run({repair:"ordinary",count:10}),
 blocked=run({repair:"blocked",count:10}),silent=run({repair:"silence",count:10}),
 unrelated=run({repair:"unrelated",count:10}),different=run({repair:"other",count:10}),
 forced=run({repair:"forced",count:4});
 // Repeated mild seemingly isomorphic actual encounters with separate sources, same outcome law.
 function repeated(){
  const [a,w]=fork(initial),trace=[];
  for(let i=0;i<8;i++)trace.push(step(a,w,i%2?sources.sharp:sources.stranger,{force:"near",dt:4,intensity:.27}));
  return {trace,actor:a.state(),world:w.state(),after:snapshot(a)};
 }
 const repetition=repeated();
 const strongId=live.trace[0].update.formed.id,liveActor=new Actor(live.actor);
 const baseline=new Actor(initial.actor);
 const control={before:snapshot(baseline),after:live.after,
   ablateCenter:Object.fromEntries(Object.entries(sources).map(([k,s])=>[k,probe(liveActor,s,{cut:strongId,dt:6})])),
   longGap:Object.fromEntries(Object.entries(sources).map(([k,s])=>[k,probe(liveActor,s,{dt:100})])),
   noCarry:Object.fromEntries(Object.entries(sources).map(([k,s])=>[k,probe(liveActor,s,{noCarry:true,dt:6})])),
   repairedNoLinks:probe(new Actor(repair.actor),sources.father,{noLinks:true,dt:6})};
 const across=run({repair:"across",count:12}),acrossBlocked=run({repair:"acrossBlocked",count:12}),
 acrossRefused=run({repair:"acrossRefused",count:12}),acrossOther=run({repair:"acrossOther",count:12}),
 remote=run({repair:"remote",count:12}),remoteOther=run({repair:"remoteOther",count:12}),
 remoteBlocked=run({repair:"remoteBlocked",count:12}),remoteRefused=run({repair:"remoteRefused",count:12});
 const histories={live,nullArm,mild,mixed,noReceipt,noShock,repair,ordinary,blocked,silent,unrelated,different,forced,repetition,across,acrossBlocked,acrossRefused,acrossOther,remote,remoteOther,remoteBlocked,remoteRefused};
 const summary={initial:initial.trace.map(short),histories:Object.fromEntries(Object.entries(histories).map(([k,v])=>[k,{trace:v.trace.map(short),after:Object.fromEntries(Object.entries(v.after).map(([id,p])=>[id,{route:p.route,a:p.a,w:p.w}])),links:v.actor.links.length,episodes:v.actor.episodes.length,world:v.world.people}])),controls:control};
 check("positive prior exercise acquired",initial.trace.at(-1).route,"near");
 check("strong encounter alters independent father's recruitment",live.after.father.route!=="near",true);
 check("positive acquisitions remain exactly unchanged",live.actor.episodes.slice(0,initial.actor.episodes.length),initial.actor.episodes);
 check("attraction and withdrawal coexist in father relation",live.after.father.a>.5&&live.after.father.w>.5,true);
 check("mere no-effect encounter does not produce shock pattern",nullArm.after.father.route,"near");
 check("shock intensity changes standing expression",live.after.father.w>mild.after.father.w,true);
 check("unfamiliar unrelated material not identical to father",live.after.object.w<live.after.father.w,true);
 check("cross-source effect does not require identity",live.after.aunt.w>.2,true);
 check("center cut restores earlier exercise",control.ablateCenter.father.route,"near");
 check("long gap cannot erase durable formation",control.longGap.father.route!=="near",true);
 check("no durable learning leaves no durable new episode",noReceipt.actor.episodes.length,initial.actor.episodes.length);
 check("repeat mild episodes build standing withdrawal",repetition.after.father.w>mild.after.father.w,true);
 check("actual mixed effect retains both channel masses",mixed.trace[0].update.formed.mass.every(x=>x>0),true);
 check("blocked repair no new formation",blocked.actor.episodes.length,live.actor.episodes.length);
 check("refusal no new formation",silent.actor.episodes.length,live.actor.episodes.length);
 check("actual adapted encounters acquire local counterconditions",repair.actor.links.length>live.actor.links.length,true);
 check("adapted repair produces changed future own participation",repair.after.father.route,"near");
 check("repair does not remove original adverse episode",repair.actor.episodes.find(x=>x.id===strongId),live.actor.episodes.find(x=>x.id===strongId));
 check("local countercondition cut changes repaired standing withdrawal",control.repairedNoLinks.w>repair.after.father.w,true);
 check("independently proceeding father receives different actual future contact",repair.world.people.father.contacts>ordinary.world.people.father.contacts,true);
 check("positive and negative exposure are not global vital state",live.after.father.w>live.after.object.w,true);
 check("preserved attraction remains operative despite suppression",live.after.father.a>0&&live.after.father.w>.5,true);
 check("across-room invitation without actual access can remain ineffective",across.trace.slice(1).every(x=>x.settlement.received===null),true);
 check("independent distant receipt occurs while withdrawal still governs own positioning",remote.trace[1].route==="away"&&remote.trace[1].settlement.received?.mediation==="independently-received-at-distance",true);
 check("distant material can produce actual acquisition",remote.actor.episodes.length>live.actor.episodes.length,true);
 check("distant actual receipt eventually changes own participation",remote.trace.slice(1).some(x=>x.route==="edge"&&!x.offer.externallyForced),true);
 check("blocked distant material no acquisition",remoteBlocked.actor.episodes.length,live.actor.episodes.length);
 check("independently refused distant material no acquisition",remoteRefused.actor.episodes.length,live.actor.episodes.length);
 check("distant formation reduces standing original withdrawal by at least .05",remote.after.father.w<live.after.father.w-.05,true);
 check("other independent source yields same received-material trajectory",remoteOther.trace.map(x=>x.route),remote.trace.map(x=>x.route));
 check("father independently receives no new close contact during aunt's distant formation",remoteOther.world.people.father.contacts,live.world.people.father.contacts);
 check("other source formation can change later father responsiveness",remoteOther.after.father.w<live.after.father.w-.05,true);
 check("old adverse episode preserved through distant formation",remote.actor.episodes.find(x=>x.id===strongId),live.actor.episodes.find(x=>x.id===strongId));
 check("local counterconditions can change original response after actual positioned encounters",probe(new Actor(forced.actor),sources.father,{noLinks:true,dt:6}).w>forced.after.father.w,true);
 // Actual generic proposal rival: same present encounter, broad vocabulary and even an explicit
 // suggestion to approach. The suggestion is not a formed movement. A model-only bypass can
 // nonetheless directly choose near; it is a real alternate causal pathway, not banned.
 const sem={};
 for(const [id,s] of [["unformed",initial],["formed",{actor:live.actor,world:live.world}]]){
  const [a,w]=fork(s);
  const sameProposal=["near","edge","away"];
  const actual=step(a,w,sources.father,{proposals:sameProposal,dt:6,openEdge:true});
  const [b,z]=fork(s);
  const bypass=step(b,z,sources.father,{force:"near",dt:6,openEdge:true});
  sem[id]={proposal:sameProposal,operative:short(actual),modelOnlyBypass:short(bypass),actualActor:a.state(),bypassActor:b.state()};
 }
 check("same semantic affordances different historical exercise",sem.unformed.operative.route!==sem.formed.operative.route,true);
 check("generic bypass can realize equivalent near action",sem.formed.modelOnlyBypass.route,sem.unformed.modelOnlyBypass.route);
 check("bypass does not erase standing old episode",sem.formed.bypassActor.episodes.find(x=>x.id===strongId),live.actor.episodes.find(x=>x.id===strongId));
 return {grade:"SYNTHETIC_RELATIONAL_POSTURE",checks,initial,histories,controls:control,semanticRival:sem,summary,
  limits:["No empirical childhood model, diagnosis, trauma calibration or claim that these are exhaustive RŪḤ movements.","Independent sources have authored material policies, no developed psychic history. Sensory geometry, bodily transduction, motor routes, basal recruitment, intensity curve, time constants and countercondition rule granted.","Attraction/withdrawal are nonexclusive conditional fields, not positive/negative moral value or global RŪḤ scalar. The field is an approximation, not a claim of neural or theological identity.","Own participation constrains subsequent receipt; independently reaching interruption possible. A forced route is recorded distinctly, not evidence of freely recruited activity.","Counterconditions require adequate actual experience; explicit opportunity measure is supplied by material apparatus and is not an empirical measure of what an experience disproves.","No independently invoked LLM; generic proposal rival uses shared options and an explicit bypass. Actual semantic integration requires separately qualified event construction and future consumption."]};
}
console.log(JSON.stringify(postureCourt(),null,2));
