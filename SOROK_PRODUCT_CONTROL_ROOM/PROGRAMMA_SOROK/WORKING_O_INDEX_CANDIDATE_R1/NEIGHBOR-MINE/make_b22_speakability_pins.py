"""Build exact parent/leaf scope and per-constituent comparison plan from current read-only candidate.
Group completeness is scope accounting, not an adequacy verdict. Preserve explicit G4-B22 pins.
"""
from pathlib import Path
import json
from neighbor_mine import conn,sha,require
from neighbor_mine_b22 import REL,EXIST
c=conn(Path('neighbor_mine.sqlite'),True)
BASE='34ab6bc2a1520905250fa3c7ec947dd526538df62d6bf243cc74f2757f68fe3c'
require(sha(Path('MANIFEST.json').read_bytes())==BASE,'B22_PLAN_BASE')
head=dict(c.execute('select object_id,version from org_head'));payload=lambda i:json.loads(c.execute('select payload from org_version where version=?',(head[i],)).fetchone()[0]);q=lambda i:payload(i).get('statement',payload(i).get('proposition',payload(i).get('requirement')))
# Native G4-B22 explicit exact before pins, not inferred from a common cut.
g4={
'CO-A:CO-A-R56.C02.04':'df13cc68d8a5af6eafce4c61739ca731df406bbca1aed503b3035abd9e34b361',
'CO-B:B-CO-R078.04':'842fad862bbc32282bc1639fe4ffe280ce0b0174cb2de82f226f877c95c9f9cb',
'CO-A:CO-A-R56.C02.05':'910bf1636337b2feccf27f639e8bfa27e0506d1470e7cd63714f5010b5ea9b14',
'CO-B:B-CO-R078.05':'d2de24ded20b680f3ea3f49843c3c08abb172e1625c527de02cc45b4918004e1',
'NEIGHBOR-A:NEI-A-R052.C01':'3c8ef4ffb42ee99db351576f5882231596e3777427660e07692f0aaee7e8b313',
'NEIGHBOR-B:NB-R062.C7':'99f5aeccda8680f556e8c6df263880c08e89a896ce126ce12aa1ef2436e40864',
'CO-B:B-CO-R082.01':'04b6ccc24c0ae4dbf3a29b4c114cb6e5e6c656a24d0aff7f6a1e6b6bb5f00acd',
'CO-B:B-CO-R082.02':'a63682a3d8edde4a6deea7ad168f1c079ff19466527e8d32eed5673463e03428',
'CO-B:B-CO-R082.03':'08c4dc94cf822a84a3ce36b9af93ec9f777e63be99a045e8b3e6ebe7144e4e82',
'NEIGHBOR-A:NEI-A-R050.C04':'1ea0877ca471ee6c6fcb17d09e3e207c3f85bc2c3ed385fbfc449dda176265d2',
'CO-B:B-CO-R077.01':'81562c41ab36581ca633a990fc057e75b2a07246954de0b78bd9a67edb6a90a8',
'CO-B:B-CO-R077.08':'cb0a436861baf2d6d681b1315867683e7790f98e1823bb43e6bf09128378de43',
'CO-B:B-CO-R077.09':'bb201a6b840f521ae330aa29955ad09f9810197cdb34025c62d26803f0345aee',
'CO-B:B-CO-R077.11':'c11994d08b7a4c0937d4b8081026084ad3dfc533174aa0c296c0c85efd2fac36',
'CO-B:B-CO-R078.01':'7d48c08d27d6db89380a7193cc8524bf4e968ea5a9088d130f7330dcc581e99d',
'CO-B:B-CO-R078.02':'99de001e22f63d28cd5fcec58adb683a73a8a7bc3c2ace133570211291de3a13',
'CO-B:B-CO-R078.03':'6c4e7d00c272a23440b0dd88f9449dfb2c6711db24cefb07768c49d3a8b8bcd4',
'CO-B:B-CO-R079.02':'1b439802ba40eafbd38e6caef5c2b9400ff2ceb45095e5f9b451105fde947d5d',
'CO-B:B-CO-R079.06a':'0b30dde2f1a06534c0e0646135e8775b219438b29c41bbfca18bf93ad6d6ef12',
'CO-B:B-CO-R080.02':'aa267835db85282992f4f9d044143dd653eb8444baab9c87a0283f252110dbb9',
'CO-B:B-CO-R082.04':'d212190d621062edc826a2b65697adc4c2e8da8a2567272b75375fc95756c45a',
'CO-A:CO-A-R56.C02.03':'6f39d80838bd76b269bd92309a5b2f92fc739b82e6e1a8bf2f0983cfa1899310',
'CO-A:CO-A-R56.C03.03':'fca0f580d7eaf3baa6c0c8e29d9b6b14f4d27a5239e0a2ed12140f0046e4d238',
'CO-A:CO-A-R56.C03.06':'cfecdb6c21c8f07c0b013d95e12c8a9c90f4bb5b2311c409b5deb182c24dbe6c',
'NEIGHBOR-A:NEI-A-R055.C02':'7da5c94fc3cbd8d2d36402a8d6b2fa84f4f9d2162fe30e235fdb7f0e96f4592f',
'ACTUAL-REL:R87:own_vocal_evidence':'344312658f801ce2182aadd3042eb26480309f05956017a87294e2f5821288c1',
'ACTUAL-REL:R87:B14:audible_access_not_focal_receipt':'d87f540d5f55f87775e3c4bc9219d1452e45b74ec7260b93dbedce867e333ce5',
'ACTUAL-REL:R87:B14:joined_material_and_focal_afterlife':'924d12196cb154971ae901aa991194e02024315908b446111720766424eb6465'}
require(all(head.get(i)==v for i,v in g4.items()),'B22_G4_EXACT_BEFORE')
parents=[f'CO-B:B-CO-R{x:03d}' for x in range(77,83)]
rows=c.execute("""select p.endpoint_id,q.endpoint_id from org_head h join org_version v using(version) join org_participant p using(version) join org_participant q using(version) where v.relation_type='native_constituent_scope' and p.role='requirement' and q.role='full_scope_constituent'""").fetchall();pmap={b:a for a,b in rows};group=sorted(b for a,b in rows if a in parents);require(len(group)==48 and len(set(group))==48,'B22_GROUP_FULL_SCOPE');cross=sorted(i for i in g4 if not i.startswith('ACTUAL') and i not in group);require(len(cross)==9,'B22_CROSS_SCOPE');scope=parents+group+cross
compared={i for i, in c.execute("select distinct p.endpoint_id from org_participant p join org_head h using(version) join org_version v using(version) where v.relation_type='required_actual_correspondence' and p.role in ('specified_requirement','specified_constituent')")};require(not set(scope)&compared,'B22_SCOPE_NOT_NEW')
P='PARTIAL_BOUNDED_CORRESPONDENCE';U='UNASSESSED_AT_REQUIRED_SCOPE_ADJACENT_BOUNDARY_ONLY';G='UNASSESSED_PRODUCT_POLICY_OWNER_SCOPE';vocal='vocal_manner_not_disclosed_meaning';pledge='undertaking_optional_private_afterlife'
# Deliberately assign partial only where evidence actually tests a distinction. Unassessed claims remain unassessed.
partials={
'CO-B:B-CO-R078':(['audible','joined',pledge],'The latter articulation/receipt/formation distinctions are exercised; no joined six-stage circuit or readiness/intention proof.'),
'CO-B:B-CO-R078.04':(['audible','joined'],'Actual authored speech with different access and selected receipt; no comprehension or broad actor-originated lexical disclosure.'),
'CO-B:B-CO-R078.05':(['joined',pledge],'Optional memory/rehearsal following actual selected receipt; not general durable change or technique causality.'),
'CO-B:B-CO-R078.06':(['audible','joined',pledge],'Actual access and selected receipt can diverge, actual selected receipt and formation can diverge. Other transitions not separately established.'),
'CO-B:B-CO-R082':(['own',vocal,'audible'],'Actual performed vocal cue and limited sensory projection; no arbitrary actor-owned disclosure or generic model privacy proof.'),
'CO-B:B-CO-R082.01':(['own',vocal],'Own actual expressive cue and later independent formation, observer hears cadence but not private unease or complete explanation.'),
'CO-B:B-CO-R082.02':([vocal,'audible'],'Physical vocal occurrence persists when hearing blocked; recipient/access and selected receipt vary. Actual lexical understanding and all observer effects unproved.'),
'CO-B:B-CO-R082.03':([vocal,pledge],'Finite surface/packet exclusions witnessed, not proof of general no-leak under all capable-model outputs.'),
'CO-A:CO-A-R56.C02.04':(['audible','joined'],'Authored speech separately received or not; actual understanding and general disclosure not demonstrated.'),
'CO-A:CO-A-R56.C02.05':(['joined',pledge],'Selected receipt and optional formation/rehearsal distinct; broad durable change remains unassessed.'),
'NEIGHBOR-A:NEI-A-R052.C01':(['own','affect'],'Own performed vocal reception and optional subsequent affect/action distinguished; not generalized self-understanding.'),
'NEIGHBOR-A:NEI-A-R050.C04':(['own',vocal,'audible'],'Actual public cue, limited sensory surface, optional actor-local receipt/afterlife distinct; intention, narrator and broad lexical disclosure remain unassessed.')}
# Constitutive residuals per native statement (not interchangeable test quotas).
form={'.01':'Vary history-specific investment with same fact and material setting; R26 affect/cadence and B14 access do not vary investment.','.02':'Vary actual historically acquired shame; unease is not shame or shame-sensitive disclosure.','.02a':'Vary actual/anticipated status risk independently of shame; distinguish material sanction and appraisal.','.03':'Vary embodied fatigue while holding recipient history fixed; physical cadence alone does not establish speakability.','.03a':'Vary anger independently of fatigue/trust; no automatic expression attribution.','.04':'Vary desire to be known and separately actual disclosure/abstention; do not infer desire from SAY or selected attention.','.04a':'Vary particular anticipated reception independently of desire; separate actual listener uptake.','.05':'Vary need/help and speech under same actor-local circumstances; received promise is not a disclosure request.','.05a':'Vary actual and apprehended authority independently of need; R26 recipient qualification is not power-sensitive formulation.','.06':'Vary actual privacy opportunity and actor-owned lexical choice; limited projection is not relation-specific readiness.','.06a':'Vary reciprocal lived history, not seeded trust score; compare actual selection.','.06b':'Vary particular addressee at same history/fact, not mere audibility.','.07':'Vary current task occupancy and actually selected articulation; no invented intention.','.07a':'Vary qualified self-access independently of task; analyst information is not formulation.','.08':'Compare actor-local self-access and actual attempted articulation at same analyst-known fact; finite projection is not actor formulation.','.09':'Vary shared side-by-side activity vs direct question with held fact and independent other; prior repair/receipt does not establish increased speakability.','.10':'Vary stranger vs partner and painful vs mundane content; no monotone trust/revelation function.','.11':'Matched fact, addressee, shared task, others present, power and self-knowledge contrasts; do not infer from generic speech.'}
trans={'.01':'Independently vary access and intention; qualified option is not intention to ask.','.02':'Separately vary intention and readiness; selected ORIENT does not prove either.','.03':'Separately vary readiness and actual performed lexical articulation; cadence is not readiness.'}
acts={'.01':'Require actual situated truthful disclosure with separate evidence of proposition truth and actor authority, not merely SAY.','.02':'Distinguish knowing deception from sincere inaccurate self-account; B19 operative mistaken claim is not intentional lie.','.03':'Actual incomplete story/partial truth with separately qualified evidence, not generic finite output.','.04':'Actual joking as practical move with situated relation and consequences, not tone label.','.05':'Actual uncertainty/inability to formulate vs deliberate non-answer; no hidden fact disclosure compelled.','.06':'Actual independently selected refusal, not simply unselected ORIENT or no reception.','.06a':'Actual accidental overdisclosure with intention and audience receipt separately qualified; finite projection exclusions not proof.','.07':'Actual silence in situated care/resistance history; no automatic inhibition or inferred refusal.','.08':'Actual knowingly false assertion, independent belief formation, practical cost/benefit and correction without rewritten history; not B19 sincere mistake.','.09':'Distinguish actor-owned historical formation from rendered confession and trust; controlled tests do not establish arbitrary narrative/selection independence.'}
select={'.01':'Actual ordinary actor-owned selection exists in R26, but no matched storyteller/intimacy optimization contrast; source/provider authority not generalized.','.02':'No trust-as-automatic-reward proof or platform behavior qualification; distinguish historical uptake from product metric.','.03':'Independent lawful affection, refusal, cruelty, boredom and unseen other activity from actual history; no scripted reward.','.04':'Actual production selector and policy constraints, not a sourcefree callback or renderer, needed to assess satisfaction/retention/sales pressure.'}
policy={'.01':'Product reward/content route semantics and actor historical authority need competent product owner examination; not inferred from fictional event.','.02':'Achievement targets require product/UX/economy evidence beyond runtime controlled witnesses.','.03':'Revenue-driven dependency requires product incentive and actual platform evidence, not inferred from material dependency.','.04':'Platform noncoercion and fictional moral agency require separate product and runtime adjudication.','.05':'Actual ordinary chore versus dramatic scene consequence must be assessed without assuming product priority from runtime tags.','.06':'Product success measures must be assessed separately from emotional change; no empirical/product inference.'}
parentrem={77:'Full speakability constellation unassessed: relation investment, shame/status, body, authority, help, privacy, addressee, competing task, self-access and actual articulation need independent contrasts.',79:'Whole strategic actual expression family not established by ordinary vocal cue, human authored pledge or mistaken self-account. Preserve separate truth, intent, uncertainty, refusal and consequence.',80:'Actor-owned selection/ordinary activity must remain distinct from storyteller/user-retention optimization; no whole production policy or full historical range established.',81:'Product noncommodification/retention governance is separate from actual organism event semantics; product and competent owner evidence required.'}
cases=[]
for i in scope:
 if i in partials:tags,rem=partials[i];jud=P
 elif i.startswith('CO-B:B-CO-R'):
  tail=i.split('-R')[-1];r=int(tail.split('.')[0]);suffix=tail[3:];jud=G if r==81 else U
  if not suffix:rem=parentrem[r];tags=[] if r==81 else ([vocal,'audible'] if r==77 else ['self',vocal] if r==79 else [pledge,'own'])
  elif r==77:rem=form[suffix];tags=[vocal,'audible']
  elif r==78:rem=trans[suffix];tags=[pledge,'audible']
  elif r==79:rem=acts[suffix];tags=['self'] if suffix in ('.02','.08') else [vocal,pledge]
  elif r==80:rem=select[suffix];tags=[pledge,'own']
  elif r==81:rem=policy[suffix];tags=[]
  elif r==82:rem='Actual newly acquired meaning intentionally entering the tip versus analyst-state leakage needs distinct actor-selected lexical act and receiver evidence; finite projection alone is not proof.';tags=[vocal,'own']
  else:raise ValueError(i)
 else:
  rem,tags={
   'NEIGHBOR-B:NB-R062.C7':('Own vocal receipt and later optional affect do not demonstrate subsequent self-understanding.',['own','affect']),
   'CO-A:CO-A-R56.C02.03':('Readiness vs articulation needs separate actual variation, not performed speech alone.',[vocal]),
   'CO-A:CO-A-R56.C03.03':('Partial truth needs actual grounded claim and distinct evidence/intent; no lexical disclosure witness here.',[vocal,'self']),
   'CO-A:CO-A-R56.C03.06':('Selected refusal/silence distinct from unselected recipient ORIENT, no action or blocked access.',[pledge,'audible']),
   'NEIGHBOR-A:NEI-A-R055.C02':('Guest presence altering continuing conversation needs actual independent addressee and presence variation, not mere audibility.',[vocal,'audible'])}[i];jud=U
 cases.append([i,head[i],tags,jud,rem])
