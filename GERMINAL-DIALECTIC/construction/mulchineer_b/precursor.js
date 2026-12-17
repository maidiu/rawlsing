function precursorCourt(seed){
 const clone=x=>JSON.parse(JSON.stringify(x)),round=x=>Math.round(x*1e8)/1e8;
 const tokens=["p","q"];
 const checks=[],check=(name,actual,expected)=>checks.push({name,actual,expected,match:JSON.stringify(actual)===JSON.stringify(expected)});
 class Actor{
  constructor({cells,learned,precursor={}},energy=100){this.cells=clone(cells);this.learned=clone(learned);this.precursor=clone(precursor);this.x=[0,0];this.energy=energy;this.cost={start:0,act:0,renew:0}}
  spend(n,k){const c=Math.min(n,this.energy);this.energy=round(this.energy-c);this.cost[k]=round(this.cost[k]+c);return c}
  start(surface){const rows=Object.entries(this.cells).filter(([,c])=>c.obs.surface===surface&&c.n>=2);
   const as=[...new Set(rows.map(([,c])=>{const i=c.count.findIndex(n=>n===c.n);return i<0?"ambiguous":i===0?null:i-1}))];
   const m=as.length===1&&as[0]!=="ambiguous"?as[0]:null;
   if(m!==null&&this.energy>=1){this.spend(1,"start");this.x[m]=100}return {m,witnesses:rows.map(([k])=>k)}}
  gains(m,a){const p=this.precursor[`${m}:${a}`];return p&&p.n>=2?p.sum/p.n:0}
  propose({cut=false}={}){
   const currents=[0,1].map(a=>cut?0:[0,1].reduce((s,m)=>{
    if(this.x[m]<50)return s;
    return s+this.x[m]/100*(this.gains(m,a)-this.gains(m,1-a));
   },0));
   const action=Math.max(...currents)<=0.01||Math.abs(currents[0]-currents[1])<=0.01?null:currents[0]>currents[1]?0:1;
   return {action,currents:currents.map(round)};
  }
  exert(a,{blocked=false}={}){
   if(a===null||blocked||this.energy<1||!this.x.some(x=>x>=50))return null;
   this.spend(1,"act");return {primitive:a,prior:this.x.slice()};
  }
  receive(token,{dt=1,motor=true,cutRenewal=false}={}){
   this.x=this.x.map(x=>round(x*.6**dt));const before=this.x.slice(),delta=[0,0];
   if(token!==null&&motor&&!cutRenewal)for(let m=0;m<2;m++){
    const p=this.learned[`${m}:${token}`];const g=p&&p.n>=2?p.sum/p.n:0;
    if(before[m]<50)continue;
    delta[m]=round(this.spend(Math.min(100-before[m],before[m]*g)/100,"renew")*100);
    this.x[m]=round(this.x[m]+delta[m]);
   }
   return {token,before,delta,after:this.x.slice(),dt,motor};
  }
  acquire(exertion,receipt){
   // One local eligibility relation. No target token, other ID, success or reward.
   // The actually renewed process becomes newly coupled to the prior own exertion.
   if(!exertion||!receipt.motor)return;
   for(let m=0;m<2;m++)if(receipt.before[m]>=50&&exertion.prior[m]>=50){
    const k=`${m}:${exertion.primitive}`,p=this.precursor[k]??={n:0,sum:0};
    p.n++;p.sum=round(p.sum+receipt.delta[m]/receipt.before[m]);
   }
  }
  state(){return {cells:clone(this.cells),learned:clone(this.learned),precursor:clone(this.precursor)}}
  account(initial){return {initial,remaining:this.energy,cost:clone(this.cost),residual:round(initial-this.energy-Object.values(this.cost).reduce((a,b)=>a+b,0))}}
 }
 // Independently proceeding world: a product has its own origin, costs, disposition.
 // World physics/policy and primitive alphabet are granted. Actor receives only token.
 class World{
  constructor({rule="direct",replay=[],owner="peer",policy="accept",budget=100}={}){Object.assign(this,{rule,replay,owner,policy,budget,ledger:[]})}
  settle(own,trial){
   let token=null;const before=this.budget;
   if(own&&this.policy!=="refuse"&&this.budget>=1){
    this.budget--;token=this.rule==="direct"?tokens[own.primitive]:this.rule==="reverse"?tokens[1-own.primitive]:
      this.rule==="balanced"?tokens[Math.floor(trial/2)%2]:this.replay[trial];
   } else if(this.rule==="replay"&&this.policy!=="refuse"&&this.budget>=1){this.budget--;token=this.replay[trial]}
   const r={trial,own:clone(own),produced:token,owner:token===null?null:this.owner,
    delivered:this.policy==="withhold"?null:token,before,after:this.budget};
   this.ledger.push(r);return r;
  }
 }
 function learn({rule="direct",policy="accept",replay=[],owner="peer",block=false,late=false,cutRenewal=false,passive=false}={}){
  const a=new Actor(seed),w=new World({rule,policy,replay,owner}),trace=[];
  for(let i=0;i<16;i++){
   a.x=[0,0];const surface=Math.floor(i/8)===0?"grain":"glass",entry=a.start(surface);
   // A generic exploratory motor alternation; the ensuing actual effect is not supplied.
   const own=a.exert(i%2,{blocked:block||passive}),settlement=w.settle(own,i);
   const receipt=a.receive(settlement.delivered,{dt:late?2:1,cutRenewal});
   a.acquire(own,receipt);trace.push({entry,own,settlement,receipt});
  }
  return {state:a.state(),trace,world:w.ledger,account:a.account(100)};
 }
 const direct=learn(),reverse=learn({rule:"reverse"}),balanced=learn({rule:"balanced"});
 const replay=learn({rule:"replay",replay:direct.world.map(r=>r.delivered)}),
  passive=learn({rule:"replay",replay:direct.world.map(r=>r.delivered),passive:true}),
  refused=learn({policy:"refuse"}),withheld=learn({policy:"withhold"}),late=learn({late:true}),cutRenewal=learn({cutRenewal:true}),
  captured=learn({owner:"gate"});
 function cold(s,surface,opts={}){
  const a=new Actor(s);const entry=surface===null?null:a.start(surface);return {entry,...a.propose(opts)};
 }
 const pairs=s=>["grain","glass"].map(x=>cold(s,x).action);
 const matrix=s=>[0,1].map(m=>[0,1].map(a=>{const p=s.precursor[`${m}:${a}`];return p?round(p.sum/p.n):0}));
 const trainings={direct,reverse,balanced,replay,passive,refused,withheld,late,cutRenewal,captured};
 const selection=Object.fromEntries(Object.entries(trainings).map(([k,v])=>[k,{matrix:matrix(v.state),cold:pairs(v.state)}]));
 function exercise(s,{rule="direct",policy="accept",owner="peer",surface="grain",steps=8,energy=40,cut=false,replay=[],cutAfter=null}={}){
  const a=new Actor(s,energy),w=new World({rule,policy,owner,replay}),entry=a.start(surface),trace=[];
  for(let i=0;i<steps;i++){
   const candidate=a.propose({cut}),own=a.exert(candidate.action);
   if(cutAfter!==null&&i>=cutAfter)w.policy="refuse";
   const settlement=w.settle(own,i),receipt=a.receive(settlement.delivered);
   // Cold operative test: no further precursor learning or experimental guidance.
   trace.push({i,candidate,own,settlement,receipt});
  }
  return {entry,trace,acts:trace.filter(t=>t.own).length,settled:trace.filter(t=>t.settlement.produced!==null).length,
   final:a.x.slice(),state:a.state(),account:a.account(energy),worldBudget:w.budget};
 }
 const arms={live:exercise(direct.state),reversedWorld:exercise(direct.state,{rule:"reverse"}),
  reversedHistory:exercise(reverse.state,{rule:"reverse"}),refused:exercise(direct.state,{policy:"refuse"}),
  withheld:exercise(direct.state,{policy:"withhold"}),capture:exercise(direct.state,{owner:"gate"}),
  noPrecursor:exercise(direct.state,{cut:true}),noContrast:exercise(balanced.state),
  ends:exercise(direct.state,{cutAfter:3}),scarce:exercise(direct.state,{energy:4})};
 const counts=(rows,key)=>[0,1].map(a=>rows.filter(x=>key(x)===a).length);
 check("matched actual exploratory acts",direct.trace.map(t=>t.own.primitive),reverse.trace.map(t=>t.own.primitive));
 check("matched marginal received token counts",counts(direct.world,x=>tokens.indexOf(x.delivered)),counts(reverse.world,x=>tokens.indexOf(x.delivered)));
 check("matched total physical renewal events",direct.trace.filter(t=>t.receipt.delta.some(x=>x>0)).length,reverse.trace.filter(t=>t.receipt.delta.some(x=>x>0)).length);
 check("opposite historically acquired precursor",selection.direct.cold,[0,1]);
 check("opposite world formation",selection.reverse.cold,[1,0]);
 check("balanced history no specific precursor",selection.balanced.cold,[null,null]);
 check("exact replay alias",replay.state.precursor,direct.state.precursor);
 check("passive identical visible cues no own precursor",selection.passive.cold,[null,null]);
 check("independent refusal prevents precursor formation",selection.refused.cold,[null,null]);
 check("withholding prevents precursor formation",selection.withheld.cold,[null,null]);
 check("late receipt prevents formation",selection.late.cold,[null,null]);
 check("cut earlier renewal prevents precursor formation",selection.cutRenewal.cold,[null,null]);
 check("ownership hidden from actor cannot alter formation",captured.state.precursor,direct.state.precursor);
 check("no current no precursor even though learned",cold(direct.state,null).action,null);
 check("live initiates condition and sustains without further starts",arms.live.acts,8);
 check("live restores local current",arms.live.final,[100,0]);
 check("reversed world extinguishes exercise despite standing acquisition",arms.reversedWorld.final[0]<50,true);
 check("appropriately reversed history remains productive",arms.reversedHistory.acts,8);
 check("refusal leaves attempted activity but no independently produced token",[arms.refused.acts,arms.refused.settled],[2,0]);
 check("withholding separates production from access",[arms.withheld.acts,arms.withheld.settled],[2,2]);
 check("capture preserves own activity despite other appropriation",arms.capture.final,arms.live.final);
 check("capture changes actual product ownership",arms.capture.trace[0].settlement.owner,"gate");
 check("cut acquired precursor removes actual production",arms.noPrecursor.acts,0);
 check("balanced history no production by this route",arms.noContrast.acts,0);
 check("material budget limits local renewal",arms.scarce.acts<8,true);
 check("standing precursor survives world obstruction",arms.ends.state.precursor,direct.state.precursor);
 check("resource balances",Object.values(arms).map(a=>a.account.residual),Array(Object.keys(arms).length).fill(0));
 return {grade:"SYNTHETIC_ACQUIRED_PRECURSOR",checks,seed,trainings,selection,arms,
  limits:["Own exploratory primitives and the world's response mapping are granted, not acquired; the new accomplishment is a historically formed causal solicitation of a distinct means while a current is underway.",
   "Learning from normalized local renewal rather than reward or a user-supplied goal is a specific engineered positive coupling. It is mathematically akin to instrumental contingency learning; no claim to have escaped that family or constituted positive desire.",
   "The recurrence acquires an instrumental relation to eliciting a condition; it does not acquire care for the independent producer. Equal actor-visible capture and reciprocal histories alias.",
   "An open-loop replay that yields exactly the same actor-visible receipts cannot be distinguished; balanced noncontingent cases differ only in experienced covariance.",
   "Cold cue without active process does not itself recruit precursor. Contradiction, novelty, resource costs and extinction of acquisition over longer histories remain beyond this bounded frozen test.",
   "No independent semantic inference, biological calibration or native status."]};
}
const fs=require("node:fs"),p=require("node:path");
const seed=JSON.parse(fs.readFileSync(p.join(__dirname,"renewal_result.json"),"utf8")).training.normal.state;
console.log(JSON.stringify(precursorCourt(seed),null,2));
