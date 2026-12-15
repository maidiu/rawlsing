"""Freeze exact effective native heads for the bounded generativity/inquiry tranche."""
from pathlib import Path
import json
from neighbor_mine import conn
B=Path(__file__).resolve().parent;c=conn(B/'neighbor_mine.sqlite')
# Judgment, not inherited grade. Parent disposition explicitly cannot accredit all leaves.
rows=[]
def add(parent, pairs):
 for suffix,rels,j,rem in pairs:
  i=parent+suffix; h=c.execute('select version from org_head where object_id=?',(i,)).fetchone();assert h,i
  rows.append([i,h[0],parent,rels,j,rem])
# Actual cross-object route has distinct producer, nomination, first trial, later uptake.
G='optional_cross_object_nomination';T='trial_not_project';U='distinct_later_takeup';F='forged_history_refused';I='incidental_sign_contrast';Q='historically_frustrated_public_inquiry';P='private_rehearsal_to_trial';H='ACTUAL-REL:R87:B13:produced_object_to_received_reference';B13='ACTUAL-REL:R87:B13:cross_object_end_refunctioning';V='ACTUAL-REL:R87:B13:possible_end_to_cold_trial'
add('CO-A:CO-A-R32',[
 ('',[G,T,U,H],'PARTIAL_REALIZATION_SOURCEFREE_CONTROLLED_HISTORICAL_ROUTE','Actor-local generative occasion and new project shown; general imaginative and contradictory novelty remain unassessed.'),
 ('.C01',[G,H],'PARTIAL','Prior lived culturally mediated practice and independent later object inspection qualify novelty; nomination callback supplies content, not proved endogenous semantics.'),
 ('.C02',[G,I],'PARTIAL','One exercised cultural discriminator and incidental sign route; broader embodied, defensive and contradictory differentiation unassessed.'),
 ('.C03',[G,T,U],'BOUNDED_DISTINCTION_EXECUTED','Nomination, end, trial, project distinct; fantasy and motive structure not fully represented by these receipts.'),
 ('.C04',[T,U],'PARTIAL','Selected trial plus later distinct encounter permits optional project; untried arm no project. Enjoyment, failed trial and personally adverse success not witnessed.'),
 ('.C05',[G],'UNASSESSED_BEYOND_ONE_GENERATIVE_ROUTE','No evidence of diverse creativity/defensive counterfactual/habitual acceptance mechanisms.')])
add('CO-A:CO-A-R30',[
 ('',[I,G,U],'PARTIAL_ROUTE_NOT_FULL_CAUSAL_REALIZATION','Strict incidental own-act unexpected consequence route inspected and direct-tested; R55 distinct later object actual route is adjacent, not proof of own unforeseen consequence.'),
 ('.C01',[I],'SOURCE_BOUNDARY_NOT_ACTUAL_UNFORESEEN_EVENT','Typed direct witness compares expected tags to received tags, not independent runtime production or semantic unexpectedness.'),
 ('.C02',[I],'PARTIAL_DIRECT_FUNCTION','No received sign means no candidate in fixture; not evidence of conscious attention/ignorance/valuation.'),
 ('.C03',[G,T,U,I],'PARTIAL_ADJACENT_ACTUAL_ROUTE','Optional formation and distinct takeup actual in cross-object route; own unintended result, no receipt affecting another life and adverse valuation remain unassessed.'),
 ('.C04',[I,T,U],'PARTIAL','Separate origin and later project; source flags guard original intent; no broad causation or positive outcome claim.')])
