// Replay the exact two authored prospective plan sets; this is not a model invocation.
const fs=require("node:fs"),p=require("node:path"),S=require("./semantic_world_v2.js")();
const a=JSON.parse(fs.readFileSync(p.join(__dirname,"semantic_round1.json"),"utf8"));
const b=JSON.parse(fs.readFileSync(p.join(__dirname,"semantic_round2.json"),"utf8"));
const initial=S.base();
const first=S.advance(initial.joint,a.proposals.joint,"first");
const second=S.advance(first.state,b.plans.transfer,"second");
const equal=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
if(!equal(first,a.outcomes.joint)||!equal(second,b.outcomes.joint))throw Error("semantic replay mismatch");
console.log(JSON.stringify({first:first.events,second:second.events,exact:true},null,2));
