from copy import deepcopy
from itertools import product
import pytest
from B125_SEMANTIC_ORIGINATION import compile_rivals,digest,_event
from B145_CONCEPTUAL_TRANSPORT import rebind,source_packet,aligned_diagnostics
from mastra.families import Held

D={'X':('kin','wage','coop'),'A':('low','high'),'Y':('private','shared','public'),'W':('recognized','unrecognized')}
L={'Z':('k','w','c'),'B':('l','h'),'P':('i','s','p'),'Q':('r','u')}
AX={'X':'Z','A':'B','Y':'P','W':'Q'}
ST={a:dict(zip(D[a],L[b])) for a,b in AX.items()}
G=dict(id='local',scope=list(L))

def source():
    d=dict(name='control',meaning='Provisional access configuration',axes=['X','A'],
        classes=[dict(name='low',where=[{'A':['low']}]),dict(name='high',where=[{'A':['high']}])],
        audit_targets=['Y'],audit_contexts=['W'])
    def r(name,value):
        return dict(name=name,account='Distinct account '+name,grounds=['s'],unmeasured=['material relation not observed'],claims=[
            dict(event=dict(axes=['Y'],cells=[[value]]),given=dict(concept='control',states=['low']),lo='1/3',hi='1',min_n=1),
            dict(event=dict(concept='control',states=['high']),given=dict(axes=[],cells=[[]]),lo='1/2',hi='1/2',min_n=1)])
    return compile_rivals(dict(reason='Different consequences',concepts=[d],rivals=[r('one','private'),r('two','public')]),D,[dict(id='s',scope=list(D))])

def inputs(p=None,local=None,axes=None,states=None):
    p=source() if p is None else p;local=L if local is None else local
    axes=AX if axes is None else axes;states=ST if states is None else states
    def event(e):
        return _event(dict(axes=[axes[a] for a in e['axes']],cells=[[states[a][s] for a,s in zip(e['axes'],r)] for r in e['cells']]),local,empty=True)
    raw=[dict(name=r['name'],account=r['account'],grounds=['local'],unmeasured=r['unmeasured'],
        claims=[dict(c,event=event(c['event']),given=event(c['given'])) for c in r['claims']]) for r in p['rivals']]
    compiled=compile_rivals(dict(rivals=raw,reason=p['reason']),local,[G])
    return p,raw,compiled,D,local,axes,states,G


def test_nonidentity_concept_and_claim_rebinding():
    p,raw,c,*args=inputs();out=rebind(p,raw,c,*args)
    assert out['rivals']==c['rivals'] and out['concepts'][0]['axes']==['B','Z']
    assert out['concepts'][0]['audit_targets']==['P'] and out['concepts'][0]['audit_contexts']==['Q']
    low=next(r['cells'] for r in out['concepts'][0]['classes'] if r['name']=='low')
    assert low==[['l','c'],['l','k'],['l','w']]
    assert out['concept_transfer']['dispositions'][0]['status']=='REBOUND_CONJECTURAL_DEFINITION'
    for rival,uses in zip(out['rivals'],out['concept_uses']):
        assert uses['rival_id']==rival['id']
        assert {v['claim'] for v in uses['claims']}=={digest(c) for c in rival['claims']}
    assert 'conceptual_diagnostics' not in out
    assert source_packet([dict(proposal=p),dict(proposal=dict(rivals=[]))],p['rivals'],'continue')['concepts']==p['concepts']


@pytest.mark.parametrize('mode',['missing','collision'])
def test_unmapped_diagnostic_or_role_collision_keeps_expanded_claims(mode):
    p=source();local=dict(L);axes=dict(AX);states=dict(ST)
    if mode=='missing':axes.pop('W');states.pop('W')
    else:local['control']=('a','b')
    p,raw,c,*args=inputs(p,local,axes,states)
    out=rebind(p,raw,c,*args)
    assert out['rivals']==c['rivals'] and 'concepts' not in out
    assert out['concept_transfer']['dispositions'][0]['status']==('HELD_UNMAPPED_CONCEPT_ROLES' if mode=='missing' else 'HELD_TARGET_ROLE_NAME_COLLISION')


