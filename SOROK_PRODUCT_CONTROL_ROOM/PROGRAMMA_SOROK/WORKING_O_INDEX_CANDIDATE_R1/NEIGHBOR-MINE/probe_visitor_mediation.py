"""Author-local bounded matched runtime probe. No MII consumer or live LLM.
Use actual R87 owners. Distinguish material enabling from personal reception.
"""
import json,hashlib,sys,tempfile
from pathlib import Path
from copy import deepcopy
B=Path(__file__).resolve().parent
L=json.loads((B/'actual_source_lock.json').read_text())
assert L['cut']=='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac'
for x in L['files']:
    data=(B/'actual_source'/x['path']).read_bytes()
    assert len(data)==x['bytes'] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==x['blob']
sys.path[:0]=[str(B/'actual_source/SEAM/ORACLE/UM_SOROK_ORGANISM_R3'),str(B/'actual_source/SEAM/NEIGHBORMULCH')]
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.practical_powers import active_repair_technique
from neighbor_runtime import NeighborEncounter

def course(root,facing,nominate,grant=True):
    db=root/'life.sqlite'; phase={'target':None};offers=[]
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary work.'}
        if task=='development':
            cs=p.get('historically_possible_repair_techniques',[]);offers.extend(deepcopy(cs));return {'task':task,'candidates':cs if nominate else []}
        assert task=='actor_attempt'
        if phase['target'] is None:return {'task':task,'action':'REST'}
        rows=[x for x in p['practical_options'] if x['operation']=='REPAIR' and x.get('project_id') is None and x.get('world_request',{}).get('material_object_ref')==phase['target']]
        assert len(rows)==1,rows
        return {'task':task,'practical_option_id':rows[0]['option_id']}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    rt=ConstitutiveRuntime(db,world_id='same_world',semantic=svc)
    try:
        w=blank_world('same_world');w['sites']['workshop']['stock']=20;w['sites']['workshop']['material_use_grants']=['worker']+(['visitor'] if grant else [])
        a=adult('worker','Mara','workshop');a['projects']=[{'id':'repair_training','object':'practice repair','means':['REPAIR'],'priority':.5,'status':'active'}];rt.ledger.initialize(w,[a])
        s=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'worker','location':'workshop','start_clock':0,'end_clock':7,'max_hours_per_active_day':3,'description':'bounded modeled component practice'})
        rt.background(7,processes=[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'worker','location':'workshop','source_ref':s['source_ref'],'hours_per_active_day':3,'provisional_exposure_fraction':1.,'operation':'REPAIR','mode':'SOLO_COMPONENT_PRACTICE'}])
        assert len(rt.snapshot('worker')['practice_exposures'])==1
        n=NeighborEncounter(rt,'visitor')
        n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'workshop':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{'worker':{'facing':facing,'visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'}}},request_id='geometry')
        assert n.contribute('arrive','MOVE',destination='workshop')['status']=='PERFORMED'
        made_refs=[];counts=[];conditions=[];maker=[];own=[];basis=None
        for i in range(3):
            if i==2:
                rt.close();rt=ConstitutiveRuntime(db,world_id='same_world',semantic=svc);n=NeighborEncounter(rt,'visitor')
                basis=active_repair_technique(rt.ledger.actor('worker')[1],'workshop')
            before=deepcopy(rt.ledger.actors());stock=rt.ledger.world('same_world')[1]['sites']['workshop']['stock'];made=n.contribute('make'+str(i),'MAKE_OBJECT');counts.append(len(made['potential_actor_evidence']))
            assert rt.ledger.actors()==before
            if not grant:
                assert made['status']=='BLOCKED' and rt.ledger.world('same_world')[1]['sites']['workshop']['stock']==stock and not rt.ledger.world('same_world')[1]['material_objects'];return {'grant':False,'evidence':counts,'valid':rt.verify()['valid']}
            assert made['status']=='PERFORMED';ref=made['made_object_ref'];made_refs.append(ref)
            assert rt.ledger.world('same_world')[1]['sites']['workshop']['stock']==stock-2
            phase['target']=None;n.independent_actor_beat('worker');phase['target']=ref
            result=n.independent_actor_beat('worker');assert (result['attempt'],result['status'])==('REPAIR','PERFORMED');assert result['selection_grade']!='INJECTED_NOT_NATIVE_ACTOR_CHOICE'
            obj=rt.ledger.world('same_world')[1]['material_objects'][ref];assert [x['actor'] for x in obj['objective_labor_history']]==['visitor','worker'];conditions.append(obj['condition']);maker.append(obj['maker']);own.append(obj['owner'])
            assert obj['objective_labor_history'][-1]['material_stock_units']==1
        assert all(x=='visitor' for x in maker) and all(x=='workshop_steward' for x in own) and 'visitor' not in rt.ledger.actors()
        assert conditions==[.8,.8,.9 if nominate else .8];assert bool(basis)==nominate;assert counts==([1]*3 if facing=='entrance' else [0]*3)
        return {'facing':facing,'nominate':nominate,'grant':grant,'making_signs':counts,'conditions':conditions,'cold_technique':bool(basis),'basis_objects':basis['basis']['distinct_worked_objects'] if basis else [],'objects':made_refs,'offered_techniques':len(offers),'valid':rt.verify()['valid'],'no_visitor_actor':True,'maker':maker,'owner':own}
    finally:rt.close()

def main():
    with tempfile.TemporaryDirectory() as d:
        rows=[]
        for i,(face,nom,g) in enumerate([('entrance',True,True),('away',True,True),('away',False,True),('entrance',True,False)]):
            root=Path(d)/str(i);root.mkdir();rows.append(course(root,face,nom,g))
    assert all(x['valid'] for x in rows)
    print(json.dumps({'cut':L['cut'],'tree':L['tree'],'arms':rows,'finding':'At matched prior practice and actual independently selected repairs, a visitor making sign is not a necessary condition of acquiring and using the local component repair technique. The material artifact is a distinct enabling condition. No inferred visitor recognition, relational investment, teaching, skill transfer, scientific coefficient or universal technique law. No MII or live LLM exercised.'},indent=2))
if __name__=='__main__':main()
