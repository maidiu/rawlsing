"""Actual source-free C90/C91/C92 scientific circuit; NOT_RUN at B152."""
import json
import pytest
from dataclasses import replace
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C92_JOINT_HISTORY_REVISION import Answer
from B149_HISTORICAL_SCIENCE import ScienceHold
from B150_HISTORICAL_MEANING import Meaning,QualifiedInquiry
from B151_HISTORICAL_CONTINUATION import start,advance,replay_chain,revise_conjectures
from test_C91_JOINT_HISTORY_INQUIRY import fixture
from test_C92_JOINT_HISTORY_REVISION import advance as receive_answers


def test_actual_historical_science_origin_acquisition_revision():
    q,ad,_=fixture()
    x,y=q.targets
    meanings=(Meaning(x,'gross care hours','Material debit per practice','qualified fixture account'),
              Meaning(y,'authorization 0/1','Firm-alone authorization','qualified fixture filing'))
    root=QualifiedInquiry(q,meanings,(),'independent modeled scientific operand qualification')
    ad=(*ad,*meanings,root);calls=[]
    def model(raw):
        calls.append(json.loads(raw))
        return json.dumps(dict(reason='Distinct material requirements',concepts=[
            dict(name='gross requirement',meaning='Nonzero material use',
                 expr=['gt',['target','A-use'],['quantity','gross care hours',0]])],
            rivals=[dict(name='requirement',account='Positive gross use',claims=[['concept','gross requirement']]),
                    dict(name='no requirement',account='No gross use',claims=[['not',['concept','gross requirement']]])]))
    first=start(root,model,admitted=ad);ad=(*ad,first.plan)
    assert len(calls)==1 and set(map(tuple,json.loads(first.assessment)['packages']))=={('A',),('joint',)}
    a=Answer(q.offers[0],(2,),'independent gross receipt','qualified exact coefficient')
    unavailable=Answer(q.offers[1],None,'unavailable archive receipt','separately warranted missing')
    r,ad=receive_answers(first.plan,(a,unavailable),ad)
    second=advance(first,r,admitted=ad)
    assert len(calls)==1 and second.answer==first.answer
    assert json.loads(second.assessment)['truth_vectors']==[[True,False]]
    assert json.loads(second.assessment)['packages']==[[]]
    assert second.support.offers==((1,'joint'),)
    assert r.after.graphs[0].path_count==2 and dict(r.values)['B-authorization']==(0,1)
    assert replay_chain((first,second),admitted=ad)==second
    third=revise_conjectures(second,model,admitted=ad)
    assert len(calls)==2 and replay_chain((first,second,third),admitted=ad)==third
    assert calls[-1]['prior']['record_id']==second.record_id
    for x in (a,root,meanings[0],r):
        with pytest.raises((ScienceHold,DiscoveryHold)):replay_chain((first,second),admitted=tuple(z for z in ad if z!=x))

    from B152_HISTORICAL_WIRE import export_chain,restore
    raw=export_chain((first,second,third),admitted=ad)
    assert restore(raw,root,(r,),admitted=ad)==(first,second,third)
    assert len(calls)==2
    with pytest.raises((ScienceHold,DiscoveryHold)):restore(raw,root,(r,),admitted=tuple(z for z in ad if z!=r))