add('CO-B:B-CO-R017',[
 ('',[G,T,U,V],'PARTIAL_REALIZATION_SOURCEFREE_CONTROLLED','Prospectable end, untried branch, trial, later independent reencounter and project reentry shown; no full general motive/competence.'),
 ('.01',[T],'PARTIAL','First scoped qualified trial before project; not all bodily/skill contexts.'),
 ('.02',[I,G,U],'PARTIAL_ADJACENT_ROUTE','Incidental own-act candidate direct-tested; cultural cross-object future project runtime shown separately.'),
 ('.03',[T],'BOUNDED_UNTRIED_BRANCH_EXECUTED','Offered trial declined; later ordinary inspection cannot mint project without distinct prior trial.'),
 ('.03a',[T,U],'PARTIAL','Successful actual trial not automatically durable project. Actual failed trial not newly tested.'),
 ('.04',[G,H],'PARTIAL','Acquired earlier practice mediates different object; method transformation beyond this bounded route unassessed.'),
 ('.05',[G,T,U],'BOUNDED_DISTINCTIONS_EXECUTED','Candidate/actor end/issued trial/actual performance/project separate; reproducible competence unassessed.'),
 ('.06',[I],'UNASSESSED_BODILY_RELIEF','Incidental route does not infer conscious value; bodily relief/helper attribution not tested in this tranche.')])
add('CO-B:B-CO-R027',[
 ('',[I,T,U],'PARTIAL','Expected sign, received sign, later actual trial and project separate; actual objective difference vs appraisal not independently contrasted here.'),
 ('.01',[I,Q],'BOUNDED_SOURCE_AND_DIRECT_FUNCTION','No inferred object identity/valuation, hidden rule causation or comprehension. Direct fixtures not complete first-person epistemology.'),
 ('.02',[I],'PARTIAL_DIRECT_FUNCTION','Expected-tag comparison and received-cue prerequisite shown; actual unreceived world consequence contrast remains open for this route.'),
 ('.03',[I,G,U],'PARTIAL_ADJACENT_ACTUAL_ROUTE','Cross-object takeup after earlier cultural history; do not equate with unforeseen shared-practice result.')])
add('CO-B:B-CO-R035',[
 ('',[I,G,T,U],'PARTIAL','New actual object with distinct history; strict unforeseen own-act route direct only; reception, nomination and takeup remain distinct.'),
 ('.01',[I],'SOURCE_BOUNDARY','No native actual world test of unforeseen production here.'),
 ('.02',[I],'UNASSESSED_UNRECEIVED_OTHER_LIFE','No received sign yields no offer in fixture, not a world-level unequal-receipt court.'),
 ('.03',[I,G,Q],'PARTIAL','Actor-local qualified novelty/inquiry, optional nomination/no comprehension; threat and misrecognition not exercised.'),
 ('.04',[T,U],'BOUNDED_ADJACENT_ACTUAL_CONTRAST','Cross-object actual exploration can form project; untried no project. Strict own-act origin and broader failed exploration unassessed.'),
 ('.05',[I,T,U],'PARTIAL','Original practical expectation and later end retained separately; no guaranteed good. Semantic interpretation remains provisional.')])
add('CO-A:CO-A-R17',[
 ('',[P],'SOURCE_ROUTE_PARTIAL_DIRECT_FUNCTION','History-qualified private rehearsal and trial projection directly exercised; real history genesis and full later actual behavior not run.'),
 ('.C01',[P],'PARTIAL','Actor-owned memory/evidence pair required for internal option. Social rhythm or demonstration → memory not executed here.'),
 ('.C02.04',[P],'BOUNDED_DIRECT_FUNCTION','Capacity, actual selected WAIT-shaped receipt, matching history and later projection distinguished; actual runtime exercise still unassessed this tranche.'),
 ('.C03',[P],'PARTIAL','Bare WAIT no internal receipt, optional private end not action; broad self-account/behavior separation unassessed.'),
 ('.C04',[P],'PARTIAL','Private possible end becomes eligible later trial at same location; transfer, teacher criticism or actual later uptake not run.'),
 ('.C05',[P],'PARTIAL','Capacity and historical access guard, fallible reconstructed content; no broad disabling or culturally divergent model test.')])
