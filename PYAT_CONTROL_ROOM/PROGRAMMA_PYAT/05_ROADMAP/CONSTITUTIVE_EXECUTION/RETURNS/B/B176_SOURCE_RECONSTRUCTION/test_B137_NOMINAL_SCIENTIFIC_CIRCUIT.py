"""B137: actual nominal three-state higher-order semantic science and transport.

All records, meanings, correspondences and authority references are generated
test-only premises. Controlled model transport, not live LLM or original survey.
"""
from itertools import product
import json
from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup,_generated_values
from mastra.test_cycle import study
from mastra.inquiry import Reading
from mastra.families import Held
from rawlsing_next.pre553_empirical_objects import canonical_json
from B125_SEMANTIC_ORIGINATION import originate
from B126_SEMANTIC_CONTINUATION import pursue
from B129_SEMANTIC_TRANSPORT import compare
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,Request
from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer,SYSTEM

NAMES=tuple('XWYZPQAB')
ROLES=('X','W','Y','P')
SOURCE=dict(X=('kin','wage','cooperative'),W=('precarious','recognized'),
            Y=('household','workplace','municipal'),Z=('outside','member'),
            P=('family-use','shared-use','public-use'),Q=('reserve','distribute'),
            A=('delegated','central'),B=('question','comply'))
TARGET=dict(X=('family-support','employment','association'),W=('unlicensed','licensed'),
            Y=('domestic','enterprise','civic'),Z=('nonmember','member'),
            P=('private-care','joint-use','common-service'),Q=('keep','share'),
            A=('distributed','centralized'),B=('contest','follow'))
MEANINGS=dict(X='dominant livelihood relation',W='institutional recognition',
              Y='locus of obligation',Z='membership',P='property-use commitment',
              Q='distribution',A='authority relation',B='obedience')

def rows(d,mode):
    out=[]
    for x,w,y in product(range(3),range(2),range(3)):
        # Two competing Latin-square relations have indistinguishable proper
        # faces. Holdout changes only the unrecognized stratum's organization.
        p=(x+y)%3 if mode=='source' else (x-y)%3 if mode=='training' or w else (x+y+1)%3
        indices=(x,w,y,w,p,w,w,w)
        out.extend(tuple(d[a][i] for a,i in zip(NAMES,indices)) for _ in range(2))
    return tuple(out)

def fixture(tmp_path,name,d,mode,full):
    tmp_path.mkdir()
    e=acquire(tmp_path,edition_suffix='-B137-'+name,
              generated_rows=rows(d,mode),generated_domains=d)
    s=study(e)
    s.meanings={a:Reading(MEANINGS[a],(a,),name,
        frozenset([canonical_json(d[a][0])]),'generated local contrast',
        frozenset([canonical_json(d[a][1])])) for a in NAMES}
    s.learn('XWYZ');s.learn('XWPQ')
    s.acquired.append(issue_followup(e,targets=('Y','P'))[0]);s.learn('YP')
    if full:
        s.acquired.append(issue_followup(e,targets=ROLES)[0]);s.learn(ROLES)
    return e,s

def claims(d,law,contexts):
    # The state strings, not numerical order or interval distance, enter the
    # compiler and solver. Index algebra only constructs the test oracle.
    axes=['X','Y','P']
    cells=[[canonical_json(d['X'][x]),canonical_json(d['Y'][y]),
            canonical_json(d['P'][(x+y)%3 if law=='complement' else (x-y)%3])]
           for x,y in product(range(3),repeat=2)]
    return [dict(event=dict(axes=axes,cells=cells),
                 given=dict(axes=['W'],cells=[[canonical_json(d['W'][w])]]),
                 lo='1',hi='1',min_n=1) for w in contexts]

def rivals(g,contexts):
    return dict(reason='Different organization of livelihood and obligations',
        rivals=[dict(name=name,account=account,grounds=[g['id']],
                     unmeasured=['actual institutional allocation not observed'],
                     claims=claims(SOURCE,law,contexts))
            for name,account,law in [
            ('complementary obligations','Livelihood and responsibility loci combine into a complementary commitment pattern','complement'),
            ('countervailing obligations','Responsibility loci countervail livelihood commitments, rather than simply adding them','counter')]])

def adapter(callback,receipts,series):
    def transport(req):
        prefix=SYSTEM+'\nPacket:\n'
        assert req['prompt'].startswith(prefix)
        packet=json.loads(req['prompt'][len(prefix):])
        return dict(text=json.dumps(callback(packet)),model='generated-test',usage={'completion_tokens':1})
    return ModelProposer(transport,model='generated-test',provider='controlled',
        series=series,authorize=lambda d:'TEST_ONLY:'+d['packet_sha256'],
        receipt_sink=receipts.append,max_calls=4,max_prompt_bytes=500000)

