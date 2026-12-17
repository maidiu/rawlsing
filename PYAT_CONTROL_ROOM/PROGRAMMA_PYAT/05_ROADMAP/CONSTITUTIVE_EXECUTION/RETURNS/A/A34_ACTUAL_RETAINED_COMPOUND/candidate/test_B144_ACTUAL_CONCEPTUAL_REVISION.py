"""Actual retained concept origination, empirical fracture, and revision."""
from itertools import product
from B08_ECONOMY_FIXTURE import issue_followup
from B125_SEMANTIC_ORIGINATION import digest
from B126_SEMANTIC_CONTINUATION import pursue
from rawlsing_next.pre553_empirical_objects import canonical_json as state
from test_B137_NOMINAL_SCIENTIFIC_CIRCUIT import fixture,SOURCE,TARGET,ROLES,adapter
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,Request
from B141_PARTIAL_CONTEXT_TRANSFER import begin,target_pin
from B129_SEMANTIC_TRANSPORT import compare


def test_actual_conceptual_fracture_and_reconstruction(tmp_path):
    e,s=fixture(tmp_path/'concept','concept',SOURCE,'source',False)
    prompts=[];bank=[];calls=[]
    cells=[(x,w,y,[state(SOURCE['X'][x]),state(SOURCE['Y'][y]),state(SOURCE['W'][w])])
        for x,w,y in product(range(3),range(2),range(3))]
    name='livelihood-obligation organization'
    def construct(signal,refined,counter=False):
        classes=([dict(name=str(i),cells=[c for x,w,y,c in cells if ((x-y) if counter else (x+y))%3==i])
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
    # B145: preserve the new named concept on a distinct incomplete basis,
    # obtain the destination's own joint, then revise against training and
    # a separately read validation basis without showing validation to model.
    et,t=fixture(tmp_path/'target','target',TARGET,'training',False)
    ev,v=fixture(tmp_path/'valid','valid',TARGET,'validation',True)
    source_pin=s._scientific_panel(ROLES)[0]
    spec=tuple((a,a,tuple((state(z),state(y)) for z,y in zip(TARGET[a],SOURCE[a]))) for a in ROLES)
    def correspondence(pin):
        return Correspondence(source_pin,pin,spec,'generated explicit conceptual correspondence')
    history=tuple(result['history'])
    root=begin(s,ROLES,history,t,correspondence(target_pin(t)),roles=ROLES,authorized_offers=(ROLES,),
        timeout_ms=20000)
    assert root['proposal']['concept_transfer']['dispositions'][0]['status']=='REBOUND_CONJECTURAL_DEFINITION'
    assert root['proposal']['conceptual_diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
    assert root['assessment']['grade']=='COMPATIBLE_FINITE_LAW_NOT_OBSERVATION'
    target_prompts=[];target_bank=[];target_calls=[]
    def decline(x):
        target_prompts.append(x)
        return dict(rivals=[],reason='Retain exact transported concept for local measurement')
    def target_issuer(axes):
        target_calls.append(axes)
        return issue_followup(et,targets=axes)[0]
    continued=pursue(t,adapter(decline,target_bank,'target-concept-retest'),history=(root,),rounds=2,
        scan_budget=0,bridge_budget=0,higher_budget=0,max_signals=4,
        authorized_offers=(ROLES,),issuer=target_issuer,jobs=1,timeout_ms=20000)
    assert target_calls==[ROLES] and t.calls==1
    assert any(d['fracture_count']>0 for x in target_prompts for g in x['configurations']
        for d in g.get('conceptual_diagnostics',[]) if d.get('fracture_count') is not None)
    def request(owner):
        return Request(owner,ROLES,correspondence(owner._scientific_panel(ROLES)[0]))
    revision_prompts=[];revision_bank=[]
    def revise(x):
        revision_prompts.append(x)
        report=x['prior_conceptual_comparisons']
        assert report['source'][0]['fracture_count']==0
        assert len(report['targets'])==1 and report['targets'][0]['diagnostics'][0]['fracture_count']>0
        assert 'validation' not in x
        return construct(x['configurations'][0],True,counter=True)
    cross=compare(s,ROLES,history,(request(t),),roles=ROLES,
        proposer=adapter(revise,revision_bank,'conceptual-context-revision'),
        validation=request(v),continue_on_validation=True)
    revised=cross['comparison']['revision']['conceptual_comparisons']
    assert revised['targets'][0]['diagnostics'][0]['fracture_count']==0
    assert revised['targets'][1]['diagnostics'][0]['fracture_count']>0
    local=cross['history'][0]
    assert local['proposal']['concept_transfer']['dispositions'][0]['status']=='REBOUND_CONJECTURAL_DEFINITION'
    assert local['proposal']['conceptual_diagnostics'][0]['fracture_count']>0
    assert local['proposal']['conceptual_diagnostics'][0]['receipt']==digest(v._scientific_panel(ROLES)[0])
    assert len(revision_prompts)==1 and v.calls==0 and s.calls==1
    assert name not in t.meanings and name not in v.meanings
    for estate in (e,et,ev):estate['path'].unlink()
    assert s._scientific_panel(ROLES)[1]
