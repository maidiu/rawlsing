from copy import deepcopy
from itertools import product
import pytest
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import compile_rivals,digest
from B147_FROZEN_CONCEPTS import recompile,active_packet
from B135_FROZEN_RESEARCH import reopen
import B125_SEMANTIC_ORIGINATION as orig
import B135_FROZEN_RESEARCH as frozen

D={'X':('kin','wage','coop'),'Y':('a','b'),'W':('r','u')}
G=[dict(id='g',scope=['X','Y']),dict(id='h',scope=['W','X'])]

def proposal(name='livelihood',meaning='Provisional grouping'):
    d=dict(name=name,meaning=meaning,axes=['X'],classes=[dict(name='a',cells=[['kin'],['wage']]),dict(name='b',cells=[['coop']])],audit_targets=['Y'],audit_contexts=['W'])
    def rival(label,value):
        return dict(name=label,account='Account '+label,grounds=['g','h'],unmeasured=['actual relation not observed'],claims=[dict(event=dict(axes=['W'],cells=[[value]]),given=dict(concept=name,states=['a']),lo='1/2',hi='1',min_n=1)])
    return compile_rivals(dict(reason='Original reason',rivals=[rival('first','r'),rival('second','u')],concepts=[d]),D,G)

class Owner:
    def __init__(self,full):
        self.cut=dict(cut='c',domains=D);self.calls=0;self.panels=[('X','W')]
        if full:self.panels.append(('X','Y','W'))
    def _scientific_panel(self,p):
        return ('pin',p),[( (x,'a' if x=='kin' else 'b',w),2) for x,w in product(D['X'],D['W'])]

@pytest.fixture(autouse=True)
def controlled(monkeypatch):
    monkeypatch.setattr(orig,'read_cut',lambda study:study.cut)
    monkeypatch.setattr(frozen,'read_cut',lambda study:study.cut)
    monkeypatch.setattr(frozen,'_reopen',lambda study,previous,cut:(previous['active'],previous['active_signals']))

def history(p):
    first=dict(proposal=p,active=p['rivals'],active_signals=G);first['id']=digest(first)
    second=dict(parent=first['id'],proposal=dict(rivals=[],reason='none'),active=p['rivals'],active_signals=G);second['id']=digest(second)
    return [first,second]

def test_exact_recompile_multiple_grounds_and_legacy_shape():
    p=proposal();assert recompile(p,D,G)==p
    q={k:p[k] for k in ('reason','rivals')};assert recompile(q,D,G)==q
    assert active_packet(history(q),p['rivals'],D,G)==dict(reason='Reopened operational rivals from continuing scientific inquiry',rivals=p['rivals'])

@pytest.mark.parametrize('mode',['uses','grade','claim','rival','definition','unbound','extra','empty','duplicate'])
def test_refuse_changed_compiled_metadata(mode):
    p=proposal();p=deepcopy(p)
    if mode=='uses':p.pop('concept_uses')
    elif mode=='grade':p['concept_grade']='authority'
    elif mode=='claim':p['concept_uses'][0]['claims'][0]['claim']='wrong'
    elif mode=='rival':p['rivals'][0]['id']='wrong'
    elif mode=='definition':p['concepts'][0]['classes'][0]['cells'].pop()
    elif mode=='unbound':p['concept_uses'][0]['claims'][0]['given']['states']=['b']
    elif mode=='extra':p['diagnostic']='foreign'
    elif mode=='empty':p['concept_uses']=[]
    else:p['concept_uses'].append(deepcopy(p['concept_uses'][0]))
    with pytest.raises((Held,ValueError)):recompile(p,D,G)

@pytest.mark.parametrize('full',[False,True])
def test_frozen_current_named_definition_and_fresh_diagnostic(full):
    a=proposal();b=proposal('different','Different meaning');assert a['rivals']==b['rivals']
    a['conceptual_diagnostics']=[dict(status='fabricated previous observation')]
    o=Owner(full);x,p=reopen(o,history(a),expected_cut='c');y,q=reopen(o,history(b),expected_cut='c')
    assert p['reason']=='Original reason' and p['rivals']==q['rivals'] and p!=q
    assert p['concepts']==a['concepts'] and p['concept_uses']==a['concept_uses']
    assert x['record_id']==history(a)[-1]['id'] and y['record_id']==history(b)[-1]['id'] and x['signals']==G
    assert x['conceptual_diagnostics']!=a['conceptual_diagnostics']
    assert x['conceptual_diagnostics'][0]['definition_digest']==digest(p['concepts'][0])
    if full:assert x['conceptual_diagnostics'][0]['fracture_count']>0
    else:assert x['conceptual_diagnostics'][0]['status']=='UNMEASURED_CONCEPT_DIAGNOSTIC_JOINT'
    p['concepts'][0]['meaning']='mutated consumer copy'
    assert a['concepts'][0]['meaning']=='Provisional grouping'
    assert o.calls==0

def test_current_cut_and_incomplete_history_refused():
    p=proposal();o=Owner(False)
    with pytest.raises(Held):reopen(o,history(p),expected_cut='other')
    p.pop('concept_uses')
    with pytest.raises(Held):reopen(o,history(p),expected_cut='c')