def test_actual_nominal_missing_joint_and_contextual_revision(tmp_path):
    e,s=fixture(tmp_path/'source','source',SOURCE,'source',False)
    n=originate(s,budget=0,bridge_budget=0,higher_budget=64,max_joint_order=3)
    g=next(v for v in n['signals'] if set(v['scope'])=={'X','Y','P'})
    assert len(g['observed_faces'])==3
    assert all(sorted(v for _,v in f['cells'] if v)==[4]*9 for f in g['observed_faces'])
    receipts=[];prompts=[];calls=[]
    def initial(x):
        prompts.append(x)
        if x['previous_rivals']:
            return dict(rivals=[],reason='Re-test frozen operational rivals')
        signal=next(v for v in x['configurations'] if set(v['scope'])=={'X','Y','P'})
        assert all(set(x['roles'][a]['states'])=={canonical_json(v) for v in SOURCE[a]}
                   for a in ('X','Y','P'))
        return rivals(signal,(0,1))
    def issuer(axes):
        calls.append(axes);assert axes==ROLES
        return issue_followup(e,targets=axes)[0]
    q=pursue(s,adapter(initial,receipts,'nominal-origin'),rounds=2,
        scan_budget=0,bridge_budget=0,higher_budget=64,max_joint_order=3,max_signals=32,
        authorized_offers=(ROLES,),issuer=issuer,jobs=1,cell_budget=8192,timeout_ms=20000)
    a,b=q['history']
    assert a['assessment']['grade']=='COMPATIBLE_FINITE_LAW_NOT_OBSERVATION'
    assert a['assessment']['rival_comparisons'][0]['relation']=='EXCLUSIVE_SURVIVAL_ALTERNATIVES'
    assert a['assessment']['request']==list(ROLES)
    assert b['assessment']['grade']=='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY'
    assert b['assessment']['rival_comparisons'][0]['states']==[[2,1]]
    assert b['assessment']['observed_n']==36 and calls==[ROLES] and s.calls==1
    assert q['remaining_jobs']==0 and a['model_receipt']['status']=='CANDIDATE_TEXT_RETURNED_NOT_EMPIRICAL_WARRANT'
    # Distinct retained bases and explicit non-identity state correspondences.
    et,t=fixture(tmp_path/'training','training',TARGET,'training',False)
    ev,v=fixture(tmp_path/'validation','validation',TARGET,'validation',True)
    left=s._scientific_panel(ROLES)[0]
    def request(st):
        right=st._scientific_panel(ROLES)[0]
        spec=tuple((a,a,tuple((canonical_json(z),canonical_json(y))
                    for z,y in zip(TARGET[a],SOURCE[a]))) for a in ROLES)
        return Request(st,ROLES,Correspondence(left,right,spec,'generated local nominal correspondence premise'))
    # B141: transport into the incomplete training Study before its full
    # joint exists. The local compatible-law engine nominates the acquisition;
    # source counts are kept only as explicitly foreign provenance.
    from B141_PARTIAL_CONTEXT_TRANSFER import begin,target_pin
    spec=tuple((a,a,tuple((canonical_json(z),canonical_json(y))
                for z,y in zip(TARGET[a],SOURCE[a]))) for a in ROLES)
    partial=Correspondence(left,target_pin(t),spec,'generated local nominal correspondence premise')
    local_root=begin(s,ROLES,tuple(q['history']),t,partial,roles=ROLES,
        authorized_offers=(ROLES,),timeout_ms=20000)
    assert local_root['assessment']['grade']=='COMPATIBLE_FINITE_LAW_NOT_OBSERVATION'
    assert 'observed_n' not in local_root['assessment']
    assert local_root['assessment']['request']==list(ROLES)
    assert local_root['contextual_transfer']['source_assessment']['observed_n']==36
    assert t.calls==0 and s.calls==1
    local_acquisitions=[]
    def issue_training(axes):
        local_acquisitions.append(axes);assert axes==ROLES
        return issue_followup(et,targets=axes)[0]
    def keep_transported(raw):
        assert json.loads(raw)['previous_rivals']==local_root['active']
        return json.dumps(dict(rivals=[],reason='Retest transported rival accounts locally'))
    tested=pursue(t,keep_transported,history=(local_root,),rounds=2,scan_budget=0,
        bridge_budget=0,higher_budget=0,max_signals=1,authorized_offers=(ROLES,),
        issuer=issue_training,jobs=1,timeout_ms=20000)
    assert local_acquisitions==[ROLES] and t.calls==1 and tested['remaining_jobs']==0
    assert tested['history'][-1]['assessment']['grade']=='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY'
    assert [r['status'] for r in tested['history'][-1]['assessment']['rivals']]==[
        'PREDICTION_CONTRADICTED','PREDICTION_SURVIVES']
    assert tested['history'][-1]['assessment']['observed_n']==36
    train,valid=request(t),request(v)
    revision_prompts=[];rev_receipts=[]
    def revise(x):
        revision_prompts.append(x)
        assert 'validation' not in x
        c=x['configurations'][0]
        assert [r['disposition'] for r in c['dispositions']]==[
            'OBSERVED_TRANSPORT_FAILURE','OBSERVED_CONTEXTUAL_REVERSAL']
        # Recognition-conditioned rival consequences, frozen before separate
        # validation read. The unrecognized stratum is not assumed invariant.
        return rivals(c,(1,))
    continued=compare(s,ROLES,tuple(q['history']),(train,),roles=ROLES,
        proposer=adapter(revise,rev_receipts,'nominal-revision'),validation=valid,continue_on_validation=True)
    out=continued['comparison'];rev=out['revision']
    assert rev['changed_operation'] and len(revision_prompts)==1
    assert [r['status'] for r in rev['revision_frames'][0]['rivals']]==[
        'PREDICTION_CONTRADICTED','PREDICTION_SURVIVES']
    assert [r['status'] for r in rev['validation']['rivals']]==[
        'PREDICTION_CONTRADICTED','PREDICTION_SURVIVES']
    assert all(r['claims'][0]['denominator']==18 for r in rev['validation']['rivals'])
    assert rev['validation']['observed_n']==36 and rev['model_receipt']['status']=='CANDIDATE_TEXT_RETURNED_NOT_EMPIRICAL_WARRANT'
    # B140: the revised accounts become operative LOCAL conjectures, not a
    # report copied into a foreign Study. Continue on the distinct validation
    # basis with its exact nonidentity state vocabulary.
    from B125_SEMANTIC_ORIGINATION import read_cut,digest
    from B126_SEMANTIC_CONTINUATION import step
    root,=continued['history']
    assert root['parent'] is None and root['cut']==read_cut(v)['cut']
    assert root['basis']==digest(read_cut(v)['basis']) and root['basis']!=b['basis']
    assert root['contextual_transfer']['comparison']==out['id']
    assert root['contextual_transfer']['source_history']==b['id']
    assert root['model_receipt'] is None and root['contextual_transfer']['source_model_receipt']==rev['model_receipt']
    assert [r['status'] for r in root['assessment']['rivals']]==['PREDICTION_CONTRADICTED','PREDICTION_SURVIVES']
    assert root['active'][0]['id']!=rev['proposal']['rivals'][0]['id']
    assert all(r['claims'][0]['given']['cells']==[[canonical_json(TARGET['W'][1])]] for r in root['active'])
    local_prompts=[];local_bank=[]
    def local_revise(x):
        local_prompts.append(x);g=x['configurations'][0]
        assert g['kind']=='RETESTED_RIVAL_FAMILY'
        assert x['previous_rivals']==root['active']
        assert set(x['roles']['P']['states'])=={canonical_json(z) for z in TARGET['P']}
        rs=[]
        for name,account,formula in (
            ('unrecognized alternative organization','A different unrecognized property-use organization',lambda i,j:(i+j+1)%3),
            ('unrecognized countervailing organization','Countervailing organization also in the unrecognized stratum',lambda i,j:(i-j)%3)):
            cells=[[canonical_json(TARGET['X'][i]),canonical_json(TARGET['Y'][j]),
                    canonical_json(TARGET['P'][formula(i,j)])] for i,j in product(range(3),repeat=2)]
            rs.append(dict(name=name,account=account,grounds=[g['id']],unmeasured=['institutional mechanism not observed'],
                claims=[dict(event=dict(axes=['X','Y','P'],cells=cells),
                    given=dict(axes=['W'],cells=[[canonical_json(TARGET['W'][0])]]),lo='1',hi='1',min_n=1)]))
        return dict(rivals=rs,reason='Explore locally observed alternative recognition context')
    local=step(v,adapter(local_revise,local_bank,'target-local-revision'),history=(root,),
        scan_budget=0,bridge_budget=0,higher_budget=0,max_signals=1)
    assert len(local_prompts)==1 and local['parent']==root['id'] and local['operational_revision']
    assert [r['status'] for r in local['assessment']['rivals']]==['PREDICTION_SURVIVES','PREDICTION_CONTRADICTED']
    assert all(r['claims'][0]['denominator']==18 for r in local['assessment']['rivals'])
    assert local['model_receipt']==local_bank[-1]
    unconditioned=compare(s,ROLES,tuple(q['history']),(valid,),roles=ROLES)
    assert [r['status'] for r in unconditioned['comparisons'][0]['target']['rivals']]==[
        'PREDICTION_CONTRADICTED','PREDICTION_CONTRADICTED']
    assert t.calls==1 and v.calls==0 and s.calls==1
    corrupt=replace(train,correspondence=replace(train.correspondence,
        roles=tuple((a,b,p[:-1]) if a=='P' else (a,b,p)
                    for a,b,p in train.correspondence.roles)))
    with pytest.raises(ValueError,match='bijective'):
        compare(s,ROLES,tuple(q['history']),(corrupt,),roles=ROLES)
    for estate in (e,et,ev):estate['path'].unlink()
    assert s._scientific_panel(ROLES)[1]

def test_generated_nominal_input_grammar():
    v,d=_generated_values(NAMES,False,rows(SOURCE,'source'),SOURCE)
    assert len(v)==36 and d==SOURCE and all(x[-1]=='A' for x in v)
    with pytest.raises(ValueError,match='realize'):
        _generated_values(NAMES,False,rows(SOURCE,'source')[:-4],{**SOURCE,'P':('family-use','shared-use')})
    with pytest.raises(ValueError,match='nominal physical domains'):
        _generated_values(NAMES,False,rows(SOURCE,'source'),{**SOURCE,'P':('family-use','family-use')})