@pytest.mark.parametrize('bad',['rival','claim','definition','mismatch','unused','duplicate'])
def test_changed_source_reference_is_not_transported(bad):
    p,raw,c,*args=inputs();p=deepcopy(p)
    if bad=='rival':p['concept_uses'][0]['rival_id']='foreign'
    elif bad=='claim':p['concept_uses'][0]['claims'][0]['claim']='foreign'
    elif bad=='definition':p['concepts'][0]['classes'][0]['cells'].pop()
    elif bad=='mismatch':
        ref=p['concept_uses'][0]['claims'][0]
        v=ref['event'] or ref['given'];v['states']=['low' if v['states']==['high'] else 'high']
    elif bad=='unused':p['concepts'].append(dict(deepcopy(p['concepts'][0]),name='unused'))
    else:p['concept_uses'].append(deepcopy(p['concept_uses'][0]))
    with pytest.raises((Held,ValueError)):rebind(p,raw,c,*args)


def test_foreign_diagnostic_not_imported_and_aligned_frames_resist_differently():
    p,raw,c,*args=inputs();p['conceptual_diagnostics']=[dict(status='foreign result')]
    out=rebind(p,raw,c,*args);assert 'conceptual_diagnostics' not in out
    roles=('A','X','Y','W')
    a={(a,x,D['Y'][i],w):2 for i,a in enumerate(D['A']) for x,w in product(D['X'],D['W'])}
    b={(a,x,D['Y'][j],w):2 for a,w in product(D['A'],D['W']) for j,x in enumerate(D['X'])}
    q=aligned_diagnostics(p['concepts'],D,roles,a,('source',))[0]
    r=aligned_diagnostics(p['concepts'],D,roles,b,('destination',))[0]
    assert q['fracture_count']==0 and r['fracture_count']>0 and q['receipt']!=r['receipt']
    assert aligned_diagnostics(p['concepts'],D,roles[:-1],{},('partial',))[0]['status']=='HELD_UNMAPPED_CONCEPT_ROLES'


def test_legacy_transport_no_concept_metadata_changes():
    p,raw,c,*args=inputs();p.pop('concepts');p.pop('concept_uses')
    assert rebind(p,raw,c,*args) is c


def test_mixed_mapped_and_held_definitions_preserve_exact_operational_rivals():
    p=source();d=deepcopy(p['concepts'][0]);d['name']='second';d['audit_contexts']=[]
    raw=[]
    for r in p['rivals']:
        claims=[]
        for c in r['claims']:
            m=dict(c)
            if c['event']['axes']==['A','X']:
                m['event']=dict(concept='second',states=['high'])
            else:m['given']=dict(concept='control',states=['low'])
            claims.append(m)
        raw.append({k:r[k] for k in ('name','account','grounds','unmeasured')}|dict(claims=claims))
    p=compile_rivals(dict(reason=p['reason'],rivals=raw,concepts=[p['concepts'][0],d]),D,[dict(id='s',scope=list(D))])
    axes=dict(AX);axes.pop('W');states=dict(ST);states.pop('W')
    p,raw,c,*args=inputs(p,L,axes,states);out=rebind(p,raw,c,*args)
    assert out['rivals']==c['rivals'] and [d['name'] for d in out['concepts']]==['second']
    assert [r['status'] for r in out['concept_transfer']['dispositions']]==['HELD_UNMAPPED_CONCEPT_ROLES','REBOUND_CONJECTURAL_DEFINITION']


def test_missing_translated_rival_refused():
    p,raw,c,*args=inputs();raw.pop()
    with pytest.raises(Held,match='coverage'):rebind(p,raw,c,*args)
