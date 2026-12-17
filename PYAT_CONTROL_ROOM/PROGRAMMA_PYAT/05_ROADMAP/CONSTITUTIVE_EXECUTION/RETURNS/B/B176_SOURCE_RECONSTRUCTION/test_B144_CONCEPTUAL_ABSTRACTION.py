from copy import deepcopy
from itertools import product
import pytest
from B125_SEMANTIC_ORIGINATION import compile_rivals,digest
from B144_CONCEPTUAL_ABSTRACTION import normalize,evaluate,diagnose,annotate,prior_definitions
from mastra.families import Held

D={'X':('kin','wage','coop'),'A':('low','high'),'Y':('private','shared','public'),'W':('recognized','unrecognized')}
G=[dict(id='g',scope=['X','Y','A'])]

def concept():
    return dict(name='reproductive control',meaning='Provisional livelihood and control configuration',
        axes=['X','A'],classes=[dict(name='restricted',where=[{'X':['kin']},{'A':['low']}]),
            dict(name='expanded',where=[{'X':['wage','coop'],'A':['high']}])],
        audit_targets=['Y'],audit_contexts=['W'])

def packet():
    def rival(name,state):
        return dict(name=name,account='Relational conjecture '+name,grounds=['g'],unmeasured=['actual control not measured'],
            claims=[dict(event=dict(axes=['Y'],cells=[[state]]),given=dict(concept='reproductive control',states=['restricted']),lo='1/2',hi='1',min_n=1)])
    return dict(reason='Different consequences of control',concepts=[concept()],rivals=[rival('first','private'),rival('second','public')])

def data():
    # Distinct target distributions inside the coarse class, same frame.
    return [(('low' if a==0 else 'high',D['X'][x],D['Y'][(x+a)%3],w),2)
        for a,x,w in product(range(2),range(3),D['W'])]


def test_named_abstraction_compiles_to_exact_old_rival_grammar():
    p=packet();compiled=compile_rivals(p,D,G);d=compiled['concepts'][0]
    assert d['axes']==['A','X']
    restricted=next(r['cells'] for r in d['classes'] if r['name']=='restricted')
    assert restricted==[['high','kin'],['low','coop'],['low','kin'],['low','wage']]
    plain=deepcopy(p);plain.pop('concepts')
    for r in plain['rivals']:r['claims'][0]['given']=dict(axes=d['axes'],cells=restricted)
    legacy=compile_rivals(plain,D,G)
    assert compiled['rivals']==legacy['rivals'] and 'concepts' not in legacy
    for r,u in zip(compiled['rivals'],compiled['concept_uses']):
        assert u['rival_id']==r['id'] and u['claims'][0]['claim']==digest(r['claims'][0])
    assert normalize(d,D)==d

@pytest.mark.parametrize('bad',['overlap','missing','foreign_state','foreign_axis','same_name','audit_alias','empty','unused','unknown_ref','duplicate_ref','same_discriminant','extra'])
def test_malformed_abstraction_refused(bad):
    p=packet();d=p['concepts'][0];r=p['rivals'][0]['claims'][0]
    if bad=='overlap':d['classes'][1]['where']=[{'A':['low','high']}]
    elif bad=='missing':d['classes'][1]['where']=[{'X':['wage'],'A':['high']}]
    elif bad=='foreign_state':d['classes'][0]['where']=[{'X':['nonexistent']}]
    elif bad=='foreign_axis':d['classes'][0]['where']=[{'Y':['private']}]
    elif bad=='same_name':d['name']='X'
    elif bad=='audit_alias':d['audit_contexts']=['X']
    elif bad=='empty':d['classes'][0]['where']=[]
    elif bad=='unused':p['concepts'].append(dict(deepcopy(d),name='unused'))
    elif bad=='unknown_ref':r['given']['concept']='unknown'
    elif bad=='duplicate_ref':r['given']['states']=['restricted','restricted']
    elif bad=='same_discriminant':p['rivals'][1]['claims']=deepcopy(p['rivals'][0]['claims'])
    else:r['given']['authority']='fabricated'
    with pytest.raises(ValueError):compile_rivals(p,D,G)


