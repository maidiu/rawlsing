import {readFileSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
const req=(c,s)=>{if(!c)throw Error(s)};
function validate(q){
 const roles=new Set(q.roles.map(x=>x.role)),ids=new Set(q.movements.map(x=>x.id)),sources=new Set(Object.keys(q.source_anchors));
 req(q.governance.no_new_authority===true&&q.record_kind==="BOOTSTRAP_DOCUMENTARY_CANDIDATE__NOT_NATIVE_MINE_INCORPORATION","authority");
 req(ids.size===24&&q.movements.length===24&&q.movements.every((x,i)=>x.ordinal===i+1),"movement identities");
 req(roles.size===10&&q.roles.length===10&&new Set(q.roles.map(x=>x.evergreen_file)).size===10,"roles");
 for(const x of q.movements){req(x.intent&&x.construction&&x.discriminating_investigation&&x.source_keys.every(k=>sources.has(k)),"movement meaning/source");req((x.eligible_owner_roles??x.research_role_hints??[]).length>0&&(x.eligible_owner_roles??x.research_role_hints).every(k=>roles.has(k)),"role join "+x.id);req(x.native_binding_state==="CURRENT_NATIVE_VERSION_UNBOUND__MINE_A_RECEIVING","false binding");req(x.native_decision_anchors.every(v=>v.grade==="HISTORICAL_DECISION_IDENTITY__CURRENT_VERSION_UNBOUND"),"false grade");}
 req(q.strategic_relations.every(e=>ids.has(e.from)&&ids.has(e.to)&&e.hard_dependency===false&&e.grade==="STRATEGIC_HYPOTHESIS"),"edge/gate");
 req(new Set(q.strategic_relations.map(e=>e.relation_key)).size===q.strategic_relations.length,"duplicate edge");
 req(q.strategic_relations.every(e=>e.relation_key===[e.from,e.type,e.to].join(":")&&["STRATEGIC_ENABLEMENT","EPISTEMIC_DISCOVERY","CONSTITUTIVE_OPPORTUNITY","RECURSIVE_EFFECT","STRATEGIC_COMPARISON","RECIPROCAL_WORLD_CONDITION","NORMATIVE_CROSS_CUT","GOVERNING_ORIENTATION"].includes(e.interpretation)&&typeof e.support_if==="string"&&e.support_if.trim()&&typeof e.limit_or_rival==="string"&&e.limit_or_rival.trim()&&e.navigation_source_keys.length&&e.navigation_source_keys.every(k=>sources.has(k))&&e.evidence_state==="PROPOSED_DISCRIMINATOR__NO_EXECUTED_EDGE_ADJUDICATION"),"edge adjudication scope");
 const groups=[["now","NOW"],["concurrent","NEXT"],["soon","SOON"],["horizon","HORIZON"]],f=q.frontier,part=groups.flatMap(([k])=>f[k]);
 req(part.length===24&&new Set(part).size===24&&part.every(k=>ids.has(k)),"partition");
 for(const [k,v] of groups)req(f[k].every(id=>q.movements.find(x=>x.id===id).resolution===v),"resolution");
 req(f.next_branches.every(x=>ids.has(x.then)&&x.if&&x.investigate),"conditional route");
 req(f.first_owner_operations.length===10&&new Set(f.first_owner_operations.map(x=>x.role)).size===10,"owner coverage");
 for(const x of f.first_owner_operations)req(roles.has(x.role)&&ids.has(x.movement)&&x.sources.every(k=>sources.has(k))&&x.product&&x.if_supported&&x.if_adverse&&x.if_held&&x.grade==="PROPOSED__EXISTING_SCOPE_ONLY","owner frontier");
 req(q.cross_cutting.product.existing_ids.join(",")==="S5,S7,S11,S13,S14,S15","product identities");
 for(const k of ["product","entrances"]){const x=q.cross_cutting[k];req(x.direction&&x.movements.every(v=>ids.has(v))&&x.source_keys.every(v=>sources.has(v)),"cross cut");}
 return {movements:ids.size,roles:roles.size,relations:q.strategic_relations.length,anchors:q.movements.reduce((n,x)=>n+x.native_decision_anchors.length,0),tree_pins:q.movements.reduce((n,x)=>n+x.capital_navigation.length,0)};
}
function render(q){
 const g=q.governance,f=q.frontier,L=g.bootstrap_location,src=k=>`[${k}](${q.source_anchors[k].url})`;
 let o=`# RŪḤ — rolling constructional horizon · ${q.revision}\n\n**Generated from [RUH_ROADMAP.json](RUH_ROADMAP.json). Bootstrap candidate, not native receiving or dispatch.** [Founding bank](${q.source_anchors.founding_strategy.url}), [RŪḤ conception](${q.source_anchors.conception.url}), [NAHAG](${q.source_anchors.nahag.url}); both HOMEs retain their full force. No independent edit of this view.\n\n## Accession and active locator\n\n[MINE START_HERE](${L.mine_entry}) · [STATUS](${L.mine_status}) · [CURRENT_FRONTIER_A](${L.mine_frontier}). ${g.locator_protocol.rule}\n\n${g.locator_protocol.observed_disagreement} ${g.locator_protocol.adoption_receipt}\n\n${g.editing}\n\n## NOW and conditional NEXT\n\nNOW: ${f.now.join(", ")} in parallel. Concurrent: ${f.concurrent.join(", ")}. Proposed concentrations, not gates. An adequate FH2 cut need not await convergence. Existing eligible later work continues.\n\n`;
 for(const x of f.first_owner_operations)o+=`### ${x.role} · ${x.movement}\n\n${x.operation}\n\n**Useful return:** ${x.product}\n\n**If supported:** ${x.if_supported}\n\n**If adverse:** ${x.if_adverse}\n\n**If held:** ${x.if_held}\n\nSources: ${x.sources.map(src).join(" · ")}. Existing scope only.\n\n`;
 o+="## Conditional cross-lane routes\n\n"+f.next_branches.map(x=>`- If ${x.if}: **${x.then}** — ${x.investigate}.`).join("\n")+"\n\n";
 o+="## Backward, forward, recursive\n\n"+["backward","forward","recursive"].map(k=>`**${k}:** ${q.method[k]}`).join("\n\n")+"\n\nConcurrent: "+q.method.allocation.join("; ")+". Judgment: "+q.method.judgment_dimensions.join("; ")+". No scalar. SHAMAYIM governs; OSHA anchors.\n\n## Transversal trajectories\n\n"+q.trajectories.map(x=>`- **${x.id}:** ${x.intent}`).join("\n")+"\n\n";
 o+="## Twenty-four movements\n\n| Movement | Resolution | Intended concentration |\n|---|---|---|\n"+q.movements.map(x=>`| ${x.id} | ${x.resolution} | ${x.intent.replaceAll("|","\\|")} |`).join("\n")+"\n\n## Movement investigations\n\n";
 for(const x of q.movements){
 o+=`### ${x.id} — ${x.title}\n\n${x.construction}\n\n`;if(x.construction!==x.discriminating_investigation)o+=`**Discriminating investigation:** ${x.discriminating_investigation}\n\n`;
 if(x.actual_product_or_discriminator)o+=`**Actual product/discriminator:** ${x.actual_product_or_discriminator}\n\n`;
 o+=`**${x.eligible_owner_roles?"Incumbent role relevance":"Prospective research relevance only"}:** ${(x.eligible_owner_roles??x.research_role_hints).join(", ")}. Existing competent grant required. Sources: ${x.source_keys.map(src).join(" · ")}.\n\n**Historical code navigation:** ${x.capital_navigation.map(v=>`[${v.path.split("/").pop()}](https://github.com/maidiu/rawlsing/blob/${v.commit}/${v.path})`).join(", ")}. Tree identity only; current consumer not established.\n\n`;
 if(x.native_decision_anchors.length)o+=`**Historical decision routes:** ${x.native_decision_anchors.map(v=>`[${v.id}](${v.source})`).join("; ")}. Current native bindings held.\n\n`;
 }
 o+="## Cross-cutting constitution\n\n"+q.cross_cutting.families+"\n\n"+q.cross_cutting.imperatives+"\n\n**Illustrative court, not required history:** "+q.cross_cutting.court+"\n\n";
 for(const [k,title] of [["entrances","Multiple historical entrances"],["product","Independent human/product obligations"]]){const x=q.cross_cutting[k];o+=`**${title}:** ${x.direction}\n\nSources: ${x.source_keys.map(src).join(" · ")}. Affected movements: ${x.movements.join(", ")}.\n\n`;}
 o+="## Strategic relations — hypotheses, not hard dependencies\n\n"+q.strategic_relations.map(x=>`- ${x.from} — **${x.type}** → ${x.to}: ${x.rationale}\n  - Kind: ${x.interpretation}. Support if: ${x.support_if}\n  - Limit or rival: ${x.limit_or_rival}\n  - Navigation only: ${x.navigation_source_keys.map(src).join(" · ")}.`).join("\n")+"\n\n";
 o+="## Roles and routes\n\n"+q.roles.map(x=>`- **${x.role}** ([evergreen](${x.evergreen_file})): ${x.mission} Existing channels ${x.return_channels.map(n=>`[#${n}](https://github.com/maidiu/rawlsing/issues/${n})`).join(", ")}.`).join("\n")+"\n\n";
 o+="## One maintenance cycle, distinct evidence\n\n"+Object.entries(q.update_contract).map(([k,v])=>`**${k.replaceAll("_"," ")}:** ${Array.isArray(v)?v.join("; "):v}`).join("\n\n")+"\n\n";
 o+="## Source register\n\n"+Object.entries(q.source_anchors).map(([k,v])=>`- ${src(k)}${v.head?` @ \`${v.head}\``:""}${v.blob?` blob \`${v.blob}\``:""} — ${v.scope}`).join("\n")+"\n\n## Scoped holds\n\n"+q.holds.map(s=>"- "+s).join("\n")+"\n\n## Author audit — scope only\n\n"+q.audit.r3.findings.map(s=>"- "+s).join("\n")+"\n\n"+q.audit.r3.conservation+" Documentary validation is not native execution or independent review.\n";
 return o;
}
function prompts(q){
 const L=q.governance.bootstrap_location,base=L.source.slice(0,L.source.lastIndexOf("/")+1);
 let o=`# RŪḤ fleet — fresh successor prompts · ${q.revision}\n\nGenerated from RUH_ROADMAP.json. Candidate preparation, not dispatch. One successor chat per role; establish noncolliding custody with its own predecessor. Host/model/effort and grants principal-selected. Prior account allocation is a launch plan, not verified session state. Full evergreen is substantive commission. No new scope, paid call, source/human authority, protected write or FACSEAMILE interruption. Full MCR-C/00D when actually required.\n\n`;
 for(const role of q.roles){const x=q.frontier.first_owner_operations.find(v=>v.role===role.role);o+=`## ${role.role} · ${role.launch_group==="OTHER_ACCOUNT_PLAN"?"Other account":"Current account"}\n\n\`\`\`text\nBECOME CONTINUING ${role.role} — RŪḤ / NAHAG.\nAGENT_TYPE: ${role.title}\nINTELLIGENCE_LEVEL: ${role.level} (recommended)\nEXECUTION_SCOPE: ${role.scope}.\n\nRead your complete live successor evergreen:\n${base+role.evergreen_file}\n\nResolve actual incumbent source, OATH/PROGRAMMA and currentness, role frontier and custody. Consult MINE STATUS and actual A frontier; START_HERE is navigation, not selection:\n${L.mine_status}\n${L.mine_frontier}\nBootstrap until authenticated native strategy adoption:\n${L.view}\n\n${role.mission}\n\nFirst proposed concentration (${x.movement}): ${x.operation} If obsolete or held, choose actual eligible successor work using the roadmap's conditional fallback. Return exact productive result, adverse/hold, native version or unknown, strategy impact or NO_CHANGE, next eligible operation via existing channels. No routine HQ gate. Respect independent evidence and public-source rights.\n\nSHAMAYIM GOVERNS. OSHA ANCHORS. MULCH THE WHOLE. GO.\n\`\`\`\n\n`;}
 return o;
}
function selftest(q){
 const cases=[x=>x.movements[1].id=x.movements[0].id,x=>x.frontier.first_owner_operations[0].role="M1",x=>x.strategic_relations[0].to="RUH-99",x=>x.strategic_relations[0].hard_dependency=true,x=>x.frontier.now[0]="RUH-07",x=>delete x.frontier.first_owner_operations[0].if_held,x=>x.movements[0].native_binding_state="CURRENT",x=>x.movements[2].native_decision_anchors[0].grade="CURRENT",x=>x.movements[0].source_keys.push("unknown"),x=>x.cross_cutting.product.existing_ids.pop(),x=>x.governance.no_new_authority=false,x=>delete x.strategic_relations[0].support_if,x=>x.strategic_relations[0].evidence_state="EXECUTED",x=>x.strategic_relations[0].navigation_source_keys.push("unknown"),x=>x.strategic_relations[1].relation_key=x.strategic_relations[0].relation_key];
 for(const mut of cases){let x=JSON.parse(JSON.stringify(q));mut(x);let rejected=false;try{validate(x)}catch{rejected=true}req(rejected,"mutant accepted");}
 req(render(q)===render(JSON.parse(JSON.stringify(q)))&&prompts(q)===prompts(JSON.parse(JSON.stringify(q))),"projection nondeterminism");
 return cases.length;
}
const root=dirname(fileURLToPath(import.meta.url));
const source=JSON.parse(readFileSync(join(root,'RUH_ROADMAP.json'),'utf8'));
const counts=validate(source),views=[['RUH_ROADMAP.md',render(source)],['NEW_CHAT_PROMPTS.md',prompts(source)]];
const args=process.argv.slice(2);
if(args.includes('--write')){for(const [name,body] of views)writeFileSync(join(root,name),body,'utf8');}else{for(const [name,body] of views)req(readFileSync(join(root,name),'utf8')===body,'stale derived view '+name);}
for(const x of source.roles)req(readFileSync(join(root,x.evergreen_file),'utf8').includes('## The campaign you enter'),'missing role '+x.role);
console.log(JSON.stringify({scope:'BOOTSTRAP_DOCUMENTARY_ONLY',counts,mutations_refused:args.includes('--self-test')?selftest(source):0}));
