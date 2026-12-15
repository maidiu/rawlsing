// Independent bounded mathematical oracle. No MASTRA or native runtime executed.
function runCourt(){
 let seed=1337, scenarios=0, pairs=0, routes=0, reduced=0;
 const rng=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
 const subsets=n=>Array.from({length:1<<n},(_,mask)=>Array.from({length:n},(_,i)=>i).filter(i=>mask&(1<<i)));
 const pasts=subsets(4), futures=subsets(5);
 const sum=(xs,f)=>xs.reduce((a,x)=>a+f(x),0);
 const canon=x=>JSON.stringify(x);
 for(let j=0;j<192;j++){
  // Four optional past acts; five possible future acts across three dates.
  // Each act has one finite stock, requirements, gains, uses and veto.
  let a=Array.from({length:9},(_,i)=>({at:i<4?0:1+Math.floor((i-4)/2),use:rng(3),gain:rng(3),req:rng(4),veto:rng(3)}));
  const initial=4+rng(6), excludes=[];
  for(let x=0;x<9;x++)for(let y=x+1;y<9;y++)if(rng(11)===0)excludes.push([x,y]);
  const cap=sum(a.slice(4),x=>x.use)+Math.max(...a.slice(4).map(x=>x.req));
  const retained=new Set([0,1]); // exposure depends on two historical events
  for(const [x,y] of excludes)if(x<4&&y>=4)retained.add(x);
  function feasible(ids){
   const s=new Set(ids);if(excludes.some(([x,y])=>s.has(x)&&s.has(y)))return false;
   let stock=initial;
   for(let t=0;t<=3;t++){
    const now=ids.filter(i=>a[i].at===t);
    if(now.some(i=>a[i].req>stock))return false;
    const spent=sum(now,i=>a[i].use);if(spent>stock)return false;
    stock+=sum(now,i=>a[i].gain)-spent;
   }return true;
  }
  const demandSets=[[4],[5],[4,8]];
  const interventions=[null,0,1];
  function profile(p){
   const out=[];
   for(const d of demandSets)for(const w of interventions){
    const permitted=futures.map(f=>f.map(i=>i+4)).filter(f=>d.every(x=>f.includes(x))&&f.every(i=>w===null||a[i].veto!==w)&&feasible([...p,...f]));
    const minimal=permitted.filter(f=>!permitted.some(g=>g.length<f.length&&g.every(i=>f.includes(i))));
    routes+=minimal.length;
    out.push(minimal.map(canon).sort());
   }
   return canon([p.includes(0)||p.includes(1),out]);
  }
  const good=pasts.filter(p=>feasible(p));
  const seen=new Map(), full=new Set(), fast=new Set();
  for(const p of good){
   const stock=initial+sum(p,i=>a[i].gain-a[i].use);
   const key=canon([[...retained].sort().map(i=>p.includes(i)),Math.min(stock,cap)]);
   const value=profile(p);full.add(value);
   if(seen.has(key)){pairs++;if(seen.get(key)!==value)throw Error("quotient loses actual future effect");}
   else{seen.set(key,value);fast.add(value);}
  }
  if(full.size!==fast.size||[...full].some(v=>!fast.has(v)))throw Error("projection differs");
  scenarios++; reduced+=good.length-seen.size;
 }
 return {scenarios,withinClassComparisons:pairs,minimalRouteWitnesses:routes,omittedRedundantPrefixes:reduced};
}
console.log(JSON.stringify(runCourt()));
