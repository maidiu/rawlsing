"""Select coherent, previously unbound rights and endings requirements at exact base."""
import json
from pathlib import Path
from neighbor_mine import conn,sha,require
from neighbor_mine_a26 import REL,EXIST
B=Path(__file__).resolve().parent
BASE='8c98a2279fe9fa131e99c18c60d3c4eb642f2c5cfa3eb569be71019eaa370105'
require(sha((B/'MANIFEST.json').read_bytes())==BASE,'A26_BASE')
c=conn(B/'neighbor_mine.sqlite',True);h=dict(c.execute('select object_id,version from org_head'))
prior={x[0] for x in c.execute("select distinct p.endpoint_id from org_participant p join org_head h on h.version=p.version join org_version v on v.version=h.version where v.relation_type='required_actual_correspondence'")}
R='surrender_not_ending_history';D='dated_structural_authority';W='withdrawal_does_not_erase_independent_care';L='living_limits_not_cessation';M='material'
groups={};cases=[];pins={}
def family(tag,parent,rows):
 ids=[]
 for suffix,witnesses,partial,residual in rows:
  i=parent+suffix;require(i in h and i not in prior,'A26_EXACT_UNBOUND:'+i);cases.append([i,h[i],witnesses,partial,residual]);pins[i]=h[i];ids.append(i)
 groups[tag]=ids
family('transfer_a','NEIGHBOR-A:NEI-A-R021',[
 ('',[M,D,'commons','stock'],True,'Actual repair, grant, stock bearer and institutional qualification distinct; full title/custody transactions and successful unauthorized taking unassessed.'),
 ('.C01',[M],True,'Repair retains owner/maker; actual LOOK reads changed condition. General showing/custody transfer held.'),
 ('.C02',[M],False,'Scoped use grant is not lending/entrusting with actual return/safeguarding obligations.'),
 ('.C03',[M,'stock'],False,'Repair/stock transfer is not gift or sale of an object with actual title/price effects.'),
 ('.C04',[M,D],True,'Actual repair changes condition/stock; subsequent expiry does not undo repair. Inscription/reclaim held.'),
 ('.C05',['commons','stock',D],True,'Private and commons resource bearers distinct; full rationed/promised/communal claims held.'),
 ('.C06',[D],False,'Blocked REPAIR is not successful unauthorized taking or variable detection.'),
 ('.C07',[M,D],True,'Material change precedes independent inspection, optional investment and later REPAIR/WAIT; not general reliance/intimacy.')])
family('transfer_b','NEIGHBOR-B:NB-R027',[
 ('.C2',[M,D],True,'Scoped use without title transfer; custody/repayment/return obligations held.'),
 ('.C4',[D,R],True,'Dated authority and site surrender change later action, not prior repair. Object reclaim and successful violation held.'),
 ('.C6',[M],True,'LOOK reads apparent changed condition; general showing and custody held.'),
 ('.C7',[M],False,'Unchanged owner after repair is not gift/sale or temporary custody obligations.'),
 ('.C8',[D],False,'Blocked unauthorized repair is not physically successful taking.')])
family('routes','NEIGHBOR-A:NEI-A-R084',[
 ('',[R,D,'mail'],True,'Separate site admission, channel and dated material authority; no general alternative same-target route algebra.'),
 ('.C01',[R,'mail'],True,'Site admission ends, separate mail route survives; general invitation, duty, information and question routes held.'),
 ('.C02',[R,'mail'],True,'Site_ref and separately configured recipient/medium/delay distinct; general route types held.'),
 ('.C03',[R,D],True,'Own admission and institutional evidence distinct; no general legal/social source authority.'),
 ('.C04',[R,D,'mail'],True,'Actual site, dated intervals, delay and separate occasion; general duration conditions held.'),
 ('.C05',[R,D],True,'Surrender and expiry operate; provenance fictional, not historically acquired route formation.'),
 ('.C06',[R],False,'Mail surviving entry surrender is not two separately sufficient same-target/mode authorities.'),
 ('.C07',[R,D,M],True,'Blocked/unresolved/permitted action and result distinct; successful unauthorized act unassessed.'),
 ('.C08',[R,D],True,'Private new end and other admissions do not restore visitor access; broad third-party conflicts held.'),
 ('.C09',[R,'mail'],True,'One route lost with surviving contact/practice; attachment/geographic evolution held.'),
 ('.C10',[D,R],True,'Dated authority and authored relinquishment, not behavioral merit; broader third-party changes held.')])
family('ending_a','NEIGHBOR-A:NEI-A-R103',[
 ('',[R,W,'notice'],True,'Local route ending, conserved practice, optional private afterlife, independent care/new pledge. Permanent no-contact, death and product authority held.'),
 ('.C01',[R,W],True,'Practice/feeding preserved after local loss; independent care survives withdrawal; optional REST, not full tie termination.'),
 ('.C02',[R,W],True,'Blocked reentry and distinct later pledge after return; permanent no meeting not established.'),
 ('.C03',[R,W,D],True,'Event identities, periods, terminal undertakings and blocked replay conserved; arbitrary branch reset held.'),
 ('.C04',[R,W],False,'Fictional exit/withdrawal does not prove vendor noncoercion or actual human freedom.'),
 ('.C05',[R,W],False,'Sourcefree LEAVE is not actual human disclosure and free departure.')])
