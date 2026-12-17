"""Actual source-free C90/C91/C92 scientific circuit; NOT_RUN at B153."""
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
    for removed in (a,root,meanings[0],r):
        with pytest.raises((ScienceHold,DiscoveryHold)):replay_chain((first,second),admitted=tuple(z for z in ad if z!=removed))

    from B152_HISTORICAL_WIRE import export_chain,restore
    raw=export_chain((first,second,third),admitted=ad)
    assert restore(raw,root,(r,),admitted=ad)==(first,second,third)
    assert len(calls)==2
    with pytest.raises((ScienceHold,DiscoveryHold)):restore(raw,root,(r,),admitted=tuple(z for z in ad if z!=r))

    from C91_JOINT_HISTORY_INQUIRY import Target
    from B153_HISTORICAL_QUESTION import nominate,open_question,verify_open
    from B150_HISTORICAL_MEANING import Correspondence
    before=Target('A-before',0,x.feature,'independently qualified earlier operand')
    before_m=Meaning(before,'gross care hours','Earlier gross debit','same qualified account')
    link=Correspondence(before,x,'independently warranted dated gross scale')
    catalogue_i=replace(q,trajectories=r.after,targets=(x,y,before),offers=(q.offers[2],))
    catalogue=QualifiedInquiry(catalogue_i,(*meanings,before_m),(link,),'qualified candidate question operands')
    next_i=replace(catalogue_i,targets=(x,before))
    next_q=QualifiedInquiry(next_i,(meanings[0],before_m),(link,),'independent exact new question reception')
    ad=(*ad,before,before_m,link,catalogue_i,catalogue,next_i,next_q)
    def question(raw):
        calls.append(json.loads(raw))
        return json.dumps(dict(question='Did gross requirements change?',significance='Historical transformation',targets=['A-use','A-before'],offers=['joint']))
    n=nominate((first,second,third),catalogue,question,admitted=ad)
    def next_model(raw):
        calls.append(json.loads(raw))
        return json.dumps(dict(reason='Dated reproduction change',concepts=[
            dict(name='change',meaning='Increased gross requirement',expr=['gt',['target','A-use'],['target','A-before']])],
            rivals=[dict(name='increase',account='Greater debit',claims=[['concept','change']]),
                    dict(name='no increase',account='Stable or lower debit',claims=[['not',['concept','change']]])]))
    successor=open_question((first,second,third),catalogue,n,next_q,next_model,admitted=ad)
    assert successor.qualified.inquiry.trajectories==r.after
    assert all(v[0]==2 for v,_,_ in successor.support.rows)
    assert verify_open((first,second,third),catalogue,n,successor,admitted=ad)==successor
    assert len(calls)==4
    with pytest.raises((ScienceHold,DiscoveryHold)):
        verify_open((first,second,third),catalogue,n,successor,admitted=tuple(z for z in ad if z!=next_q))
