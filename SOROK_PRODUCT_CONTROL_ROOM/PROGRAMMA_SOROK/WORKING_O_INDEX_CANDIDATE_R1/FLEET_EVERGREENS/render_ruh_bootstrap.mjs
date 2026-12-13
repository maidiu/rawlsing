import {readFileSync,writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname,join} from 'node:path';
import {createHash} from 'node:crypto';
const digest=s=>createHash('sha256').update(s,'utf8').digest('hex');
const req=(c,s)=>{if(!c)throw Error(s)};
function validateBase(q){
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
function renderBase(q){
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
const OPERATING_DISCIPLINE="## Continuous productive work and principal-facing returns\n\nWork continuously within your existing authorized undertaking. During each active turn, complete one substantive job, conserve and publish its evidence through the incumbent channels, and immediately undertake the next highest-value eligible job. Continue through as many useful jobs as the available turn permits. Do not voluntarily end a turn merely because one job is complete, a candidate has been delivered, a test is queued, or one workstream is held, if other legitimate productive work remains. A short instruction to continue or GO means resume the incumbent work, not request a new commission. Do not work between actual invocations or promise background execution.\n\nStop a completed individual job at its proper acceptance or receiving boundary and advance; do not manufacture new requirements, reopen closed work, pad job counts, poll needlessly, trespass on another owner, bypass a safety or authority hold, or expand expenditure. Stop the turn early only for a material execution/resource limit, an urgent reason to escalate, or a genuine absence of further useful authorized work. A scoped hold is not a whole-role hold. If the turn must end while eligible work remains, preserve the exact next operation and resume it at the next invocation without waiting for routine principal permission.\n\nEnd every user-facing work return, including short returns and succession handoffs, with a concise section titled **TO MATTHEW**. It must be the last substantive section, intelligible without reading the rest of the report. Use plain, direct language and include:\n\n- **YOUR ACTION:** NONE, or an explicit label such as PROBLEM, DECISION, MISSING, NEEDS LOCAL CHECKOUT, AUTHORIZATION or EXPENDITURE APPROVAL, followed by the exact thing Matthew must do and why. Do not assign the agent's work or another owner's work to Matthew.\n- **MY WORK STATE:** CONTINUE (further authorized work exists and can resume without Matthew), MUST WAIT (nothing else useful and authorized can rightly be done until a named condition is met), or COMPLETE (the assigned undertaking is genuinely closed at its stated scope). If MUST WAIT, name the precise missing input, responsible owner, wake condition, and whether Matthew must intervene. Do not call an ordinary pending test or receiving obligation a whole-role stop.\n- **DEPENDENCIES / NEXT:** briefly distinguish your own next work, work awaiting another named owner, actual blockers and remaining uncertainty. Say whether they prevent further work and whether other agents need to change course. If no intervention is required, say so unambiguously.\n\nEscalate genuinely urgent matters when encountered, and repeat any necessary principal action in the final footer. Do not leave Matthew to infer his obligations from a long report, an ambiguous \"outstanding limitations\" section, or a bare list of pending work. Keep detailed evidence in the durable record; the footer is the operational decision surface, not another report. This instruction governs work rhythm and communication only; all existing evidence, rights, custody, independent review, spending and protected receiving boundaries remain in force.";
const LAUNCH_DISCIPLINE="Continuous-work instruction: complete successive substantive eligible jobs in this turn, banking each result and moving immediately to the next. Do not stop at a milestone or a scoped dependency if independent authorized work remains. End every work return with TO MATTHEW: YOUR ACTION (NONE or exact required intervention), MY WORK STATE (CONTINUE, MUST WAIT with named owner and wake condition, or COMPLETE), and DEPENDENCIES / NEXT (who owns them and whether they actually block work). Respect existing acceptance, authority, custody and expenditure limits; no work between invocations.";
function prompts(q){
 const L=q.governance.bootstrap_location,base=L.source.slice(0,L.source.lastIndexOf("/")+1);
 let o=`# RŪḤ fleet — fresh successor prompts · ${q.revision}\n\nGenerated from RUH_ROADMAP.json. Candidate preparation, not dispatch. One successor chat per role; establish noncolliding custody with its own predecessor. Host/model/effort and grants principal-selected. Prior account allocation is a launch plan, not verified session state. Full evergreen is substantive commission. No new scope, paid call, source/human authority, protected write or FACSEAMILE interruption. Full MCR-C/00D when actually required.\n\n`;
 for(const role of q.roles){const x=q.frontier.first_owner_operations.find(v=>v.role===role.role);o+=`## ${role.role} · ${role.launch_group==="OTHER_ACCOUNT_PLAN"?"Other account":"Current account"}\n\n\`\`\`text\nBECOME CONTINUING ${role.role} — RŪḤ / NAHAG.\nAGENT_TYPE: ${role.title}\nINTELLIGENCE_LEVEL: ${role.level} (recommended)\nEXECUTION_SCOPE: ${role.scope}.\n\nRead your complete live successor evergreen:\n${base+role.evergreen_file}\n\nResolve actual incumbent source, OATH/PROGRAMMA and currentness, role frontier and custody. Consult MINE STATUS and actual A frontier; START_HERE is navigation, not selection:\n${L.mine_status}\n${L.mine_frontier}\nBootstrap until authenticated native strategy adoption:\n${L.view}\n\n${role.mission}\n\nFirst proposed concentration (${x.movement}): ${x.operation}\n\nUseful return: ${x.product}\nIf supported: ${x.if_supported}\nIf adverse: ${x.if_adverse}\nIf held: ${x.if_held}\n\nThese are proposed starting opportunities, not new grants or fixed tasks. Resolve actual changed source first; if obsolete, continue eligible independent work. Use the active native strategy only after actual frozen-cut competent receiving; otherwise the bootstrap is candidate. Preserve the positive-life/new-ends selection check; do not let the near horizon turn into instrumental-only development. Return exact productive result, adverse/hold, native version or unknown, strategy impact or NO_CHANGE and next operation through incumbent channels: ${role.return_channels.map(n=>'https://github.com/maidiu/rawlsing/issues/'+n).join(' · ')}. No routine HQ gate. Respect independent evidence and public-source rights.\n\n${LAUNCH_DISCIPLINE}\n\nSHAMAYIM GOVERNS. OSHA ANCHORS. MULCH THE WHOLE. GO.\n\`\`\`\n\n`;}
 return o;
}
function legacySelftest(q){
 const cases=[x=>x.movements[1].id=x.movements[0].id,x=>x.frontier.first_owner_operations[0].role="M1",x=>x.strategic_relations[0].to="RUH-99",x=>x.strategic_relations[0].hard_dependency=true,x=>x.frontier.now[0]="RUH-07",x=>delete x.frontier.first_owner_operations[0].if_held,x=>x.movements[0].native_binding_state="CURRENT",x=>x.movements[2].native_decision_anchors[0].grade="CURRENT",x=>x.movements[0].source_keys.push("unknown"),x=>x.cross_cutting.product.existing_ids.pop(),x=>x.governance.no_new_authority=false,x=>delete x.strategic_relations[0].support_if,x=>x.strategic_relations[0].evidence_state="EXECUTED",x=>x.strategic_relations[0].navigation_source_keys.push("unknown"),x=>x.strategic_relations[1].relation_key=x.strategic_relations[0].relation_key];
 for(const mut of cases){let x=JSON.parse(JSON.stringify(q));mut(x);let rejected=false;try{validate(x)}catch{rejected=true}req(rejected,"mutant accepted");}
 req(render(q)===render(JSON.parse(JSON.stringify(q)))&&prompts(q)===prompts(JSON.parse(JSON.stringify(q))),"projection nondeterminism");
 return cases.length;
}

const BOOTSTRAP_SEAL="213a538d4333d6813fc7f07ddaabb075df0c492a19fb67a527a70c42fe1bebbb";
function sealedProjection(x){
 return {
  roles:x.roles.map(v=>[v.role,v.evergreen_file,v.launch_group,v.title,v.scope,v.return_channels]),
  movements:x.movements.map(v=>[v.id,v.ordinal,v.title,v.intent,v.source_keys,v.native_decision_anchors,v.capital_navigation,v.native_route_hints,v.unresolved_navigation_hints]),
  relations:x.strategic_relations,
  sources:x.source_anchors,
  governance:x.governance,
  branches:x.frontier.next_branches,
  cross_cutting:x.cross_cutting
 };
}
function validate(q){
 const out=validateBase(q),isText=v=>typeof v==="string"&&v.trim().length>0,hex40=v=>typeof v==="string"&&/^[0-9a-f]{40}$/.test(v),hex64=v=>typeof v==="string"&&/^[0-9a-f]{64}$/.test(v);
 const roles=new Set(q.roles.map(x=>x.role)),sources=new Set(Object.keys(q.source_anchors)),ids=new Set(q.movements.map(x=>x.id)),tr=new Set(q.trajectories.map(x=>x.id));
 const list=(v,check)=>Array.isArray(v)&&v.length>0&&v.every(check);
 req(tr.size===4&&["A","B","C","D"].every(k=>tr.has(k)),"trajectory identities");
 req(q.movements.every((x,i)=>x.id==="RUH-"+String(i+1).padStart(2,"0")&&isText(x.title)&&isText(x.intent)&&isText(x.construction)&&isText(x.discriminating_investigation)&&list(x.source_keys,k=>sources.has(k))&&list(x.trajectory_hints,k=>tr.has(k))),"movement meaning and sources");
 for(const x of q.movements){
 req(Array.isArray(x.native_decision_anchors)&&x.native_decision_anchors.every(v=>isText(v.id)&&isText(v.source)&&hex40(v.blob)&&hex64(v.predecessor_version)&&Number.isInteger(v.round)&&v.round>0&&v.grade==="HISTORICAL_DECISION_IDENTITY__CURRENT_VERSION_UNBOUND"),"historic decision identity");
 req(list(x.capital_navigation,v=>isText(v.path)&&hex40(v.blob)&&hex40(v.commit)&&v.scope==="TREE_IDENTITY_ONLY__REVALIDATE_ACTUAL_CONSUMER"),"historic code tree identity");
 }
 req(q.roles.every(v=>isText(v.title)&&isText(v.scope)&&isText(v.mission)&&isText(v.level)&&isText(v.inbox)&&/^[A-Z_]+\.md$/.test(v.evergreen_file)&&["CURRENT_ACCOUNT_PLAN","OTHER_ACCOUNT_PLAN"].includes(v.launch_group)&&list(v.return_channels,k=>typeof k==="string"&&/^\d+$/.test(k))),"role routing");
 req(q.frontier.first_owner_operations.every(v=>isText(v.operation)&&isText(v.product)&&isText(v.if_supported)&&isText(v.if_adverse)&&isText(v.if_held)&&list(v.sources,k=>sources.has(k))),"concrete owner work");
 req(list(q.frontier.next_branches,v=>ids.has(v.then)&&isText(v.if)&&isText(v.investigate)),"conditional continuation");
 req(q.strategic_relations.every(e=>e.from!==e.to&&isText(e.type)&&isText(e.rationale)&&list(e.navigation_source_keys,k=>sources.has(k))),"relation meaning");
 req(Object.values(q.source_anchors).every(v=>isText(v.url)&&isText(v.scope)&&(!v.head||hex40(v.head))&&(!v.blob||hex40(v.blob))),"source identity");
 const c=q.governance.cutover,z=q.cross_cutting.positive_life;
 req(c.state==="BOOTSTRAP_CANDIDATE_NATIVE_NOT_ADOPTED"&&c.authoritative_native_locator===null&&c.native_package_selection==="SEPARATE_NOT_ESTABLISHED"&&list(c.steps,isText)&&list(c.receipt_fields,isText)&&isText(c.pending_proposals),"cutover authority");
 req(isText(z.direction)&&isText(z.concrete_route)&&list(z.source_keys,k=>sources.has(k))&&list(z.movements,k=>ids.has(k)),"positive-life selection");
 req(digest(JSON.stringify(sealedProjection(q)))===BOOTSTRAP_SEAL,"sealed historical/routing/custody projection changed without explicit reseal");
 return out;
}
function validateRoleFiles(q,read){
 for(const x of q.roles){const s=read(x.evergreen_file);req(typeof s==="string"&&s.startsWith("# ")&&s.includes("## The campaign you enter")&&s.split("\n").filter(v=>v.startsWith("**AGENT_TYPE:** ")).length===1&&s.includes("**AGENT_TYPE:** "+x.title)&&s.includes("**EXECUTION_SCOPE:** "+x.scope),"role file identity "+x.role);req(s.split(OPERATING_DISCIPLINE).length===2,"missing or duplicated principal operating discipline "+x.role);}
}
function hostileCases(){
 return [
 ["role-file swap",x=>[x.roles[0].evergreen_file,x.roles[1].evergreen_file]=[x.roles[1].evergreen_file,x.roles[0].evergreen_file]],
 ["empty first operation",x=>x.frontier.first_owner_operations[0].operation=""],
 ["erase historic pins",x=>x.movements[2].native_decision_anchors=[]],
 ["erase code tree pins",x=>x.movements[0].capital_navigation=[]],
 ["empty source navigation",x=>x.movements[0].source_keys=[]],
 ["remove strategic relation",x=>x.strategic_relations.pop()],
 ["unqualified tree pin",x=>x.movements[0].capital_navigation[0].scope="CURRENT_EXECUTED"],
 ["wrong blob identity",x=>x.movements[0].capital_navigation[0].blob="not-a-blob"],
 ["wrong launch group",x=>x.roles[0].launch_group="OTHER_ACCOUNT_PLAN"],
 ["erase conditional branches",x=>x.frontier.next_branches=[]],
 ["contradict freeze locator",x=>x.governance.locator_protocol.adoption_receipt="Both copies remain editable."],
 ["empty movement title",x=>x.movements[0].title=""],
 ["plausible but substituted code blob",x=>x.movements[0].capital_navigation[0].blob="1".repeat(40)],
 ["substitute historical decision version",x=>x.movements[2].native_decision_anchors[0].predecessor_version="1".repeat(64)],
 ["skip one branch",x=>x.frontier.next_branches.splice(2,1)],
 ["claim native custody",x=>x.governance.cutover.authoritative_native_locator="invented"],
 ["blank adverse fallback",x=>x.frontier.first_owner_operations[0].if_adverse="  "],
 ["erase positive-life discriminant",x=>x.cross_cutting.positive_life.concrete_route=""],
 ["falsify source scope",x=>x.source_anchors.r45_materialization.scope="PASS"],
 ["launder edge rationale",x=>x.strategic_relations[0].rationale="This is an obligatory prerequisite."]
 ];
}
function selftest(q,read){
 const previous=legacySelftest(q),cases=hostileCases();
 for(const [n,mut] of cases){const x=JSON.parse(JSON.stringify(q));mut(x);let rejected=false;try{validate(x)}catch{rejected=true}req(rejected,"hostile corruption accepted "+n);}
 let fileTests=0;
 if(read){validateRoleFiles(q,read);const [a,b]=q.roles;let rejected=false;try{validateRoleFiles(q,n=>n===a.evergreen_file?read(b.evergreen_file):n===b.evergreen_file?read(a.evergreen_file):read(n))}catch{rejected=true}req(rejected,"swapped actual role contents accepted");fileTests=1;}
 return previous+cases.length+fileTests;
}
function render(q){
 const g=q.governance.cutover,z=q.cross_cutting.positive_life,src=k=>`[${k}](${q.source_anchors[k].url})`;
 const cut="## One-time native custody transfer — not a construction gate\n\n**"+g.state+".** "+g.source_custody+" Package selection: "+g.native_package_selection+".\n\n"+g.steps.map(x=>"- "+x).join("\n")+"\n\nReceipt fields: "+g.receipt_fields.join("; ")+".\n\n"+g.pending_proposals+"\n\n";
 const life="## Hostile whole-life selection check\n\n"+z.direction+"\n\n"+z.concrete_route+"\n\nAffected movements: "+z.movements.join(", ")+". Source navigation: "+z.source_keys.map(src).join(" · ")+".\n\n";
 return renderBase(q).replace("## NOW and conditional NEXT\n\n",cut+"## NOW and conditional NEXT\n\n").replace("## Strategic relations — hypotheses, not hard dependencies\n\n",life+"## Strategic relations — hypotheses, not hard dependencies\n\n");
}

const root=dirname(fileURLToPath(import.meta.url));
const read=name=>readFileSync(join(root,name),'utf8');
const source=JSON.parse(read('RUH_ROADMAP.json'));
const counts=validate(source),views=[['RUH_ROADMAP.md',render(source)],['NEW_CHAT_PROMPTS.md',prompts(source)]];
const args=process.argv.slice(2);
if(args.includes('--write')){for(const [name,body] of views)writeFileSync(join(root,name),body,'utf8');}else{for(const [name,body] of views)req(read(name)===body,'stale derived view '+name);}
validateRoleFiles(source,read);
console.log(JSON.stringify({scope:'BOOTSTRAP_DOCUMENTARY_ONLY',counts,mutations_refused:args.includes('--self-test')?selftest(source,read):0,seal:BOOTSTRAP_SEAL}));
