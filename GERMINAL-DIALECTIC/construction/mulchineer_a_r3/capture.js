"use strict";
// Local residualization of a witnessed, actually completed construction.
// This is NOT an event-archive inference engine. It receives one qualified
// receipt, and refuses unsupported dependency paths.
function capture(receipt, meaning){
 const bad=reason=>({state:"unformed",reason});
 const w=receipt.world;
 if(receipt.access!==true||!w?.display?.complete)return bad("no qualified complete own receipt");
 const p=w.acts.at(-1);
 if(p?.kind!=="publish"||p.tick!==w.surface.tick)return bad("no actual own resumed publication");
 const {left,right}=p.product;
 if(w.display.left!==left.text||w.display.source!==right.id)return bad("receipt/product mismatch");
 if(!meaning?.id||!meaning.substance||!meaning.makeRelation)return bad("no semantic construction");
 const make={op:"make",relation:meaning.makeRelation,input:{op:"read",bind:"x"}};
 let expression,parents;
 if(right.kind==="reference"){
  const reply=w.acts.findLast(a=>a.kind==="independent_reply"&&a.source===right.id);
  if(reply){
   const q=w.acts.find(a=>a.kind==="send"&&a.request.id===reply.request);
   if(!q||q.request.target!==left.source||q.request.text!==left.text||q.tick>=reply.tick||reply.tick>p.tick)return bad("no own request/reply/reprise lineage");
   const source=w.surface.sources[right.id];
   if(!source?.visible||source.owner!==w.surface.sources[left.source]?.owner)return bad("actual independent reply not accessible");
   expression={op:"sequence",steps:[
    {op:"request",name:"q",target:"x",input:make},
    {op:"receive",request:"q",bind:"y"},
    {op:"compose",left:{op:"ownRequest",name:"q"},right:{op:"reference",bind:"y"}}
   ]};
   parents=[q.request.id,right.id,"own-publish@"+p.tick];
  } else if(left.source===right.id&&w.surface.sources[right.id]?.visible){
   expression={op:"compose",left:make,right:{op:"reference",bind:"x"}};parents=[right.id,"own-publish@"+p.tick];
  } else return bad("unresolved live relation");
 } else if(right.kind==="snapshot"&&left.source===right.id&&right.text===left.input){
  expression={op:"compose",left:make,right:{op:"snapshot",bind:"x"}};parents=[right.id,"own-publish@"+p.tick];
 } else return bad("unresolved material relation");
 return {state:"formed",product:{id:meaning.id,substance:meaning.substance,binding:meaning.binding,exposed_dependency:meaning.exposed_dependency,generative_expression:expression,parents}};
}
return {capture};