family('encounter_a','NEIGHBOR-A:NEI-A-R005',[
 ('',[R,W],True,'Actual departure and surrender, optional afterlife and continued care; broader independently caused endings and human value held.'),
 ('.C01',[R],True,'Authored LEAVE ends presence; autonomous fatigue/work/arrival endings held.'),
 ('.C02',[R,W],True,'Witnessed feeding/practice, optional memory/rehearsal/end; no fabricated child memory or fulfillment.'),
 ('.C03',[R,W],True,'Tested local departure/withdrawal not gated on revelation; platform retention not adjudicated.'),
 ('.C04',[R],False,'Lawful null is not actual human value of single/repeated encounters.')])
family('ending_b','NEIGHBOR-B:NB-R140',[
 ('',[R,W],True,'Local access ends without deleting practice; new undertaking distinct, permanent cessation held.'),
 ('.C1',[R,W],True,'Practice/material history survive scoped route ending; optional private afterlife, not all ties.'),
 ('.C2',[W,D],True,'Actual later return/new pledge preserves prior periods; old blocked replay conserved.'),
 ('.C3',[R],True,'Local reentry stays blocked despite private reconstitution; permanent all-channel ending unproved.')])
family('encounter_b','NEIGHBOR-B:NB-R009',[
 ('',[R,W],True,'Departure/withdrawal not forced progress; autonomous obligations and human value held.'),
 ('.C1',[R],True,'LEAVE ends present encounter; fatigue/autonomous meeting ending not tested.'),
 ('.C2',[R,W],True,'Departure, surviving correspondence and independent life/new pledge; general lingering/missed contact held.'),
 ('.C3',[R,W],True,'Tested local departure/withdrawal not gated on revelation; no platform-retention claim.'),
 ('.C4',[R],False,'Private formation null not actual human value of conversation.'),
 ('.C5',[R,W],False,'Bounded continuing life not proof of human value over varied temporal scales.')])
family('third_party','NEIGHBOR-A:NEI-A-R057',[
 ('',[R,D,M],True,'Independent site roster, ownership/grant and dated authority not unified intimacy; third-party interpretation/consent held.'),
 ('.C01',[R,'notice'],False,'Received farewell/withdrawal not independent third-party report or relation-of-relations attribution.'),
 ('.C02',[R,D],False,'Different permitted routes not differentiated social identity across Others.'),
 ('.C03',[R,M],True,'Other admissions/title conserved; visitor action does not decide actor uptake; broad consent/property held.'),
 ('.C04',[R,D],True,'Dated institution blocks locally granted repair; private afterlife does not restore access; general obligations held.'),
 ('.C05',[R,D],False,'Material/entry control is not topic authority or actual independent response across institutions.')])
family('cessation_a','CO-A:CO-A-R10',[('.C05',[L],False,'Distinct bodily variables and gates source-inspected, not actual organized-life cessation.')])
family('cessation_b','CO-B:B-CO-R010',[('.01d',[L],False,'Living-body regulation not actual irreversible death; no universal absence inference.')])
for _,_,_,_,parts,_ in REL:
 for i,_,_ in parts:require(i in h,'A26_ACTUAL_PIN:'+i);pins[i]=h[i]
for i in EXIST.values():require(i in h,'A26_EXISTING_PIN:'+i);pins[i]=h[i]
residuals=[('material_title_custody',groups['transfer_a']+groups['transfer_b'],'Actual differentiated gift/sale, loan/entrust/reclaim, rights conflict and successful unauthorized taking with custody/title, independent cost and receipt. Denied permission is not physical impossibility.'),('plural_routes_and_third_party',groups['routes']+groups['third_party'],'Separate lawful same-target grounds, third-party dependency and independent controllers, severance/restoration only by authorized owner, actual outcome and receipt. No implied entitlement.'),('irreversible_ending',groups['ending_a']+groups['encounter_a']+groups['ending_b']+groups['encounter_b'],'Autonomous materially caused endings, permanent loss, independent survivor life/obligations, actual human control/noncoercion and lawful null. No historical deletion or forced closure.'),('organized_life_cessation',groups['cessation_a']+groups['cessation_b'],'Actual materially qualified irreversible cessation distinct from impairment/depletion, no fictive postcessation acts, independent surviving histories and material consequences.')]
(B/'rights_endings_spec_pins.json').write_text(json.dumps({'base_manifest':BASE,'cases':cases,'all_expected_versions':pins,'residuals':residuals},indent=2,ensure_ascii=False)+'\n')
print('cases',len(cases),'pins',len(pins),'parents',sum(c.execute('select kind from org_object where id=?',(i,)).fetchone()[0]=='source_requirement' for i,*_ in cases),'partial',sum(x[3] for x in cases))
