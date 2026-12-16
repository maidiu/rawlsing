import json
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C115_BECOMING_FORMATIONS import roots
from C117_COMPOUND_FORMATION_INQUIRY import originate,screen,MaterialObservation,evaluate_material

def test_joint_abduction_actual_retained_science_and_material(tmp_path):
    from test_D55_ACTUAL_STUDY_TRANSFER import sources
    from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture
    from C94_SITUATED_REPRODUCTION import prepare,receive,dependencies
    from test_B126_SEMANTIC_CONTINUATION import packet
    first,_,_=sources(tmp_path);study,_,_=first
    q,ad=fixture();p=prepare(q,admitted=ad);ad=(*ad,*dependencies(p))
    i=receive(p,admitted=ad,withdrawals=((),),warrant='modeled course');ad=(*ad,i)
    parent,field=roots(i,admitted=ad)[0];ad=(*ad,parent)
    actor=next(iter(field.rules.values())).parties[0]
    def proposer(raw):
        ctx=json.loads(raw);signal=ctx['empirical']['configurations'][0];axis=signal['scope'][0]
        e=packet(signal,axis,ctx['empirical']['roles'][axis])
        forms=[]
        for n,r in enumerate(e['rivals']):
            edit=dict(account=r['account'],carry=[],retire=list(field.rules),
                additions=[dict(key='provide',offset=0,parties=[actor],veto=[],uses={},
                                yields={'new-stock':n},requires={},burdens={actor:1},excludes=[])],
                new_resources=['new-stock'],claims={**{k:dict(bearer=b,alternatives=[]) for k,b,_ in parent.claims},'provision':dict(bearer=actor,alternatives=[['provide']])},
                trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},repetitions={},needs_met=[],needs_unmet=[],relations_exercised=[]),
                relations=[dict(key='provision',kind='provision',bearers=[actor],controllers=[],
                                activities=['provide'],resources=['new-stock'])],
                lineage=[dict(before=[],after=['provision'],account='modeled emergence')])
            forms.append(dict(name=r['name'],edit=edit))
        return json.dumps(dict(empirical=e,formations=forms))
    j=originate(study,parent,field,proposer,scan_budget=8)
    ps=tuple(replace(p,warrant='independent modeled premise') for _,_,p in j.rivals)
    ob=MaterialObservation(j.parent_id,'closing_stock','new-stock',1,1,'controlled independent receipt','same modeled unit and clock')
    with pytest.raises(DiscoveryHold):screen(study,parent,field,j,ps,admitted=(*ad,j,*ps),observations=(ob,))
    result=screen(study,parent,field,j,ps,admitted=(*ad,j,*ps,ob),observations=(ob,))
    assert result['empirical']['grade']=='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY'
    assert result['empirical']['observed_n']==16
    assert result['rivals'][0]['material']=='MATERIAL_PREDICTION_CONTRADICTED'
    assert result['rivals'][1]['material']=='COMPATIBLE_WITNESS'
    assert result['selected'] is None and result['actual_history'] is None and study.calls==0
    assert len(result['material'].episodes)==4 # contradicted alternatives retained
    hold=screen(study,parent,field,j,ps,admitted=(*ad,j,*ps,ob),observations=(ob,),schedule_budget=1)
    assert all(r['material']=='UNSEARCHED' for r in hold['rivals'])
    e,f=result['material'].episodes[0]
    missing=replace(ob,key='not-modeled')
    assert evaluate_material(e,f,(missing,))[0]=='UNRESOLVED'
    forged=replace(j,discovery=j.discovery.replace('OBSERVED_DESCRIPTIVE_SEARCH_NOT_CAUSAL','FORGED'))
    with pytest.raises(DiscoveryHold):screen(study,parent,field,forged,ps,admitted=(*ad,forged,*ps,ob),observations=(ob,))
