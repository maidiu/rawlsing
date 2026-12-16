from dataclasses import replace
import pytest
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence
from B125_SEMANTIC_ORIGINATION import compile_rivals,encode
from B140_CONTEXTUAL_CONTINUATION import translate,check_assessment
from mastra.families import Held

D={'X':('a','b','c'),'Y':('d','e','f')}
L={'Z':('left','middle','right'),'A':('red','blue','green')}
C=Correspondence(('source',),('target',),(('X','Z',(('left','a'),('middle','b'),('right','c'))),
    ('Y','A',(('red','d'),('blue','e'),('green','f')))),'explicit test correspondence')
G={'id':'local','scope':['Z','A']}

def proposal():
    def claim(a,s,lo):
        return dict(event=dict(axes=[a],cells=[[s]]),given=dict(axes=[],cells=[[]]),lo=lo,hi=lo,min_n=1)
    packet=dict(reason='two different accounts',rivals=[
        dict(name='first',account='a different account',grounds=['foreign'],unmeasured=['unmeasured'],
             claims=[claim('X','a','1/3'),claim('Y','e','2/3')]),
        dict(name='second',account='another account',grounds=['foreign'],unmeasured=[],
             claims=[claim('X','b','2/3'),claim('Y','f','1/3')])])
    return compile_rivals(packet,D,[dict(id='foreign',scope=['X','Y'])])

def validation(p):
    return dict(observed_n=9,rivals=[dict(id=r['id'],status='PREDICTION_CONTRADICTED',claims=[
        dict(status='PREDICTION_SURVIVES' if i else 'PREDICTION_CONTRADICTED',denominator=9,numerator=i+1,rate=str(i+1))
        for i,c in enumerate(r['claims'])]) for r in p['rivals']])

def test_nonidentity_axes_states_and_claim_sort():
    p=proposal();v=validation(p);compiled,expected=translate(p,tuple(D),D,L,C,G,v)
    assert all(r['grounds']==['local'] for r in compiled['rivals'])
    assert all(r['id']!=old['id'] and r['account']==old['account'] for r,old in zip(compiled['rivals'],p['rivals']))
    assert [c['event']['axes'] for c in compiled['rivals'][0]['claims']]==[['A'],['Z']]
    assert [c['event']['cells'] for c in compiled['rivals'][0]['claims']]==[[['blue']],[['left']]]
    # Claim order reverses when X->Z and Y->A; counts follow identity.
    assert [expected[0]['claims'][encode(c)]['numerator'] for c in compiled['rivals'][0]['claims']]==[2,1]
    a=dict(grade='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY',observed_n=9,rivals=[
        dict(id=r['id'],status=e['status'],claims=[e['claims'][encode(c)] for c in r['claims']])
        for r,e in zip(compiled['rivals'],expected)])
    check_assessment(compiled,expected,a,9)
    a['rivals'][0]['claims'].reverse()
    with pytest.raises(Held,match='counts'):check_assessment(compiled,expected,a,9)

@pytest.mark.parametrize('bad',[('alias',),('drop',),('duplicate',),('foreign',),('extra',),('order',)])
def test_invalid_correspondence_refused(bad):
    p=proposal();v=validation(p);x=C;local=dict(L)
    a,b,pairs=x.roles[0];y,z,other=x.roles[1]
    if bad[0]=='alias':x=replace(x,roles=((a,b,pairs),(y,b,other)))
    elif bad[0]=='drop':x=replace(x,roles=((a,b,pairs[:-1]),x.roles[1]))
    elif bad[0]=='duplicate':x=replace(x,roles=((a,b,(pairs[0],pairs[0],pairs[2])),x.roles[1]))
    elif bad[0]=='foreign':x=replace(x,roles=((a,b,(('outside','a'),*pairs[1:])),x.roles[1]))
    elif bad[0]=='extra':local[b]=(*local[b],'unmapped')
    else:x=replace(x,roles=tuple(reversed(x.roles)))
    with pytest.raises(Held):translate(p,tuple(D),D,local,x,G,v)

def test_changed_validation_and_local_grade_refused():
    p=proposal();v=validation(p);v['rivals'].reverse()
    with pytest.raises(Held,match='identities'):translate(p,tuple(D),D,L,C,G,v)
    v=validation(p);v['rivals'][0]['claims'].pop()
    with pytest.raises(Held,match='coverage'):translate(p,tuple(D),D,L,C,G,v)
    v=validation(p);compiled,expected=translate(p,tuple(D),D,L,C,G,v)
    with pytest.raises(Held,match='warrant'):check_assessment(compiled,expected,dict(grade='COMPATIBLE_FINITE_LAW_NOT_OBSERVATION'),9)