# Native parent identity for cross-family leaves, including nested leaf IDs.
for i in cross:
 if i not in pmap:
  cand=[p for p in head if i.startswith(p+'.') and c.execute('select kind from org_object where id=?',(p,)).fetchone()==('source_requirement',)];require(len(cand)==1,'B22_CROSS_PARENT:'+i);pmap[i]=cand[0]
used=set(scope)|set(EXIST.values())|{i for _,_,_,parts,_,_ in REL for i,_,_ in parts};pins={i:head[i] for i in sorted(used)}
res=[]
for r,tag,desc,owner in [(77,'relation_specific_speakability','Qualify actual same-fact articulation across independently varied history, addressee, authority, task, body and self-access, including legitimate no speech. No trust/revelation ladder.','Existing CO constitutive actor recruitment/expression and NEIGHBOR encounter owners'),(78,'distinct_disclosure_transitions','Keep access, intention, readiness, actual articulation, uptake and durable change distinct. Reuse actual qualified reception and optional formation witnesses; do not infer earlier transitions.','Existing CO/NEIGHBOR actor selection and experience owners'),(79,'strategic_actor_owned_expression','Qualify truth, knowledge, uncertainty, omission, lying, joke, refusal and inadvertent overdisclosure against independently changing listeners and world; preserve sincere mistake and ordinary silence.','Existing CO/NEIGHBOR semantic and expression owners'),(80,'independent_selection_not_optimization','Assess actor-owned lawful choices and ordinary tasks separately from any storyteller or product selection; no automatic intimacy/content reward.','Existing CO/NEIGHBOR actor owners and product governance'),(81,'product_noncommodification','Separate actual fictional events from reward design, monetization and platform noncoercion. Route product evidence, do not credit organism witness as product proof.','Existing SOROK product and competent governance owners'),(82,'limited_tip_actual_new_meaning','Distinguish actual actor-owned lexical expression of acquired meaning from finite source projection exclusion; preserve separate actual access and reception, no universal privacy claim.','Existing CO/NEIGHBOR expression and MII owners')]:
 ids=[i for i in scope if i.startswith(f'CO-B:B-CO-R{r:03d}')];res.append([tag,ids,desc,owner])
D={'base_manifest':BASE,'g4_b22_exact_before':g4,'all_expected_versions':pins,'parents':{i:pmap[i] for i in group+cross},'native_scope':{'group':'B-CO-C17','parents':parents,'explicit_full_scope_constituents':group,'cross_family':cross},'cases':cases,'residuals':res,'qualification':'Full selected group scope accounting including distinct product-policy scope; no whole adequacy/absence claims. G4 B22 pins and prior actual witness identities conserved.'}
Path('b22_speakability_pins.json').write_text(json.dumps(D,indent=2,ensure_ascii=False)+'\n');print('scope',len(scope),'pins',len(pins),'judgments',{j:sum(x[3]==j for x in cases) for j in [P,U,G]})
