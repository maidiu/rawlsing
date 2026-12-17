function transformationCourt(seed){
 const clone=x=>JSON.parse(JSON.stringify(x)),round=x=>Math.round(x*1e8)/1e8;
 const checks=[],check=(name,actual,expected)=>checks.push({name,actual,expected,match:JSON.stringify(actual)===JSON.stringify(expected)});
 class Actor{
  constructor(s,energy=100){this.cells=clone(s.cells);this.renewal=clone(s.learned);this.precursor=clone(s.precursor);this.transform=clone(s.transform??{});this.x=[0,0];this.energy=energy;this.cost={start:0,act:0,positive:0}}
  spend(n,k){const c=Math.min(n,this.energy);this.energy=round(this.energy-c);this.cost[k]=round(this.cost[k]+c);return c}
  start(surface){const rows=Object.entries(this.cells).filter(([,c])=>c.obs.surface===surface&&c.n>=2);
   const actions=[...new Set(rows.map(([,c])=>{const i=c.count.findIndex(n=>n===c.n);return i<0?"ambiguous":i===0?null:i-1}))];
   const m=actions.length===1&&actions[0]!=="ambiguous"?actions[0]:null;
   if(m!==null&&this.energy>=1){this.spend(1,"start");this.x[m]=100}return {m,witnesses:rows.map(([k])=>k)}}
  selection(){
   const gain=(m,a)=>{const q=this.precursor[`${m}:${a}`];return q&&q.n>=2?q.sum/q.n:0};
   const currents=[0,1].map(a=>[0,1].reduce((s,m)=>this.x[m]<50?s:s+this.x[m]/100*(gain(m,a)-gain(m,1-a)),0));
   const action=Math.max(...currents)<=.01||Math.abs(currents[0]-currents[1])<=.01?null:currents[0]>currents[1]?0:1;
   return {action,currents:currents.map(round)}
  }
  exert(a){if(a===null||this.energy<1||!this.x.some(x=>x>=50))return null;this.spend(1,"act");return {act:a,prior:this.x.slice()}}
  apply(delta){
   // A signed change. Loss is actual, not a negative reward; loss does not refill resources.
   // All positive material exertion is paid proportionally if resources are scarce.
   const before=this.x.slice();
   const desired=before.map((x,j)=>Math.max(0,Math.min(100,x+delta[j]))-x);
   const positive=desired.reduce((n,x)=>n+Math.max(0,x),0);
   const paid=this.spend(positive/100,"positive");const ratio=positive===0?0:paid*100/positive;
   this.x=before.map((x,j)=>round(x+(desired[j]<0?desired[j]:desired[j]*ratio)));
   return this.x.map((x,j)=>round(x-before[j]));
  }
  receive(token,{dt=1,contact=null,motor=true,learn=true,policy="average",cut=false}={}){
   this.x=this.x.map(v=>round(v*.6**dt));
   const before=this.x.slice();let requested=[0,0],support=[],status="no-coupling";
   const active=[0,1].filter(i=>before[i]>=50);
   if(motor&&contact!==null&&active.length){
    // Direct physical adapter; independent world supplied, observed effect not labels.
    requested=[0,1].map(j=>active.reduce((s,i)=>s+before[i]*contact[i][j],0));status="physical";
   }else if(motor&&token!==null&&!cut&&active.length){
    for(const i of active){
     const rows=this.transform[`${i}:${token}`];
     if(rows&&rows.length>=2){
      const distinct=[...new Set(rows.map(x=>JSON.stringify(x)))];
      if(policy==="strict"&&distinct.length!==1){support.push({i,kind:"conflict",rows:clone(rows)});continue}
      const vector=[0,1].map(j=>rows.reduce((s,v)=>s+v[j],0)/rows.length);
      requested=requested.map((x,j)=>x+before[i]*vector[j]);support.push({i,kind:"transformation",vector});
      status="acquired-transform";
     }else{
      const q=this.renewal[`${i}:${token}`],g=q&&q.n>=2?q.sum/q.n:0;
      if(g>0){requested[i]+=before[i]*g;support.push({i,kind:"prior-renewal",g});status="prior-renewal"}
     }
    }
   }
   const actual=this.apply(requested);
   // Identifiability boundary: one active coordinate is enough to observe the whole signed vector.
   // No claim to have separated overlapping simultaneous contributors.
   if(learn&&contact!==null&&token!==null&&motor&&active.length===1){
    const i=active[0],key=`${i}:${token}`,row=this.transform[key]??=[];
    row.push(actual.map(v=>round(v/before[i])));
   }
   return {token,before,requested:requested.map(round),actual,after:this.x.slice(),support,status};
  }
  state(){return {cells:clone(this.cells),learned:clone(this.renewal),precursor:clone(this.precursor),transform:clone(this.transform)}}
  account(initial){return {initial,remaining:this.energy,cost:clone(this.cost),residual:round(initial-this.energy-Object.values(this.cost).reduce((a,b)=>a+b,0))}}
 }
 // Physical law for a directly witnessed adapter. Later absent.
 // Each row is signed change relative to the activity that actually reaches it.
 const hold=[[2/3,0],[0,2/3]],cross=[[-1,5/3],[5/3,-1]],loss=[[-1,0],[0,-1]];
 function train({reversed=false,ambiguous=false,extinguish=false,replay=null,blocked=false}={}){
  const a=new Actor(seed),ledger=[],trace=[];
  for(let i=0;i<16;i++){
   const m=Math.floor(i/8),token=Math.floor(i/4)%2?"s":"r";
   a.x=[0,0];const entry=a.start(m?"glass":"grain"),own=a.exert(i%2);
   let M=token===(reversed?"s":"r")?cross:hold;
   if(ambiguous&&token==="r")M=i%2?cross:hold;
   if(extinguish&&token==="r")M=loss;
   const packet=replay?replay[i]:{token,contact:M};
   const event=a.receive(packet.token,{contact:packet.contact,motor:!blocked});
   ledger.push({i,own,packet:clone(packet),producer:replay?"recording":"independent-adapter"});
   trace.push({entry,own,event});
  }
  return {state:a.state(),ledger,trace,account:a.account(100)}
 }
 const main=train(),reverse=train({reversed:true}),ambiguous=train({ambiguous:true}),extinguish=train({extinguish:true}),
 replay=train({replay:main.ledger.map(x=>x.packet)}),blocked=train({blocked:true});
 function probe(s,{surface="grain",token="r",policy="average",cut=false,motor=true,dt=1,afterSteps=4,energy=40}={}){
  const a=new Actor(s,energy),entry=a.start(surface),first=a.receive(token,{policy,cut,motor,dt,learn:false});
  const next=a.selection(),trace=[],ledger=[];
  for(let i=0;i<afterSteps;i++){
   const option=a.selection(),own=a.exert(option.action);
   const returned=own?["p","q"][own.act]:null;
   const independent={i,own,returned,owner:returned?"peer":null};ledger.push(independent);
   const receipt=a.receive(returned,{learn:false,policy});trace.push({option,own,receipt});
  }
  return {entry,first,next,trace,ledger,acts:trace.map(t=>t.own?.act??null),final:a.x.slice(),account:a.account(energy)};
 }
 const arms={cross:probe(main.state),preserve:probe(reverse.state),otherDirection:probe(main.state,{surface:"glass"}),
  extinguish:probe(extinguish.state),ambiguousAverage:probe(ambiguous.state),ambiguousStrict:probe(ambiguous.state,{policy:"strict"}),
  blockedFormation:probe(blocked.state),motorBlock:probe(main.state,{motor:false}),cut:probe(main.state,{cut:true}),
  late:probe(main.state,{dt:2}),cold:probe(main.state,{surface:null}),unseen:probe(main.state,{token:"unseen"}),
  limitedResource:probe(main.state,{energy:1.5})};
 check("matched historical motor acts",main.trace.map(t=>t.own.act),reverse.trace.map(t=>t.own.act));
 check("matched historical token sequence",main.ledger.map(t=>t.packet.token),reverse.ledger.map(t=>t.packet.token));
 check("matched marginal physical adapter exposures",main.ledger.filter(x=>JSON.stringify(x.packet.contact)===JSON.stringify(cross)).length,reverse.ledger.filter(x=>JSON.stringify(x.packet.contact)===JSON.stringify(cross)).length);
 check("same exact visible replay state",main.state.transform,replay.state.transform);
 check("historically earned transformation produces other current",arms.cross.first.after,[0,100]);
 check("same receipt different history preserves original current",arms.preserve.first.after,[100,0]);
 check("crossed current recruits prior distinct means without new start",arms.cross.acts,[1,1,1,1]);
 check("preserved current recruits different means",arms.preserve.acts,[0,0,0,0]);
 check("opposite direction uses same learned vector mechanism",arms.otherDirection.first.after,[100,0]);
 check("historically acquired dissolution not growth",arms.extinguish.first.after,[0,0]);
 check("cut learned relation blocks transformation",arms.cut.first.after,[60,0]);
 check("motor blockade prevents transformation",arms.motorBlock.first.after,[60,0]);
 check("blocked formation lacks earned transform",arms.blockedFormation.first.after,[60,0]);
 check("no current no transformation",arms.cold.first.after,[0,0]);
 check("late receipt no viable active transform",arms.late.first.after,[36,0]);
 check("unseen material not assigned a transformation",arms.unseen.first.after,[60,0]);
 check("averaging contradictory transformations invents simultaneous state",arms.ambiguousAverage.first.after,[50,50]);
 check("invented simultaneous state cannot recruit a determinate precursor",arms.ambiguousAverage.next.action,null);
 check("strict conservation of contradiction abstains",arms.ambiguousStrict.first.after,[60,0]);
 check("resource cost constrains otherwise possible transformation",arms.limitedResource.first.after,[0,50]);
 check("all resource balances",Object.values(arms).map(x=>x.account.residual),Array(Object.keys(arms).length).fill(0));
 return {grade:"SYNTHETIC_ACQUIRED_SIGNED_RECONSTITUTION",checks,seed,trainings:{main,reverse,ambiguous,extinguish,replay,blocked},arms,
  limits:["This is a direct generalization from local scalar gain to signed vector change. Existing coordinates and material transduction laws are granted; the newly acquired organization is a relation between them, not the creation of a new coordinate or semantic end.",
   "Own physical change is measured under one-active-coordinate training; causal separation of simultaneous contributors is not established.",
   "The average interpolator can author a state never lived. Strict abstention is diagnostic, not a general solution to noisy or multidimensional historical contradiction.",
   "Positive exertion costs resources, and loss does not regenerate resource. The budget is a synthetic physical constraint, not a measure of human value.",
   "The direct adapter and motor alphabet are authored. No independent semantic model or empirical evidence."]};
}
const fs=require("node:fs"),p=require("node:path");
const seed=JSON.parse(fs.readFileSync(p.join(__dirname,"precursor_result.json"),"utf8")).trainings.direct.state;
console.log(JSON.stringify(transformationCourt(seed),null,2));
