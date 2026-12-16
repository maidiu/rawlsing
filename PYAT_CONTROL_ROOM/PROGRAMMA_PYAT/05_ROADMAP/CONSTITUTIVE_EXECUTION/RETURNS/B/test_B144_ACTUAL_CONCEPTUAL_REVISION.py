"""Actual retained concept origination, empirical fracture, and revision."""
from itertools import product
from B08_ECONOMY_FIXTURE import issue_followup
from B125_SEMANTIC_ORIGINATION import digest
from B126_SEMANTIC_CONTINUATION import pursue
from rawlsing_next.pre553_empirical_objects import canonical_json as state
from test_B137_NOMINAL_SCIENTIFIC_CIRCUIT import fixture,SOURCE,ROLES,adapter


def test_actual_conceptual_fracture_and_reconstruction(tmp_path):
    e,s=fixture(tmp_path/'concept','concept',SOURCE,'source',False)
    prompts=[];bank=[];calls=[]
    cells=[(x,w,y,[state(SOURCE['X'][x]),state(SOURCE['Y'][y]),state(SOURCE['W'][w])])
        for x,w,y in product(range(3),range(2),range(3))]
    name='livelihood-obligation organization'
    def construct(signal,refined):
        classes=([dict(name=str(i),cells=[c for x,w,y,c in cells if (x+y)%3==i])
                    for i in range(3)] if refined else
                 [dict(name='aligned',cells=[c for x,w,y,c in cells if x==y]),
                  dict(name='unaligned',cells=[c for x,w,y,c in cells if x!=y])])
        definition=dict(name=name,meaning='Provisional combination of livelihood, obligation and recognition',
            axes=['X','Y','W'],classes=classes,audit_targets=['P'],audit_contexts=[])
        def rival(label,lo,hi):
            return dict(name=label,account='Distinct material-organizational conjecture '+label,
                grounds=[signal['id']],unmeasured=['actual institutional control not observed'],
                claims=[dict(event=dict(axes=['P'],cells=[[state(SOURCE['P'][0])]]),
                    given=dict(concept=name,states=['0' if refined else 'aligned']),
                    lo=lo,hi=hi,min_n=1)])
        rs=[rival('complementary organization','1','1'),rival('countervailing organization','0','0')] if refined else [
            rival('distributed organization','1/3','1/3'),rival('concentrated organization','2/3','1')]
        return dict(reason='Distinguish the composition of property-use commitments',concepts=[definition],rivals=rs)
    def model(x):
        prompts.append(x)
        assert x['conceptual_construction_contract']['optional_packet_key']=='concepts'
        if not x['previous_rivals']:
            g=next(v for v in x['configurations'] if set(v['scope'])=={'X','Y','P'})
            return construct(g,False)
        g=next(v for v in x['configurations'] if v.get('conceptual_diagnostics'))
        audit=g['conceptual_diagnostics'][0]
        assert audit['fracture_count']>0 and audit['unresolved_pair_count']==0
        assert audit['status']=='OBSERVED_DESCRIPTIVE_CONCEPT_REFINEMENT_NOT_SEMANTIC_AUTHORITY'
        assert audit['cases']==36 and len(audit['suggested_refinement'])>2
        return construct(g,True)
    def issuer(axes):
        calls.append(axes)
        return issue_followup(e,targets=axes)[0]
    result=pursue(s,adapter(model,bank,'conceptual-origination'),rounds=2,
        scan_budget=0,bridge_budget=0,higher_budget=64,max_joint_order=3,max_signals=32,
        authorized_offers=(ROLES,),issuer=issuer,jobs=1,cell_budget=8192,timeout_ms=20000)
    a,b=result['history']
    assert a['assessment']['grade']=='COMPATIBLE_FINITE_LAW_NOT_OBSERVATION'
    assert a['proposal']['conceptual_diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
    assert b['retrospective']['grade']=='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY'
    assert [r['status'] for r in b['retrospective']['rivals']]==['PREDICTION_SURVIVES','PREDICTION_CONTRADICTED']
    assert b['proposal']['conceptual_diagnostics'][0]['fracture_count']==0
    assert b['proposal']['conceptual_diagnostics'][0]['excess_brier']=='0'
    assert [r['status'] for r in b['assessment']['rivals']]==['PREDICTION_SURVIVES','PREDICTION_CONTRADICTED']
    assert b['operational_revision'] and len(prompts)==2 and calls==[ROLES] and s.calls==1
    assert all(r['model_receipt']['status']=='CANDIDATE_TEXT_RETURNED_NOT_EMPIRICAL_WARRANT' for r in (a,b))
    assert name not in s.meanings
    assert a['proposal']['concept_uses'][0]['claims'][0]['claim']==digest(a['active'][0]['claims'][0])
    e['path'].unlink()
    assert s._scientific_panel(ROLES)[1]
