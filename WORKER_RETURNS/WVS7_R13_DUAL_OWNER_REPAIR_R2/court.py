#!/usr/bin/env python3
"""Source-static original-shaped constructor court. No respondent bytes.
Test-only adjudication refs are never exported as a native configuration.
"""
import copy, hashlib, json, sys, time
from pathlib import Path
import family_repair as r
rt=Path(sys.argv[1]);kit=Path(sys.argv[2]);r.runtime(rt)
from rawlsing_next.pre553_empirical_authority import Pre553AuthorityError
from rawlsing_next.pre553_r157_projection_adapter import SourceConfig
from rawlsing_next.pre553_source_mapping_metadata import canonical_sha256,verify_effective_od_local_binding
from rawlsing_next.pre553_authority_maintenance import AuthorityMaintenanceExecutor
f=r.read_inputs(kit);req,ex,cands,old,parent=r.make_proposal(f)
res={'scope':'NONRESPONDENT_CONSTRUCTOR_ONLY__NO_NATIVE_GRANT','tests':{}}
def check(label,fn,expected=None):
    t=time.perf_counter()
    try: out=fn()
    except Exception as e:
        if expected is None or expected not in str(e):raise
        res['tests'][label]={'result':'REFUSED_EXPECTED','reason':str(e),'seconds':time.perf_counter()-t};print(label,res['tests'][label],flush=True);return
    if expected is not None: raise RuntimeError('unexpected pass '+label)
    res['tests'][label]={'result':'PASS','seconds':time.perf_counter()-t};print(label,res['tests'][label],flush=True);return out
check('old exact configuration projection',lambda:r.project_court(old),'positive authority required; exact snapshot state is DEFER')
def ref(tag):return {'kind':'TEST_ONLY','object_id':'urn:test:family-repair:'+tag,'content_hash':hashlib.sha256(('TEST_ONLY:'+tag).encode()).hexdigest()}
refs={k:ref(k) for k in ('adjudicator_ref','adjudication_authority_ref','findings_ref','seal_attestation_ref')}
doc,par,checkpoint,byfam=check('incumbent maintenance seal and OD recompilation TEST ONLY',lambda:r.compile_successor(f,req,ex,cands,old,parent,refs,test_only=True))
p=check('corrected actual projection constructor',lambda:r.project_court(doc));r.need(len(p.slot_owner_sets)==42,'42 owner sets');r.need(len(p.response_slots)==379 and len(p.coordinate_slots)==259 and len(p.weight_slots)==0,'shape drift')
res['projection_counts']={'dual':len(p.slot_owner_sets),'response':len(p.response_slots),'coordinate':len(p.coordinate_slots),'weight':len(p.weight_slots),'routing':len(p.routing),'synthetic_rows':len(p.respondents)}
check('maintenance checkpoint roundtrip',lambda:AuthorityMaintenanceExecutor.from_checkpoint(checkpoint))
# Exact same family checks in incumbent projection constructor.
x=copy.deepcopy(doc);x['slot_owner_sets'][0]['owners'][0]['authority_refs']=[byfam['EmpiricalCoordinateFact@1.0.0']]
check('reciprocal family substitution',lambda:r.project_court(x),'object family not named by exact authority')
x=copy.deepcopy(doc);x['slot_owner_sets'][0]['owners'][0]['authority_refs']=old['slot_owner_sets'][0]['owners'][0]['authority_refs']
check('stale DEFER rebound',lambda:r.project_court(x),'positive authority required; exact snapshot state is DEFER')
x=copy.deepcopy(doc);x['authority']['required_refs'].remove(byfam['RespondentEvent@1.0.0'])
check('omitted required owner ref',lambda:r.project_court(x),'physical-slot owner authority must be explicitly required')
x=copy.deepcopy(doc);x['slot_owner_sets'].pop(0)
check('silent loss of explicit dual owner',lambda:r.project_court(x),'implicit/unapproved second physical-slot owner')
a=json.loads(f['inherited-S5/inputs/effective_od.json'])
check('unreceived old parent cannot validate corrected successor',lambda:verify_effective_od_local_binding(doc,a,expected_extraction_sha256=canonical_sha256(a),expected_config_sha256=canonical_sha256(doc),expected_source_sha256=r.SRC,parent_document=parent,expected_parent_sha256=canonical_sha256(parent)),'UNAUTHORIZED_AUTHORITY_OR_INCIDENCE_CHANGE')
# Guard checks actual present parent; receipt-derived parent new config passed above.
res['conserved_sections']=[k for k in old if old[k]==doc[k]]
res['old_states']={x['authority_id']:x['decision_state'] for x in old['authority']['snapshots']}
res['preserved_old_snapshots']=doc['authority']['snapshots'][:len(old['authority']['snapshots'])]==old['authority']['snapshots'];res['no_native_output']=True
print(json.dumps(res,indent=2));Path(sys.argv[3]).write_text(json.dumps(res,indent=2)+'\n')