def test_composite_concept_fracture_and_refinement():
    d=normalize(concept(),D);rows=data();panel=('A','X','Y','W')
    a=evaluate(d,D,panel,rows)
    assert a['cases']==24 and a['fracture_count']>0 and a['unresolved_pair_count']==0
    assert all(v['joint_tv']=='1' for v in a['examples'])
    assert len(a['suggested_refinement'])>len(d['classes'])
    refined=dict(d,classes=[dict(name=str(i),cells=g) for i,g in enumerate(a['suggested_refinement'])])
    b=evaluate(refined,D,panel,rows)
    assert b['fracture_count']==0 and b['excess_brier']=='0' and a['excess_brier']!='0'
    assert set(map(tuple,b['complete_cells']))==set(product(D['A'],D['X']))


def test_missing_support_does_not_certify_equivalence():
    rows=[(r,n) for r,n in data() if not (r[0]=='low' and r[1]=='kin' and r[3]=='unrecognized')]
    a=evaluate(concept(),D,('A','X','Y','W'),rows)
    assert a['unresolved_pair_count']>0 and ['low','kin'] not in a['complete_cells']
    assert [['low','kin']] in a['suggested_refinement']


class Owner:
    def __init__(self,full):
        self.panels=[('A','X'),('Y','W')];self.calls=0;self.cut=dict(cut='a',domains=D);self.reads=[]
        if full:self.panels.append(('A','X','Y','W'))
    def _scientific_panel(self,panel):
        self.reads.append(panel);return ('pin',panel),data()

@pytest.fixture(autouse=True)
def controlled_cut(monkeypatch):
    import B125_SEMANTIC_ORIGINATION as o
    monkeypatch.setattr(o,'read_cut',lambda study:study.cut)


def test_owner_requires_real_joint_and_retest_recovers_named_definition():
    compiled=compile_rivals(packet(),D,G);history=[dict(proposal=compiled),dict(proposal=dict(rivals=[]))]
    assert prior_definitions(history,compiled['rivals'])==compiled['concepts']
    o=Owner(False);signal=dict(id='old',kind='RETESTED_RIVAL_FAMILY',scope=['X','Y'])
    a=annotate(signal,o,o.cut,history,compiled['rivals'],max_cells=4096)
    assert a['conceptual_diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT' and o.reads==[]
    o.panels.append(('A','X','Y','W'));o.cut=dict(o.cut,cut='b')
    b=annotate(signal,o,o.cut,history,compiled['rivals'],max_cells=4096)
    assert b['id']!=a['id'] and b['conceptual_diagnostics'][0]['fracture_count']>0
    assert b['conceptual_diagnostics'][0]['receipt']==digest(('pin',('A','X','Y','W'))) and o.calls==0
    assert diagnose(o,o.cut,compiled['concepts'],max_cells=1)[0]['status']=='HELD_CONCEPT_DIAGNOSTIC_BUDGET'
    assert annotate(signal,o,o.cut,[],compiled['rivals'],max_cells=4096) is signal


def test_changed_owner_ground_refused():
    o=Owner(True);original=o._scientific_panel
    def changed(panel):
        r=original(panel);o.cut=dict(o.cut,cut='changed');return r
    o._scientific_panel=changed
    with pytest.raises(Held,match='changed retained'):diagnose(o,dict(o.cut),[concept()])


def test_old_partition_not_silently_extended_to_new_domain():
    o=Owner(True);d=normalize(concept(),D)
    o.cut=dict(cut='changed',domains=dict(D,X=(*D['X'],'new')))
    a=diagnose(o,o.cut,[d])
    assert a[0]['status']=='HELD_CONCEPT_DEFINITION_NOT_CURRENT' and not o.reads
    assert a[0]['definition_digest']==digest(d)
