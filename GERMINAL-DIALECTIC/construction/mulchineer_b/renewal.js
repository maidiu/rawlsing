function renewalCourt(seed) {
  // A bounded local activity dynamics, not a model of conscious desire.
  // All coordinates, physical channels and resources are synthetic.
  const clone=x=>JSON.parse(JSON.stringify(x));
  const round=x=>Math.round(x*1e8)/1e8;
  const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const checks=[];
  function check(name,actual,expected){checks.push({name,actual,expected,match:eq(actual,expected)})}
  const tokens=["p","q"];
  function cold(surface,cells=seed){
    // Exact one-feature partial-completion restriction of the previous Joint kernel.
    const rows=Object.entries(cells).filter(([,c])=>c.n>=2&&c.obs.surface===surface);
    const actions=[...new Set(rows.map(([,c])=>{const i=c.count.findIndex(n=>n===c.n);return i===-1?"ambiguous":i===0?null:i-1}))];
    const action=actions.length===1&&actions[0]!=="ambiguous"?actions[0]:null;
    return {action,witnesses:rows.map(([k])=>k)}
  }
  class Actor {
    constructor({cells=seed,learned={},precursor={},energy=100}={}){
      this.cells=clone(cells);this.learned=clone(learned);this.precursor=clone(precursor);
      this.x=[0,0];this.energy=energy;this.spent={start:0,emit:0,physical:0,learned:0};this.events=[];
    }
    spend(cost,kind){const q=Math.min(this.energy,cost);this.energy=round(this.energy-q);this.spent[kind]=round(this.spent[kind]+q);return q}
    entrance(surface){
      const r=cold(surface,this.cells);
      if(r.action!==null&&this.energy>=1){this.spend(1,"start");this.x[r.action]=100}
      return r;
    }
    deposit(mode,delta,kind){
      const want=Math.min(Math.max(delta,0),100-this.x[mode]);
      const paid=this.spend(want/100,kind);const actual=round(100*paid);
      this.x[mode]=round(this.x[mode]+actual);return actual;
    }
    active(){return this.x.map(v=>v>=50)}
    emit({blocked=false,act=null}={}){
      if(blocked||this.energy<1)return null;
      const m=act??(this.x[0]===this.x[1]?null:this.x[0]>this.x[1]?0:1);
      // Granted motor affordance: need at least one active coordinate, may use either primitive.
      if(m===null||!this.active().some(Boolean))return null;
      this.spend(1,"emit");
      return {act:m,token:tokens[m]};
    }
    mean(mode,token){
      const r=this.learned[`${mode}:${token}`];
      return r&&r.n>=2?r.sum/r.n:0;
    }
    receive(token,{dt=1,contact=null,motor=true,applyLearned=true,learn=true}={}){
      const prior=this.x.slice();
      this.x=this.x.map(v=>round(v*.6**dt));
      const before=this.x.slice(),actual=[0,0],learned=[0,0];
      // The observable contact channel physically permits an additional local exertion.
      // The learner observes own before/after change; it sees no hidden world policy.
      if(contact!==null&&motor){
        for(let m=0;m<2;m++)if(before[m]>=50)
          actual[m]=this.deposit(m,before[m]*contact,"physical");
      }
      if(learn&&contact!==null&&token!==null&&motor){
        for(let m=0;m<2;m++)if(before[m]>=50){
          const k=`${m}:${token}`,r=this.learned[k]??={n:0,sum:0};
          r.n++;r.sum=round(r.sum+actual[m]/before[m]);
        }
      }
      // When direct contact is absent, an acquired conjunction can conduct own expenditure.
      // No external contact, hidden goal, outcome flag or identity is passed to this branch.
      if(contact===null&&motor&&applyLearned&&token!==null){
        for(let m=0;m<2;m++)if(before[m]>=50)
          learned[m]=this.deposit(m,before[m]*this.mean(m,token),"learned");
      }
      const row={token,dt,prior,before,actual,learned,after:this.x.slice(),motor,contact,energy:this.energy};
      this.events.push(row);return row;
    }
    history(){return {cells:clone(this.cells),learned:clone(this.learned),precursor:clone(this.precursor)}}
    account(initial){return {initial,remaining:this.energy,spent:clone(this.spent),residual:round(initial-this.energy-Object.values(this.spent).reduce((a,b)=>a+b,0))}}
  }
  // An independent world couples actual prior primitive to a token; policy is not given to actor.
  function training({reversed=false,balanced=false,replay=null,passive=false,cells=seed,energy=100}={}){
    const a=new Actor({cells,energy}),world=[],trace=[];
    for(let i=0;i<16;i++){
      const mode=Math.floor(i/8),token=tokens[Math.floor(i/4)%2];
      a.x=[0,0];const entry=passive?null:a.entrance(mode===0?"grain":"glass");
      const emitted=a.emit();
      const local=balanced?i%2===0:token===tokens[reversed?1-mode:mode];
      const packet=replay?replay[i]:{token,contact:local?2/3:0};
      const independent={i,emitted,packet:clone(packet),source:replay?"recording":"participant"};
      world.push(independent);
      const event=a.receive(packet.token,{contact:packet.contact,applyLearned:false});
      trace.push({entry,emitted,event});
    }
    return {a,world,trace};
  }
  const normal=training(),reverse=training({reversed:true}),balanced=training({balanced:true});
  const replay=training({replay:normal.world.map(w=>w.packet)});
  const passive=training({passive:true,replay:normal.world.map(w=>w.packet)});
  function gainMatrix(a){return [0,1].map(m=>tokens.map(t=>round(a.mean(m,t))))}
  function probe(history,surface,token,opts={}){
    const a=new Actor(history);const entry=surface===null?null:a.entrance(surface);
    return {entry,event:a.receive(token,opts),account:a.account(100)};
  }
  const gain=gainMatrix(normal.a), revGain=gainMatrix(reverse.a);
  const probes={correct:probe(normal.a.history(),"grain","p"),wrong:probe(normal.a.history(),"grain","q"),
    reversed:probe(reverse.a.history(),"grain","p"),cold:probe(normal.a.history(),null,"p"),
    delayed:probe(normal.a.history(),"grain","p",{dt:2}),blocked:probe(normal.a.history(),"grain","p",{motor:false}),
    balanced:probe(balanced.a.history(),"grain","p"),cut:probe(normal.a.history(),"grain","p",{applyLearned:false})};
  check("prior frozen surface entrance",["grain","glass","quiet"].map(s=>cold(s).action),[0,1,null]);
  check("normal vs reversed matching own acts",normal.trace.map(t=>t.emitted?.act),reverse.trace.map(t=>t.emitted?.act));
  check("normal vs reversed token exposure",normal.world.map(w=>w.packet.token),reverse.world.map(w=>w.packet.token));
  check("equal physical support counts",normal.world.filter(w=>w.packet.contact>0).length,reverse.world.filter(w=>w.packet.contact>0).length);
  check("opposite renewal operators",gain.map(row=>row.map(x=>x>.5)),[[true,false],[false,true]]);
  check("reversed renewal operators",revGain.map(row=>row.map(x=>x>.5)),[[false,true],[true,false]]);
  check("same actor-visible replay state",normal.a.learned,replay.a.learned);
  check("passive matched exposures no operative renewal",gainMatrix(passive.a),[[0,0],[0,0]]);
  check("proper conjunction renews",probes.correct.event.after,[100,0]);
  check("wrong conjunction does not renew",probes.wrong.event.after,[60,0]);
  check("reverse history changes actual renewal",probes.reversed.event.after,[60,0]);
  check("cold cue not start",probes.cold.event.after,[0,0]);
  check("late cue not resurrect dead activity",probes.delayed.event.after,[36,0]);
  check("bodily block prevents renewal",probes.blocked.event.after,[60,0]);
  check("cut learned operator",probes.cut.event.after,[60,0]);
  // Same local physics on both agents. Each has separate resource, history and act.
  // Actual output becomes an artifact whose independent route can be captured/refused/replayed.
  function duet({aHist=normal.a.history(),bHist=normal.a.history(),steps=12,cutAt=null,kind=null,energy=40,bSurface="grain",recording=null}={}){
    const a=new Actor({...aHist,energy}),b=new Actor({...bHist,energy});
    const entries=[a.entrance("grain"),b.entrance(bSurface)];const ledger=[],trace=[];
    for(let t=0;t<steps;t++){
      const intervene=cutAt!==null&&t>=cutAt;
      const ao=a.emit(),bo=b.emit({blocked:intervene&&kind==="refuse"});
      // Independent route. An emission costs its producer even if a gate captures the product.
      const aBlocked=intervene&&kind==="cutA",bBlocked=intervene&&kind==="captureB";
      const inA=recording?recording[t][0]:bBlocked?null:bo?.token??null;
      const inB=recording?recording[t][1]:aBlocked?null:ao?.token??null;
      const record={t,artifacts:[ao?{producer:"A",owner:aBlocked?"gate":"B",...ao}:null,
        bo?{producer:"B",owner:bBlocked?"gate":"A",...bo}:null],received:[inA,inB],source:recording?"external_replay":"live"};
      ledger.push(record);
      const ae=a.receive(inA),be=b.receive(inB);
      trace.push({t,emitted:[ao,bo],local:[ae,be]});
    }
    return {entries,ledger,trace,final:[a.x,b.x],emissions:[trace.filter(t=>t.emitted[0]).length,trace.filter(t=>t.emitted[1]).length],
      accounts:[a.account(energy),b.account(energy)]};
  }
  const live=duet(),arms={live,cutA:duet({cutAt:4,kind:"cutA"}),captureB:duet({cutAt:4,kind:"captureB"}),refusal:duet({cutAt:4,kind:"refuse"}),
    reversedB:duet({bHist:reverse.a.history()}),differentCurrent:duet({bSurface:"glass"}),resourceLimit:duet({energy:6}),
    replayAfterCut:duet({cutAt:4,kind:"cutA",recording:live.ledger.map(x=>x.received)})};
  check("mutual renewal without new starts",live.emissions,[12,12]);
  check("mutual renewal persists local activity",live.final,[[100,0],[100,0]]);
  check("cut one productive route collapses both",arms.cutA.final.map(x=>x[0]<50),[true,true]);
  check("capture of material product collapses both",arms.captureB.final.map(x=>x[0]<50),[true,true]);
  check("independent refusal collapses both",arms.refusal.final.map(x=>x[0]<50),[true,true]);
  check("different acquired context can obstruct cycle",arms.reversedB.final.map(x=>x[0]<50),[true,true]);
  check("different current can obstruct cycle",arms.differentCurrent.final.map(x=>Math.max(...x)<50),[true,true]);
  check("finite expenditure bounds reproduction",arms.resourceLimit.emissions.map(x=>x<12),[true,true]);
  check("exact replay sustains despite severed live route",arms.replayAfterCut.final,live.final);
  check("all resource balances",Object.values(arms).flatMap(a=>a.accounts.map(x=>x.residual)),Array(Object.keys(arms).length*2).fill(0));
  return {grade:"SYNTHETIC_ACQUIRED_LOCAL_RENEWAL",checks,seedWitnesses:["grain","glass"].map(s=>cold(s)),gain,revGain,balancedGain:gainMatrix(balanced.a),
    training:{normal:{state:normal.a.history(),world:normal.world,trace:normal.trace},reverse:{state:reverse.a.history(),world:reverse.world,trace:reverse.trace},
      balanced:{state:balanced.a.history(),world:balanced.world,trace:balanced.trace},passive:{state:passive.a.history(),world:passive.world,trace:passive.trace}},
    probes,arms,limits:["The embodied effect, sensor tokens, thresholds, decay and available motor primitives are granted.","The learned operator transfers an observed local physical effect into a conditional expenditure of the actor's own resource. No objective reward or global power-maximization, but a specific local maintenance bias is supplied.","Training distinguishes physical contact availability, not hidden world provenance.","Same visible replay yields same formation; reciprocal causal structure is observer-qualified by interventions, not actor knowledge.","Each actor has its own state and cost accounting but shares the earlier synthetic seed; no separately developed human or positive desire is established.","No semantic provider, native integration, or empirical calibration."]};
}
const fs=require("node:fs"),p=require("node:path");
const seed=JSON.parse(fs.readFileSync(p.join(__dirname,"continuation_result.json"),"utf8")).arms.continuing.cells;
console.log(JSON.stringify(renewalCourt(seed),null,2));
