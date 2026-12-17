function productCourt(seed){
 const copy=x=>JSON.parse(JSON.stringify(x)),rnd=x=>Math.round(x*1e7)/1e7,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const checks=[],check=(name,actual,expected)=>checks.push({name,actual,expected,match:eq(actual,expected)});
 class Actor{
  constructor(history={},energy=100){this.seed=copy(seed);this.routes=copy(history);this.x=[0,0];this.energy=energy;this.cost=0;this.open=null;this.tick=0}
  pay(n){const p=Math.min(this.energy,n);this.energy=rnd(this.energy-p);this.cost=rnd(this.cost+p);return p}
  mode(){const m=this.x.map((v,i)=>v>=50?i:null).filter(v=>v!==null);return m.length===1?m[0]:null}
  start(surface){const rows=Object.values(this.seed.cells).filter(c=>c.obs.surface===surface&&c.n>=2),choices=[...new Set(rows.map(c=>{let i=c.count.findIndex(n=>n===c.n);return i<1?null:i-1}))];if(choices.length===1&&choices[0]!==null&&this.energy>=1){this.pay(1);this.x[choices[0]]=100;}return this.mode()}
  exert(act){if(act===null||this.mode()===null||this.energy<1)return null;this.pay(1);return {act,mode:this.mode(),at:++this.tick}}
  receipt(token){
   this.x=this.x.map(v=>rnd(v*.6));const before=this.x.slice(),m=this.mode();let delta=[0,0];
   if(m!==null&&token!==null){
    const k=`${m}:${token}`,rows=this.seed.transform[k],q=this.seed.learned[k];
    if(rows&&rows.length>=2&&new Set(rows.map(JSON.stringify)).size===1)delta=rows[0].map(v=>v*before[m]);
    else if(q&&q.n>=2)delta[m]=before[m]*q.sum/q.n;
   }
   const wish=delta.map((v,j)=>Math.max(0,Math.min(100,before[j]+v))-before[j]),positive=wish.reduce((s,v)=>s+Math.max(v,0),0),paid=this.pay(positive/100);
   this.x=before.map((x,j)=>rnd(x+(wish[j]<0?wish[j]:positive?wish[j]*paid*100/positive:0)));
   return {token,before,after:this.x.slice(),mode:this.mode(),at:++this.tick};
  }
  ordinary(){const m=this.mode();if(m===null)return null;const scores=[0,1].map(a=>{const q=this.seed.precursor[`${m}:${a}`];return q&&q.n>=2?q.sum/q.n:0});return scores[0]===scores[1]?null:scores[0]>scores[1]?0:1}
  begin(own,receipt){this.open=own&&receipt.mode!==null?{own:copy(own),receipt:copy(receipt),productMode:receipt.mode}:null}
  bind(ownProduct,received,resumed,{cut=false}={}){
   // The participant must actually carry the earlier own episode into later activity.
   // No condition on whether source mode survived, no target or reward, no hidden world ownership.
   const o=this.open;
   if(cut||!o||!ownProduct||!received||!resumed||received.sign===null||
      o.productMode!==ownProduct.mode||received.effect.mode!==ownProduct.mode||
      resumed.mode!==ownProduct.mode||received.effect.at<=ownProduct.at||
      resumed.at<=received.effect.at||ownProduct.at<=o.receipt.at)return null;
   const key=JSON.stringify([o.own.mode,received.sign]),row=this.routes[key]??=[];
   const witness={source:o.own.act,sourceAt:o.own.at,receipt:o.receipt.token,productMode:ownProduct.mode,
       productAct:ownProduct.act,sign:received.sign,resumedAct:resumed.act,committedAt:resumed.at};
   row.push(witness);this.open=null;return witness;
  }
  solicit(sign,{cut=false}={}){
   const m=this.mode();if(m===null)return {act:null,kind:"no-current"};
   const rows=cut?[]:this.routes[JSON.stringify([m,sign])]??[],acts=[...new Set(rows.map(r=>r.source))];
   if(rows.length>=2&&acts.length===1)return {act:acts[0],kind:"product-conditioned",witnessCount:rows.length};
   if(rows.length>=2&&acts.length>1)return {act:this.ordinary(),kind:"unresolved-use-standing-route",witnessCount:rows.length};
   return {act:this.ordinary(),kind:"standing",witnessCount:rows.length};
  }
 }
 class World{
  constructor({reverse=false,alias=false,refuse=false,withhold=false,owner="peer",replay=null}={}){Object.assign(this,{reverse,alias,refuse,withhold,owner,replay,ledger:[],budget:1000})}
  transform(own){const token=own&&this.budget>=1?["s","r"][this.reverse?1-own.act:own.act]:null;if(token)this.budget--;this.ledger.push({kind:"transform",own,token});return token}
  product(own,i){
   let made=own&&!this.refuse&&this.budget>=1?{sign:this.alias?"mark":own.act===0?"amber":"violet",token:["p","q"][own.act]}:null;
   if(this.replay)made=copy(this.replay[i]);if(made&&this.budget>=1)this.budget--;else made=null;
   const delivered=this.withhold?null:made;
   this.ledger.push({kind:"product",own,made,delivered,owner:made?this.owner:null});return delivered;
  }
 }
 function train(opts={}){
  const a=new Actor(),w=new World(opts),trace=[];
  for(let i=0;i<8;i++){
   a.x=[0,0];a.open=null;const start=a.start("grain"),act=a.exert(i%2),token=w.transform(act),cross=a.receipt(token);a.begin(act,cross);
   const before=copy(a.routes),ownProduct=opts.blockProduct?null:a.exert(a.ordinary()),packet=w.product(ownProduct,i);
   const received=packet?{sign:packet.sign,effect:a.receipt(packet.token)}:null;
   const resumed=opts.noResume?null:a.exert(a.ordinary());
   const witness=a.bind(ownProduct,received,resumed,{cut:opts.cutTrace});
   trace.push({start,act,token,cross,before,ownProduct,packet,received,resumed,witness,after:copy(a.routes)});
  }
  return {routes:a.routes,trace,world:w.ledger,resource:{remaining:a.energy,spent:a.cost,residual:rnd(100-a.energy-a.cost)}};
 }
 const live=train(),reversed=train({reverse:true}),noProduct=train({blockProduct:true}),noResume=train({noResume:true}),
 cut=train({cutTrace:true}),refused=train({refuse:true}),withheld=train({withhold:true}),alias=train({alias:true}),captured=train({owner:"gate"}),
 replay=train({replay:live.trace.map(t=>t.packet)}),external=train({blockProduct:true,replay:live.trace.map(t=>t.packet)});
 const histories={live,reversed,noProduct,noResume,cut,refused,withheld,alias,captured,replay,external};
 function probe(routes,sign,{surface="grain",reverse=false,cut=false,refuse=false,withhold=false,energy=40}={}){
  const a=new Actor(routes,energy),w=new World({reverse,refuse,withhold});const initial=a.start(surface);
  const solicitation=a.solicit(sign,{cut}),act=a.exert(solicitation.act),token=w.transform(act),cross=a.receipt(token);
  const productAct=a.exert(a.ordinary()),packet=w.product(productAct,0),received=packet?{sign:packet.sign,effect:a.receipt(packet.token)}:null;
  const resumed=a.exert(a.ordinary());return {initial,solicitation,act,token,cross,productAct,packet,received,resumed,final:a.x,world:w.ledger,resource:{remaining:a.energy,spent:a.cost,residual:rnd(energy-a.energy-a.cost)}};
 }
 const arms={};
 for(const [k,h]of Object.entries(histories))arms[k]=probe(h.routes,k==="alias"?"mark":"violet",{reverse:k==="reversed"});
 Object.assign(arms,{unknown:probe(live.routes,"unknown"),amber:probe(live.routes,"amber"),cold:probe(live.routes,"violet",{surface:"unknown"}),ablation:probe(live.routes,"violet",{cut:true}),changedWorld:probe(live.routes,"violet",{reverse:true}),futureRefusal:probe(live.routes,"violet",{refuse:true}),futureWithholding:probe(live.routes,"violet",{withhold:true})});
 check("prior exact signed cross is consumed",live.trace[1].cross.mode,1);
 check("no route before actual post-transformation activity",live.trace[1].before[JSON.stringify([0,"violet"])]??null,null);
 check("product-side receipt and actual resumed exercise commits at later time",live.trace[1].witness.committedAt>live.trace[1].cross.at,true);
 check("same initial own acts, opposite world pairing",live.trace.map(t=>t.act.act),reversed.trace.map(t=>t.act.act));
 check("same signs marginally",live.trace.map(t=>t.packet.sign).sort(),reversed.trace.map(t=>t.packet.sign).sort());
 check("product sign recruits means of superseding source",arms.live.solicitation.act,1);
 check("opposite history recruits different means of supersession",arms.reversed.solicitation.act,0);
 check("supersession actually realized",arms.live.cross.mode,1);
 check("distinct product activity actually resumes",arms.live.resumed.mode,1);
 check("no product exercise no formation",Object.keys(noProduct.routes).length,0);
 check("mere produced product without subsequent own use no formation",Object.keys(noResume.routes).length,0);
 check("cut carried episode prevents binding",Object.keys(cut.routes).length,0);
 check("refused product no formation",Object.keys(refused.routes).length,0);
 check("withheld product no formation",Object.keys(withheld.routes).length,0);
 check("external replay with no actual producer exercise no formation",Object.keys(external.routes).length,0);
 check("same actor-visible packet sequence and own acts alias",replay.routes,live.routes);
 check("hidden ownership aliases",captured.routes,live.routes);
 check("conflicting product carrier preserves alternatives",arms.alias.solicitation.kind,"unresolved-use-standing-route");
 check("unknown carrier no new solicitation",arms.unknown.solicitation.kind,"standing");
 check("known preserved product recruits its own genesis",arms.amber.solicitation.act,0);
 check("source context absent cannot recruit",arms.cold.solicitation.act,null);
 check("operative cut removes transformation solicitation",arms.ablation.cross.mode,0);
 check("different independently proceeding world defeats earned relation",arms.changedWorld.cross.mode,0);
 check("resource conservation",Object.values(arms).map(v=>v.resource.residual),Array(Object.keys(arms).length).fill(0));
 return {grade:"SYNTHETIC_PRODUCT_SIDE_REENTRY",checks,seed,histories,arms,limits:["Carried local episode and explicit material carrier are granted; this is not unconscious memory or discovery of an intrinsic final end.","No retroactive change to source history: binding occurs after actual product-side use. Nevertheless it is a retrospective causal association within an ongoing episode; no proof of causal origin from exact replay.","World transform and product mappings, sensor vocabulary and act primitives are supplied. Learned carrier association is a contextual route, not desire for an absent world without any present material.","The post-product admission rule is a deliberately stronger evidential approximation, not a claim passive experience cannot constitute new organization.","The product already had a mode and usable precursor in the prior state; no new activity basis generated.","No external semantic model or biological qualification."]};
}
const fs=require("node:fs"),p=require("node:path");
const seed=JSON.parse(fs.readFileSync(p.join(__dirname,"transformation_result.json"),"utf8")).trainings.main.state;
console.log(JSON.stringify(productCourt(seed),null,2));
