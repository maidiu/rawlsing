"""Actual retained Study: resolved predictions, independently missing conceptual joint."""
import json
import pytest
from B08_ECONOMY_FIXTURE import issue_followup
from B125_SEMANTIC_ORIGINATION import digest
from B126_SEMANTIC_CONTINUATION import step,pursue
from B132_RESEARCH_PORTFOLIO import family,index
from rawlsing_next.pre553_empirical_objects import canonical_json as state
from test_B137_NOMINAL_SCIENTIFIC_CIRCUIT import fixture,SOURCE,ROLES
from test_B126_SEMANTIC_CONTINUATION import packet


@pytest.mark.parametrize('archived',[False,True])
def test_conceptual_audit_has_independent_acquisition_path(tmp_path,archived):
    e,s=fixture(tmp_path/'audit','audit',SOURCE,'source',False)
    name='livelihood organization'
    calls=[];prompts=[]
    def first(raw):
        x=json.loads(raw);prompts.append(x)
        g=next(v for v in x['configurations'] if set(v['scope'])=={'X','Y','P'})
        definition=dict(name=name,meaning='Provisional grouping of livelihood positions',
            axes=['X'],classes=[dict(name='combined',cells=[[state(v)] for v in SOURCE['X'][:2]]),
                dict(name='separate',cells=[[state(SOURCE['X'][2])]])],
            audit_targets=['Y','P'],audit_contexts=[])
        def rival(label,lo,hi):
            return dict(name=label,account='Distinct recognition conjecture '+label,
                grounds=[g['id']],unmeasured=['institutional control not observed'],
                claims=[dict(event=dict(axes=['W'],cells=[[state(SOURCE['W'][0])]]),
                    given=dict(concept=name,states=['combined']),lo=lo,hi=hi,min_n=1)])
        return json.dumps(dict(reason='Compare recognition and audit the livelihood grouping',
            concepts=[definition],rivals=[rival('equal','1/2','1/2'),rival('dominant','3/4','1')]))
    opts=dict(scan_budget=0,bridge_budget=0,higher_budget=64,max_joint_order=3,max_signals=32,timeout_ms=20000)
    a=step(s,first,**opts)
    old=family(a['active']);d=a['proposal']['concepts'][0]
    assert a['assessment']['grade']=='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY'
    assert a['assessment']['request'] is None
    assert a['assessment']['conceptual_request'] is None
    assert a['assessment']['conceptual_diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
    prior=(a,)
    if archived:
        def replace(raw):
            x=json.loads(raw);g=next(v for v in x['configurations'] if v['kind']=='RETESTED_RIVAL_FAMILY')
            axis=g['scope'][0]
            return json.dumps(packet(g,axis,x['roles'][axis]['states']))
        b=step(s,replace,history=prior,**opts)
        assert family(b['active'])!=old
        prior=(a,b)
    def none(raw):
        prompts.append(json.loads(raw))
        return json.dumps(dict(reason='Continue previous diagnostic',rivals=[]))
    def issuer(q):
        calls.append(q);return issue_followup(e,targets=q)[0]
    result=pursue(s,none,history=prior,rounds=2,authorized_offers=(ROLES,),issuer=issuer,jobs=1,**opts)
    c,z=result['history'][-2:]
    assert c['inquiry_selection']['kind']==('CONCEPT_REOPENED' if archived else 'CONCEPT_ACTIVE')
    assert c['inquiry_selection']['request']==list(ROLES)
    assert c['inquiry_selection']['definition_digest']==digest(d)
    assert result['actions'][0]['conceptual_diagnostic']==dict(concept=name,definition_digest=digest(d))
    assert calls==[ROLES] and s.calls==1 and result['remaining_jobs']==0
    row=index(result['history'])[old]
    assert row['last']['id']==z['id'] and row['assessment']['request'] is None
    audit=row['assessment']['conceptual_diagnostics'][0]
    assert audit['fracture_count']>0 and audit['unresolved_pair_count']==0
    assert row['assessment']['conceptual_request'] is None
    assert [r['status'] for r in row['assessment']['rivals']]==['PREDICTION_SURVIVES','PREDICTION_CONTRADICTED']
    assert name not in s.meanings
    if not archived:
        # Same live Study and actual history: frozen consumer must receive
        # current concepts and recompute the now-measured diagnostic.
        from B135_FROZEN_RESEARCH import reopen
        from B147_FROZEN_CONCEPTS import recompile
        from B125_SEMANTIC_ORIGINATION import read_cut
        cut=read_cut(s)
        origin,frozen=reopen(s,result['history'],expected_cut=cut['cut'])
        assert frozen['concepts']==a['proposal']['concepts']
        assert frozen['concept_uses']==a['proposal']['concept_uses']
        assert frozen['reason']==a['proposal']['reason']
        assert origin['conceptual_diagnostics'][0]['fracture_count']>0
        assert origin['conceptual_diagnostics'][0]['receipt']==digest(s._scientific_panel(ROLES)[0])
        assert recompile(frozen,cut['domains'],origin['signals'])==frozen
        assert s.calls==1
    e['path'].unlink()
    assert s._scientific_panel(ROLES)[1]
