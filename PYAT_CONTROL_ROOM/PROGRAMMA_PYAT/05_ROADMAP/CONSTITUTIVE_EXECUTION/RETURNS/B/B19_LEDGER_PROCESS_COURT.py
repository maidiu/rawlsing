"""Independent generated-only process-separated A19 recipient court.
B18 wire remains a fixture. All runtime commits use incumbent owners.
"""
from contextlib import ExitStack, contextmanager
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
import json, os, sqlite3, subprocess, sys
import pytest
import B16_ADVISORY_COURT as b16
import B18_PROCESS_READMISSION_COURT as b18
from A18_GENESIS_COURT import packet
from authored_world_handoff import initialize_repertoire_world, initialize_repertoire_family, verify_handoff
from A19_RUNTIME_COURT import sources
from um_sorok_organism.semantics import CallbackLLMProvider, HeuristicSemanticProvider, ValidatingSemanticService
from um_sorok_organism.types import newborn
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.storage import Conflict, Missing
from um_sorok_organism.types import blank_world, adult
from rawlsing_next import pre553_saved_durable_delivery as d, pre553_empirical_query as k

@contextmanager
def no_acquisition():
    with ExitStack() as stack:
        for mod,name in ((k,'execute_empirical_query'),(d,'execute_issued_workload'),(d,'execute_publish_country')):
            stack.enter_context(patch.object(mod,name,side_effect=AssertionError('NEW ACQUISITION: '+name)))
        for name in ('acquire','issue_followup'):
            stack.enter_context(patch('B08_ECONOMY_FIXTURE.'+name,side_effect=AssertionError('NEW ACQUISITION: '+name)))
        yield

def emit(**kw):print(json.dumps(dict(pid=os.getpid(),**kw)))
def produce(root):
    case=b16.setup(root);out,_,adv=b16.run(case);_,_,_,l,lref,r,rref=case
    a,reg,rule,child=b16._authority('B16-advice')
    kw=dict(left_query_ref=lref,right_query_ref=rref,left_event_cell='1',right_event_cell='1',questions=((b16.CELLS[:1],b16.CELLS),),minimum_probabilities=(F(1,4),),discovery_authority=a,authority_registry=reg,root_rule=rule,child_rule=child,budget=1)
    routes={'left':b18.save_source(root,'left',l),'right':b18.save_source(root,'right',r),'demand':b18.save_demand(kw)}
    pin=b18.write(root/'routes.json',routes)
    packets={access:packet(out,tuple(adv),access) for access in ('admitted','excluded')}
    b18.write(root/'history.json',dict(receipt=adv[0].advisory_dependency(),concept=out,packets=packets))
    assert not case[0]['path'].exists()
    emit(pin=pin,concept=out['concept'])

def get_advice(root,pin):
    routes=b18.read(root/'routes.json',pin);h=b18.read(root/'history.json')
    l=b18.load_source(root,'left',routes['left']);r=b18.load_source(root,'right',routes['right'])
    adv=d.readmit_country_s04_decision_advice_selected(h['receipt'],l,r,**b18.restore_demand(routes['demand']))
    assert adv.advisory_dependency()==h['receipt']
    return h,adv

def genesis(root,pin):
    with no_acquisition():
        h,adv=get_advice(root,pin);refs={};anchors={}
        for access in ('admitted','excluded'):
            p=packet(h['concept'],(adv,),access);assert p==h['packets'][access]
            r=ConstitutiveRuntime(str(root/(access+'.sqlite')))
            try:
                res=initialize_repertoire_world(r.ledger,blank_world(),[adult('worker','Mara')],p,advisory_dependencies=(adv,))
                assert r.verify()['valid'] and r.verify()['events']==1
                ref=res['authored_history_ref'];refs[access]=ref
                assert r.ledger.source(ref)['content']==p
                anchors[access]=r.ledger.events()[0]['chain_hash']
            finally:r.close()
        emit(refs=refs,anchors=anchors,reads=[s['blobs_read'] for s in adv.selected_sources])

