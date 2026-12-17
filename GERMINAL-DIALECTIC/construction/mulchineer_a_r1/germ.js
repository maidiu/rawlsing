"use strict";
function run(){
 const clip=(x,m=1)=>Math.max(-m,Math.min(m,x));
 const round=x=>Math.round(x*1e6)/1e6;
 class Body{
  constructor(k=[0,0]){this.k=k.slice();}
  exert(p,r,basal=0,available=1){return available*clip(basal+r*this.k.reduce((s,k,i)=>s+k*p[i],0));}
  receive(p,r,a){this.k=this.k.map((k,i)=>clip(.95*k+.23*a*p[i]*r,1.6));}
 }
 class Else{
  constructor(last=-1){this.last=last;this.clock=0;this.work=0;this.stock=0;this.phase=0;}
  field(){return [[1,0],[1,1],[0,1]][this.phase];}
  offer(p,sign=1,connected=true,drift=0){this.clock++;return clip((connected?sign*(p[0]||p[1]||0)*this.last:0)+drift);}
  settle(a){this.last=a;this.work+=Math.abs(a);this.stock=.96*this.stock+Math.abs(a);
    if(this.phase===0&&this.stock>=2)this.phase=1;
    if(this.phase===1&&this.stock>=7)this.phase=2;
  }
 }
 function step(body,world,p,basal=0,{sign=1,connected=true,drift=0,access=true,available=1,plastic=true,playback=null}={}){
  const r=world.offer(p,sign,connected,drift);
  const seen=access?(playback===null?r:playback):0;
  const a=body.exert(p,seen,basal,available);world.settle(a);
  if(plastic)body.receive(p,seen,a);
  return {p,r:round(r),seen:round(seen),a:round(a),k:body.k.map(round),phase:world.phase,stock:round(world.stock)};
 }
 function train(sign=1,access=true,playback=null){
  const b=new Body(),w=new Else(),rows=[];
  for(let t=0;t<48;t++){
   const p=[(t%2?-1:1)*(Math.floor(t/8)%2?-1:1),0],basal=Math.floor(t/4)%2?-4:4;
   rows.push(step(b,w,p,basal,{sign,access,connected:playback===null,playback:playback===null?null:playback[t].r}));
  }return{b,w,rows};
 }
 const pos=train(1),neg=train(-1),masked=train(1,false),yoked=train(1,true,pos.rows);
 const moments=rows=>Object.fromEntries(Object.entries({a:x=>x.a,p:x=>x.p[0],r:x=>x.seen,ap:x=>x.a*x.p[0],ar:x=>x.a*x.seen,pr:x=>x.p[0]*x.seen,apr:x=>x.a*x.p[0]*x.seen}).map(([k,f])=>[k,rows.reduce((s,x)=>s+f(x),0)]));
 const probe=b=>step(new Body(b.k),new Else(0),[1,0],0,{connected:false,drift:.4,plastic:false});
 function continueLife(k,cut=false,forcedField=false){
  const b=new Body(k),w=new Else(0),rows=[];
  for(let t=0;t<32;t++){
   const p=forcedField?(t<3?[1,0]:t<12?[1,1]:[0,1]):w.field();
   rows.push(step(b,w,p,0,{drift:t===0?.4:0,connected:!cut}));
  }
  const duringCut=[];for(let t=0;t<4;t++)duringCut.push(step(b,w,w.field(),0,{connected:false}));
  const resumeNoSeed=step(b,w,w.field(),0);
  const resumeSeed=step(b,w,w.field(),0,{drift:.4});
  return{rows,transitions:rows.map((x,i)=>({i,phase:x.phase})).filter((x,i)=>i===0||x.phase!==rows[i-1].phase),newOnlyWork:round(rows.filter(x=>x.p[0]===0).reduce((s,x)=>s+Math.abs(x.a),0)),duringCut,resumeNoSeed,resumeSeed,worldWork:round(w.work)};
 }
 const result={training:{positive:{moments:moments(pos.rows),k:pos.b.k.map(round)},negative:{moments:moments(neg.rows),k:neg.b.k.map(round)},masked:{moments:moments(masked.rows),k:masked.b.k.map(round)},yoked:{moments:moments(yoked.rows),k:yoked.b.k.map(round)},sameActSequence:pos.rows.every((x,i)=>x.a===neg.rows[i].a)},probe:{positive:probe(pos.b),negative:probe(neg.b),masked:probe(masked.b),noHistory:probe(new Body())},life:{formed:continueLife(pos.b.k),noHistory:continueLife([0,0]),noReturn:continueLife(pos.b.k,true),forcedExposure:continueLife([0,0],false,true)},trainingRows:{positive:pos.rows,negative:neg.rows,masked:masked.rows,yoked:yoked.rows}};
 return result;
}

function verify(z){
 const ok=(v,msg)=>{if(!v)throw Error(msg);};
 const t=z.training, p=z.probe, l=z.life;
 ok(t.sameActSequence,"equal motor sequence");
 for(const m of ["a","p","r","ap","ar","pr"])ok(t.positive.moments[m]===0&&t.negative.moments[m]===0,"matched lower moments "+m);
 ok(t.positive.moments.apr===24&&t.negative.moments.apr===-24,"different joint moments");
 ok(p.positive.a===.64&&p.negative.a===-.64&&p.masked.a===0&&p.noHistory.a===0,"actual probe effects");
 ok(JSON.stringify(t.yoked.k)===JSON.stringify(t.positive.k),"yoked ambiguity retained");
 ok(z.trainingRows.yoked.every((x,i)=>x.seen===z.trainingRows.positive[i].seen&&x.a===z.trainingRows.positive[i].a&&x.r===0),"same local evidence with absent contingent physical return");
 ok(l.formed.newOnlyWork===23&&l.noHistory.newOnlyWork===0&&l.noReturn.newOnlyWork===0&&l.forcedExposure.newOnlyWork===0,"recursive material participation contrast");
 ok(l.formed.transitions[1].i===2&&l.formed.transitions[2].i===8,"world independently applies material transitions");
 ok(l.formed.duringCut.every(x=>x.a===0)&&l.formed.resumeNoSeed.a===0&&l.formed.resumeSeed.a===.49522,"capacity/continuing support/seed separation");
 return true;
}

const result=run();
verify(result);
if(JSON.stringify(run())!==JSON.stringify(result))throw Error("nonrepeatable execution");
console.log(JSON.stringify(result,null,2));