add('CO-B:B-CO-R036',[
 ('',[P],'SOURCE_ROUTE_PARTIAL_DIRECT_FUNCTION','Private rehearsal history, selected time carrier and separate possible-end admission; no native runtime end-to-end court this tranche.'),
 ('.01',[P],'BOUNDED_DIRECT_FUNCTION','Owned memory, exact received evidence, location, capacity; duplicated origin and foreign source refused.'),
 ('.02',[P],'PARTIAL_DIRECT_FUNCTION','Private imagined content retained distinctly from perception; fixture-selected WAIT not an independently executed world step.'),
 ('.02a',[P],'PARTIAL_DIRECT_FUNCTION','Private receipt is not new world event and no new perception/permission; imagined departure/apology not actually tested.'),
 ('.03',[P],'BOUNDED_DIRECT_FUNCTION','Admitted private end recruits later eligible trial without present cue; later actual performance not run.'),
 ('.04',[P],'PARTIAL','Historical-source join and forged memory refusal; whole unperformed childhood fabrication court absent.'),
 ('.05',[P],'UNASSESSED_EXTENDED_REFLECTION','Bare WAIT is not thinking; one private act not proof of long reflection without change.')])
add('CO-B:B-CO-R041',[
 ('',[G,P],'PARTIAL','One culturally acquired generative occasion and one private method; breadth/constriction and durable method reorganization remain unassessed.'),
 ('.01',[G,P],'PARTIAL','Historical source/capacity change alters available novelty; no general richness/narrowing construct.'),
 ('.02',[G,T,P],'PARTIAL','No nomination/untried arms conserve lack of new project. Long reflection and ordinary alteration of method not witnessed.'),
 ('.03',[G,T],'PARTIAL','Child admits provisional end with no memories/projects before trial; no empirical conscious self-knowledge inference.'),
 ('.04',[G,P],'PARTIAL','Source-bound relational joins, not merely novelty scalar; no universal alternative architecture claim.')])
# Both NEIGHBOR interpersonal inquiry specs remain unassessed as interpersonal relations;
# exact source boundary is an explicit non-equivalence, not a manufactured actual join.
add('NEIGHBOR-A:NEI-A-R074',[
 ('',[Q],'UNASSESSED_INTERPERSONAL_INQUIRY','Institutional public notice is not a question to another independent person. Investigate addressed lexical selection, addressee receipt, human answer/refusal and continuing relation.'),
 ('.C01',[Q],'ADJACENT_NON_EQUIVALENT_SOURCE_ROUTE','Historical obstruction can offer INSPECT; actual relational curiosity not tested.'),
 ('.C02',[Q],'UNASSESSED','Public evidence seeking does not establish competing social purposes of question.'),
 ('.C03',[Q],'UNASSESSED','Already inspected suppresses same notice; no proof of forgetting/fading relational interest.'),
 ('.C04',[Q],'UNASSESSED','No interpersonal answer control in this route.')])
add('NEIGHBOR-B:NB-R097',[
 ('',[Q],'UNASSESSED_INTERPERSONAL_INQUIRY','Do not substitute public institutional investigation for actual reciprocal questioning.'),
 ('.C1',[Q],'ADJACENT_NON_EQUIVALENT_SOURCE_ROUTE','Own historical blocked attempt can offer public inspection; not actual human-directed question.'),
 ('.C2',[Q],'UNASSESSED','Recruitment by speech, trust, skill or relational stakes remains unassessed for question route.'),
 ('.C3',[Q],'UNASSESSED','No evidence of plural interpersonal question functions.'),
 ('.C4',[Q],'UNASSESSED','Prior notice receipt suppresses repeated candidate, not fading curiosity, forgetting or conflict.'),
 ('.C5',[Q],'UNASSESSED','No actual independent human answer/refusal witness.'),
 ('.C6',[Q],'UNASSESSED','No evidence of reciprocal two-center questioning in public notice route.')])
(B/'generative_spec_pins.json').write_text(json.dumps(rows,indent=2)+'\n');print(len(rows),len(set(x[0] for x in rows)))