def refuse(root,pin):
    with no_acquisition():
        with pytest.raises(ValueError,match='CURRENT_COMPETENT_SOURCE_AND_SCIENCE_DECISION_REQUIRED'):
            get_advice(root,pin)
        p=b18.read(root/'history.json')['packets']['excluded'];r=ConstitutiveRuntime(str(root/'new.sqlite'))
        try:
            with pytest.raises(ValueError):initialize_repertoire_world(r.ledger,blank_world(),[adult('worker','Mara')],p)
            with pytest.raises(Missing):r.ledger.world()
            assert r.ledger.events()==[] and not r.ledger.actors()
            assert r.ledger.conn.execute('SELECT count(*) FROM source_seals').fetchone()[0]==0
        finally:r.close()
        emit(refused=True)

def continue_life(root,phase):
    with no_acquisition(),patch.object(b18.DiskFixtureResolver,'resolve_current',side_effect=AssertionError('historical life requested fresh admission')),patch.object(d,'readmit_country_s04_decision_advice_selected',side_effect=AssertionError('historical life re-admitted research')):
        result={}
        for access in ('admitted','excluded'):
            r=ConstitutiveRuntime(str(root/(access+'.sqlite')))
            try:
                assert r.verify()['valid'];before=r.ledger.events();w=r.ledger.world()[1]
                assert w['clock']==(0 if phase=='first' else 3)
                p=r.ledger.source(w['structural_history_origin']['source_ref'])['content']
                assert p==b18.read(root/'history.json')['packets'][access]
                with pytest.raises(ValueError):verify_handoff(p)
                if phase=='first':
                    steps=[r.step('worker','EAT') for _ in range(3)]
                    assert [s['status'] for s in steps]==(['PERFORMED']*3 if access=='admitted' else ['BLOCKED','BLOCKED','PERFORMED'])
                else:
                    steps=[r.step('worker') for _ in range(24)]
                    assert all(s['selection_grade']=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' for s in steps)
                after=r.ledger.events();actor=r.ledger.actor('worker')[1];world=r.ledger.world()[1]
                assert after[:len(before)]==before and r.verify()['valid']
                assert r.ledger.source(w['structural_history_origin']['source_ref'])['content']==p
                assert len(after)==world['clock']+1
                result[access]=dict(clock=world['clock'],genesis=after[0]['chain_hash'],last=after[-1]['chain_hash'],possible_ends=len(actor['possible_ends']),projects=len(actor['projects']),food=world['sites']['home']['food'],actions=[s['attempt'] for s in steps],statuses=[s['status'] for s in steps])
            finally:r.close()
        emit(result=result)

def corrupt(root):
    source=root/'excluded.sqlite';target=root/'corrupt.sqlite'
    with sqlite3.connect(source) as src,sqlite3.connect(target) as dst:src.backup(dst)
    with sqlite3.connect(target) as con:
        con.execute("UPDATE source_seals SET content=content||' ' WHERE id != 'authored_structural_history'")
        count=con.execute('SELECT count(*) FROM events').fetchone()[0]
    r=ConstitutiveRuntime(str(target))
    try:
        with pytest.raises((Conflict,AssertionError,ValueError)):r.verify()
        with pytest.raises((Conflict,AssertionError,ValueError)):r.step('worker','EAT')
        assert r.ledger.conn.execute('SELECT count(*) FROM events').fetchone()[0]==count
    finally:r.close()
    emit(corruption_refused=True,events_unchanged=count)

def proc(*args):
    p=subprocess.run([sys.executable,__file__,*map(str,args)],capture_output=True,text=True)
    assert p.returncode==0,p.stdout+'\n'+p.stderr
    return json.loads(p.stdout.strip().splitlines()[-1])

def test_process_separated_genesis_revocation_continuation(tmp_path):
    p=proc('produce',tmp_path);g=proc('genesis',tmp_path,p['pin'])
    assert p['pid']!=g['pid'] and g['reads']==[13,13]
    rev=proc('revoke',tmp_path,'left');denial=proc('refuse',tmp_path,p['pin']);assert denial['refused']
    first=proc('continue_life',tmp_path,'first');a,e=(first['result'][x] for x in ('admitted','excluded'))
    assert a['possible_ends']==0 and e['possible_ends']==1
    for n in ('left.grant.json','right.grant.json','routes.json'):(tmp_path/n).unlink()
    later=proc('continue_life',tmp_path,'later');a,e=(later['result'][x] for x in ('admitted','excluded'))
    assert a['clock']==e['clock']==27 and a['projects']==0 and e['projects']==3
    assert a['actions'].count('EAT')==0 and e['actions'][-3:]==['EAT']*3
    for phase in (first,later):
        assert all(phase['result'][x]['genesis']==g['anchors'][x] for x in ('admitted','excluded'))
    assert len({p['pid'],g['pid'],rev['pid'],denial['pid'],first['pid'],later['pid']})==6
    bad=proc('corrupt',tmp_path);assert bad['corruption_refused'] and bad['events_unchanged']==28
    print('B19',json.dumps(dict(producer=p,genesis=g,revocation=rev,denial=denial,first=first,later=later,corrupt=bad)))

def family(root,pin):
    with no_acquisition():
        h,adv=get_advice(root,pin);p=h['packets']['admitted'];calls=[];fallback=HeuristicSemanticProvider()
        def model(task,request):
            if task=='adult_constructor':calls.append(request['actor_id'])
            return fallback.propose(task,request)
        r=ConstitutiveRuntime(str(root/'family.sqlite'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
        try:
            res=initialize_repertoire_family(r,blank_world(),p,parent_packets=sources(),child_id='nadia',child_name='Nadia',advisory_dependencies=(adv,))
            assert calls==['worker','other'] and r.ledger.actor('nadia')[1]==newborn('nadia','Nadia')
            assert r.verify()['source_seals_verified']==4
            anchor=r.ledger.events()[0]['chain_hash']
        finally:r.close()
        calls.clear()
        def revoke_during_constructor(task,request):
            if task=='adult_constructor':
                calls.append(request['actor_id'])
                subprocess.run([sys.executable,__file__,'revoke',str(root),'left'],check=True,capture_output=True)
            return fallback.propose(task,request)
        r=ConstitutiveRuntime(str(root/'family-refused.sqlite'),semantic=ValidatingSemanticService(CallbackLLMProvider(revoke_during_constructor)))
        try:
            with pytest.raises(ValueError):initialize_repertoire_family(r,blank_world(),p,parent_packets=sources(),child_id='nadia',child_name='Nadia',advisory_dependencies=(adv,))
            assert calls==['worker']
            with pytest.raises(Missing):r.ledger.world()
            assert r.ledger.events()==[] and r.ledger.actors()=={}
            assert r.ledger.conn.execute('SELECT count(*) FROM source_seals').fetchone()[0]==0
        finally:r.close()
        emit(anchor=anchor,ref=res['authored_history_ref'],refused_after_constructor=calls)

def family_life(root,ref):
    with no_acquisition(),patch.object(b18.DiskFixtureResolver,'resolve_current',side_effect=AssertionError('historical life requested fresh admission')):
        r=ConstitutiveRuntime(str(root/'family.sqlite'))
        try:
            assert r.verify()['source_seals_verified']==4
            assert r.ledger.source('fictional_source:worker')['content']==sources()[0][2]
            assert r.ledger.source('fictional_source:other')['content']==sources()[1][2]
            assert r.ledger.actor('nadia')[1]==newborn('nadia','Nadia')
            a=r.step('worker','EAT');b=r.step('nadia')
            assert a['status']=='PERFORMED' and b['selection_grade']=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            assert r.verify()['events']==3 and r.verify()['source_seals_verified']==4
            assert r.ledger.source(ref)['content']==b18.read(root/'history.json')['packets']['admitted']
            emit(anchor=r.ledger.events()[0]['chain_hash'],clocks=[a['clock'],b['clock']],child_action=b['attempt'])
        finally:r.close()

def test_process_family_revocation_during_construction(tmp_path):
    p=proc('produce',tmp_path);g=proc('family',tmp_path,p['pin'])
    assert p['pid']!=g['pid'] and g['refused_after_constructor']==['worker']
    for n in ('left.grant.json','right.grant.json','routes.json'):(tmp_path/n).unlink()
    life=proc('family_life',tmp_path,g['ref']);assert life['pid']!=g['pid'] and life['anchor']==g['anchor'] and life['clocks']==[1,2]
    print('B19 family',json.dumps(dict(producer=p,genesis=g,life=life)))

if __name__=='__main__':
    op,root,*args=sys.argv[1:]
    if op=='revoke':b18.revoke(Path(root),*args);emit(revoked=args[0])
    else:{'produce':produce,'genesis':genesis,'refuse':refuse,'continue_life':continue_life,'corrupt':corrupt,'family':family,'family_life':family_life}[op](Path(root),*args)
