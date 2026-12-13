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
const PRINCIPAL_FACSEAMILE_CONCENTRATION="**Current concentration (principal, 2026-12-13): FACSEAMILE-informed operative completion.** Resolve the [live FACSEAMILE router](https://github.com/maidiu/rawlsing/issues/1454#issuecomment-7639716604), its latest qualified return (increment31 baseline: https://github.com/maidiu/rawlsing/issues/1454#issuecomment-7666069892) and the six continuing incomplete regions (https://github.com/maidiu/rawlsing/issues/1454#issuecomment-7661669117). Recruit the relevant exact findings, adverse and native producer/consumer correspondence; do not copy its provisional numerical weights, scripted scenes, generic lotteries or experimental code as the native organism. Accelerate substantial connected realization of the complete iceberg → situated recruitment → actual activity → independently consequential world → own receipt and reconstitution → future recruitment circuit, across whole life. Use existing RŪḤ/NAHAG, HOME/HOMESPEC, MINE and historical constructional capital. This is a starting concentration within the enduring commission, not a new exclusive campaign, new authority, new spending or universal completion gate. Earlier bootstrap starting suggestions yield to actual live progress. Preserve nulls, opposition, independent life and exact evidence grades. Do not interrupt, duplicate or select outcomes for the separate FACSEAMILE HQ.";
const PRINCIPAL_ROLE_FOCUS={
  "HARMONIZER-A": "Forward constructive interconstitution: find and exercise shared producer/consumer joints linking independent material opportunity and commitment, actor-local historical recruitment, simultaneous meaningful activity, distinct receipts and later psychological/material consequences. Use compatible current native machinery first; seek whole-life leverage, not another encounter engine. Return actual detached evidence and incisive reuse/rewiring through #1461 and MINE-A; no takeover of writer custody.",
  "HARMONIZER-B": "Backward constitutive interrogation and elimination of static: derive necessary conditions of complete independent life, contradictory determination, slow historical organization, development and collective culture. Challenge generic lotteries, correlated or duplicated source force, stale receipt as current cue, missing semantic identity, false local completeness and unequal access mistaken for preference. Use exact controlled contrasts, nulls, actual performed consequences and appropriate uncertainty envelopes; no invented calibration or mandatory expiry. Return independent evidence and precise corrections through #1461/MINE-A, not common writes.",
  "MULCHINEER I": "Within incumbent H01 actor-local custody (#1457/#1459 actual successors), make the whole iceberg operative through owned present solicitation and retained organization, opposed and positive currents, embodied/affective life, particular-person significance distinct from own good and received limit, autonomous private comparison and refunctioning across relations. Develop actual later consumers of durable reorganization (including C5/MUST-018 through competent inherited owners), not generic recall, scalar attraction or type. Extend development through actual embodied practice, receipt, acquisition and later exercise. Reuse native formation/recruitment/afterlife and compatible M2 producers; execute eligible general construction, not only proposals.",
  "MULCHINEER II": "Within incumbent H01 world/continuity custody (#1458/#1460 actual successors), build independently becoming DUNYĀ: changing wages, prices, finite/scoped means, actual work/payment/owing, care, household obligations, transport/closure, accepted commitments and actual time allocation, independent Others, persisting artifacts, institutions and collective practice. Make worldly changes alter actual access, competing activities and consequences before receipt; no manufactured encounters. Extend originary care, bodily maturation and development through independent material/social life, not age milestones. Reuse H424 and current M1/ordinary_life/ordinary_occasions/material/cultural producers; preserve consent, scoped ownership and real counterexamples.",
  "LIVE-GEN": "Within existing finite qualified investigation/provider limits, make operative source-qualified LLM semantic construction part of actual life rather than post-hoc explanation or fixed scene templates. Use independent object/world, actor-owned situated field, expression/receipt, optional formation and actual later consumer. Extend meaningful variable-resolution occasions and genuine unexpected/null possibilities through incumbent FH2/parent-world and ordinary-life paths. No prewritten destiny, forced participation, new paid calls/retries or FACSEAMILE duplication. Route exact missing representation/qualifier/consumer to existing owners.",
  "MINE-A": "Sole common native documentary/strategic custody (#1452): receive actual R66/FAC26 and later FAC27–31 and successor returns into existing transformations, native versions, producer/consumer/residual, strategy and navigation. Verify materialization and real builder use, not notification or new inventory. Keep GitHub-only authenticated package and live locator; actual native R1/R2 candidate and selected R45 are distinct. Install only the additive principal reporting and concentration text from the portable PROMPT_A/B into actual native prompt files under sole guarded custody, conserving richer current successors, never wholesale replacement. Verify exact owner/HOME incorporation; preserve source/execution/independent/protected grades. No organism engineering.",
  "MINE-B": "Independent causal investigation on the existing review-only branch. Authenticate actual GitHub carrier without other-account Library dependency. Challenge R66 and later FAC27–31/current native correspondence: false equivalence of local capability and interconstituted life, missing independent Other and causal ancestry, stale receipt, static weights, unequal opportunity, scope/grade inflation, neglected development/collective life and actual builder utility. Run discriminating courts within custody; submit exact versions, adverse/positive evidence and receiving corrections to A; no common write or waiting for native prompt installation.",
  "INFERENCE ECONOMY": "Within incumbent #1484/#1378/#1465 scope, make rich historically productive native life sustainable without flattening the iceberg, erasing dormant/opposed/rare positive possibilities, conflating own receipt with world, or replacing operative meaning with cached generic choices. Preserve actual source, actor/capture boundaries, independent objects/Others; expand selectively at consequential new contexts. Compare matched causal histories and actual subsequent selected/exercised effects. Distinguish resource use from transport bytes; no new budget, cap bypass or empirical certainty.",
  "CONVERGENCE": "Within #1524/#1442, prioritize actual compatible joined operation and exact inherited regression repair. FAC31's current C four joined workflows were red; resolve live successors and actual failure evidence, not presumed green. Receive compatible M1/M2/LIVE-GEN/IE through existing owners; connect independent schedule/material/receipt, operative historical currents, expression, reconstitution and later exercise. Preserve unrelated capabilities and exact regression/independent evidence; demonstrate a coherent native continuing-life cut without universal perfection, competing runtime, protected merge or owner usurpation.",
  "G4-HQ": "Continue the separate documentary whole-organism stewardship role; the other HQ continues FACSEAMILE. Verify actual native receiving/builder use of R66 and subsequent discoveries; preserve all six residual regions and historical inheritance through existing CIC/O-Index/SOROKUDA/MINE. Resolve CO/NEIGHBOR HOME-local reciprocal synthesis through incumbent owners, verify exact incorporated HEAD, not notification. Pursue exact #1095 task/dependency/authority/review currentness and matching paired progress through competent PROGRAMMA authority; scoped holds do not halt other documentary work. No native writer, engineering commission, FACSEAMILE takeover or protected edit."
};
const PRINCIPAL_REPORTING="### Continuous work and direct reports to the principal\n\nAt the very bottom of every return, include a short **TO YOU** section.\n\nState **YOUR ACTION: NONE** if I do not need to do anything. If my involvement is required, identify it explicitly using a label such as **DECISION**, **PROBLEM**, **MISSING**, **NEEDS LOCAL CHECKOUT**, or **APPROVAL**. Explain exactly what I need to do, why it is necessary, and provide the relevant link, command or artifact.\n\nDistinguish my responsibilities from another agent's responsibilities and your own remaining work. Do not make me read a lengthy report to discover whether something requires my attention. Keep the user-facing report concise and bank detailed evidence in existing records.\n\nState your own operational condition:\n\n- **CONTINUE:** Useful authorized work remains. Proceed independently; if the turn ends, give the exact banked frontier and next eligible operation.\n- **WAITING:** No other productive work is rightly eligible. Identify the precise blocker, who must resolve it, what must change, and what you will resume afterward.\n- **COMPLETE:** The commissioned scope has genuinely been completed at its qualified evidence grade, not merely a local increment.\n\nAn outstanding limitation is not necessarily a blocker. If one path is held but other useful work remains, continue that work.\n\nWork through successive substantial jobs within each turn. Complete, verify and bank each useful increment, then advance the next eligible operation. Do not stop merely to report progress, seek unnecessary confirmation or refine a minor issue indefinitely.\n\nMaintain a compact, recoverable continuation frontier. Stop only when explicitly directed, when a genuine blocker leaves no further authorized work, or when actual turn or tool limits prevent further progress. Preserve all established scope, custody, authority, safety, consent, source/privacy and spending boundaries. Never imply unattended work after a turn.";
function principalLaunchAmendment(role){req(typeof PRINCIPAL_ROLE_FOCUS[role]==="string","missing principal role focus "+role);return PRINCIPAL_FACSEAMILE_CONCENTRATION+"\n\n"+PRINCIPAL_ROLE_FOCUS[role]+"\n\n"+PRINCIPAL_REPORTING+"\n\n";}
function prompts(q){
 const L=q.governance.bootstrap_location,base=L.source.slice(0,L.source.lastIndexOf("/")+1);
 let o=`# RŪḤ fleet — fresh successor prompts · ${q.revision}\n\nGenerated from frozen RUH_ROADMAP.json plus the principal's 2026-12-13 current-concentration and reporting amendment. Candidate preparation, not dispatch. One successor chat per role; establish noncolliding custody with its own predecessor. Host/model/effort and grants principal-selected. Prior account allocation is a launch plan, not verified session state. Full evergreen is substantive commission. No new scope, paid call, source/human authority, protected write or FACSEAMILE interruption. Full MCR-C/00D when actually required.\n\n`;
 for(const role of q.roles){const x=q.frontier.first_owner_operations.find(v=>v.role===role.role);o+=`## ${role.role} · ${role.launch_group==="OTHER_ACCOUNT_PLAN"?"Other account":"Current account"}\n\n\`\`\`text\nBECOME CONTINUING ${role.role} — RŪḤ / NAHAG.\nAGENT_TYPE: ${role.title}\nINTELLIGENCE_LEVEL: ${role.level} (recommended)\nEXECUTION_SCOPE: ${role.scope}.\n\nRead your complete live successor evergreen:\n${base+role.evergreen_file}\n\nResolve actual incumbent source, OATH/PROGRAMMA and currentness, role frontier and custody. Consult MINE STATUS and actual A frontier; START_HERE is navigation, not selection:\n${L.mine_status}\n${L.mine_frontier}\nBootstrap until authenticated native strategy adoption:\n${L.view}\n\n${role.mission}\n\nFirst proposed concentration (${x.movement}): ${x.operation}\n\nUseful return: ${x.product}\nIf supported: ${x.if_supported}\nIf adverse: ${x.if_adverse}\nIf held: ${x.if_held}\n\n${principalLaunchAmendment(role.role)}These are proposed starting opportunities, not new grants or fixed tasks. Resolve actual changed source first; if obsolete, continue eligible independent work. Use the active native strategy only after actual frozen-cut competent receiving; otherwise the bootstrap is candidate. Preserve the positive-life/new-ends selection check; do not let the near horizon turn into instrumental-only development. Return exact productive result, adverse/hold, native version or unknown, strategy impact or NO_CHANGE and next operation through incumbent channels: ${role.return_channels.map(n=>'https://github.com/maidiu/rawlsing/issues/'+n).join(' · ')}. No routine HQ gate. Respect independent evidence and public-source rights.\n\nSHAMAYIM GOVERNS. OSHA ANCHORS. MULCH THE WHOLE. GO.\n\`\`\`\n\n`;}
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
 for(const x of q.roles){const s=read(x.evergreen_file);req(s.includes("## Principal's continuing-work and reporting amendment — 2026-12-13")&&s.includes(PRINCIPAL_REPORTING)&&s.includes(PRINCIPAL_ROLE_FOCUS[x.role]),"principal amendment missing "+x.role);req(typeof s==="string"&&s.startsWith("# ")&&s.includes("## The campaign you enter")&&s.split("\n").filter(v=>v.startsWith("**AGENT_TYPE:** ")).length===1&&s.includes("**AGENT_TYPE:** "+x.title)&&s.includes("**EXECUTION_SCOPE:** "+x.scope),"role file identity "+x.role);}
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
