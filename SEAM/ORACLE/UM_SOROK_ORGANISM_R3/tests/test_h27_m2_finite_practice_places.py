"""Finite institutional places are distinct from joint activity and actual uptake.
Sourcefree provisional authored charter; no universal rule or developmental endpoint.
"""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction,NUTRITION_SUPPORT_GRADE
from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND

class FinitePracticePlaces(unittest.TestCase):
    def runtime(self,db,ctl):
        def model(task,p):
            if task=='actor_attempt':
                aid=p['actor']['id']
                if p.get('requesting_actor'):
                    return {'task':task,'action':ctl.get('support','MAKE_SPACE')}
                return {'task':task,'action':ctl.get(aid,'WAIT')}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def initialize(self,rt,places,*,duration=8,nutrition=False):
        w=blank_world();board=w['institutions']['hall_board'];board['members']=['teacher']
        w['sites']['hall']['access']='public'
        if nutrition:w['holdings']={'teacher':{'food':8}}
        c={'id':'hall:practice','source_ref':'fiction:finite-cultural-place','duration_ticks':duration}
        if places is not None:c['concurrent_places']=places
        board['practice_opening_procedure']=c
        n=newborn('nadia','Nadia');n['body'].update(motor=.45,rest=1.,nutrition=.9)
        n['projects']=[{'id':'movement','object':'movement practice','means':['PRACTICE','SING'],'status':'active'}]
        a=adult('adult','Adult');a['projects']=[{'id':'music','object':'my own musical practice','means':['PRACTICE','SING'],'status':'active'}]
        t=adult('teacher','Teacher');t['projects']=[{'id':'culture','object':'cultural activity','means':['MAKE_SPACE'],'status':'active'}]
        if nutrition:t['projects'].append({'id':'care','object':'care for Nadia','means':['FEED','CARE'],'addressed_party_ref':'nadia','status':'active'})
        actors=[n,a,t]
        for x in actors:x['location']='hall';x['body'].update(rest=1.,nutrition=.9)
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':c['source_ref'],'positions':[],'rules':[
            {'id':'practice-window','operation':'PRACTICE','location':'hall','source_ref':c['source_ref'],'effective_from':0,'effective_until':None,
             'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':c['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
        if nutrition:spec['practice_nutrition_support']={'hall':{'grade':NUTRITION_SUPPORT_GRADE,'source_ref':c['source_ref'],'minimum_nutrition':.9}}
        admit_authored_structural_history(w,{x['id'] for x in actors},spec)
        rt.ledger.initialize(w,actors,source_seals=[('hall_charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':c})])
        # Actual arrivals, not merely a proposed future location.
        for x in actors:
            if rt.ledger.world()[1]['positions'][x['id']]!='hall':
                self.assertEqual(rt.step(x['id'],requested_action='MOVE',object_ref='hall')['status'],'PERFORMED')

    def gate(self,w,actor):return evaluate_material_conjunction(w,actor,'hall','PRACTICE')['decision']
    def rows(self,w):return [r for r in w['positioned_material_records'] if r['kind']==PRACTICE_OPENING_KIND]
    def arm(self,db,places,first='adult'):
        ctl={};rt=self.runtime(db,ctl);second='nadia' if first=='adult' else 'adult'
        try:
            self.initialize(rt,places)
            w=lambda:rt.ledger.world()[1]
            # Principal selects SING, counterpart independently selects MAKE_SPACE.
            for aid in (first,second):
                ctl[aid]='SING'
                result=rt.step(aid,target='teacher');self.assertEqual((result['attempt'],result['coactor'],result['status']),('SING','MAKE_SPACE','PERFORMED'),result)
                ctl[aid]='WAIT'
            r=self.rows(w());self.assertEqual([x['actor'] for x in r],[first] if places==1 else [first,second]);prior=deepcopy(r[0])
            self.assertEqual(self.gate(w(),first),'PERMITTED_BY_ALL_RULES')
            self.assertEqual(self.gate(w(),second),'BLOCKED' if places==1 else 'PERMITTED_BY_ALL_RULES')
            self.assertTrue(any(j['activity']=='SING' for j in w()['relations']['rel:'+':'.join(sorted((second,'teacher')))]['history']))
            # Independent cooperation does not imply an institutional grant.
            matching=[c for c in w()['cues'] if c.get('actor_accessible_target_ref')==second and 'institutional_practice_opening' in c['tags']]
            self.assertEqual(len(matching),0 if places==1 else 1)
            before=rt.ledger.actor(second)[1]['body']['motor'];ctl[second]='PRACTICE'
            result=rt.step(second,requested_action='PRACTICE');self.assertEqual(result['status'],'BLOCKED' if places==1 else 'PERFORMED')
            after=rt.ledger.actor(second)[1]['body']['motor'];self.assertAlmostEqual(after-before,0 if places==1 else .008)
            ctl[second]='WAIT'
            if places==1:
                # No automatic reassignment on absence, expiry or a prior denied attempt.
                self.assertEqual(rt.step(first,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(self.gate(w(),second),'BLOCKED')
                while w()['clock']<=prior['effective_until']:rt.step('teacher',requested_action='REST')
                self.assertEqual(self.gate(w(),second),'BLOCKED');self.assertEqual(self.rows(w()),[prior])
                snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=self.runtime(db,ctl)
                self.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap)
                # New real cooperation, not elapsed time, restores the opportunity.
                ctl['support']='REFUSE';ctl[second]='SING'
                self.assertEqual(rt.step(second,target='teacher')['status'],'PARTIAL')
                self.assertEqual(self.rows(w()),[prior]);ctl['support']='MAKE_SPACE'
                self.assertEqual(rt.step(second,target='teacher')['status'],'PERFORMED')
                self.assertEqual(self.rows(w())[0],prior);self.assertEqual(len(self.rows(w())),2)
                self.assertGreater(self.rows(w())[1]['effective_from'],prior['effective_until'])
                self.assertEqual(self.gate(w(),second),'PERMITTED_BY_ALL_RULES')
                self.assertEqual(rt.step(second,requested_action='PRACTICE')['status'],'PERFORMED')
                self.assertAlmostEqual(rt.ledger.actor(second)[1]['body']['motor']-before,.008)
            self.assertTrue(rt.verify()['valid'])
            print('H27 actual places',places,'first',first,'second',second,'motor',before,after,flush=True)
            return before,after
        finally:rt.close()

    def test_actual_competition_no_automatic_reassignment(self):
        with tempfile.TemporaryDirectory() as d:
            for places in (1,2,None):
                with self.subTest(places=places):self.arm(Path(d)/str(places),places)
            self.arm(Path(d)/'reverse',1,first='nadia')

    def test_material_nutrition_and_finite_opening_jointly_condition_ordinary_practice(self):
        with tempfile.TemporaryDirectory() as d:
            for places in (1,2):
                for feed in (False,True):
                    with self.subTest(places=places,feed=feed):
                        ctl={};rt=self.runtime(Path(d)/f'{places}-{feed}',ctl)
                        try:
                            self.initialize(rt,places,duration=20,nutrition=True)
                            w=lambda:rt.ledger.world()[1]
                            ctl['adult']='SING';self.assertEqual(rt.step('adult',target='teacher')['status'],'PERFORMED')
                            ctl['support']='FEED' if feed else 'REFUSE';before=w()['holdings']['teacher']['food']
                            result=rt.step('nadia',requested_action='SIGNAL',target='teacher')
                            self.assertEqual(result['status'],'PERFORMED' if feed else 'PARTIAL',result)
                            self.assertEqual(w()['holdings']['teacher']['food'],before-int(feed))
                            ctl['support']='MAKE_SPACE';ctl['nadia']='SING'
                            self.assertEqual(rt.step('nadia',target='teacher')['status'],'PERFORMED')
                            n=rt.ledger.actor('nadia')[1]['body']['nutrition']
                            start=w()['clock'];source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','start_clock':start,'end_clock':start+30,'max_hours_per_active_day':1.,'description':'Finite ordinary component practice'})['source_ref']
                            proc={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','source_ref':source,'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE','hours_per_active_day':1.,'provisional_exposure_fraction':1.}
                            period=rt.background(2,[proc])['period'];doses=period['supported_practice_doses']
                            self.assertEqual(len(doses),int(places==2))
                            if places==1:self.assertEqual(len(period['structurally_withheld_processes']),1)
                            else:
                                self.assertEqual(doses[0]['supported_hours'],2. if feed else 0.)
                                self.assertEqual(doses[0]['required_nutrition_support'][0]['coverage'],float(feed))
                            self.assertEqual(len(period['qualified_aggregate_practice_refs']),int(places==2 and feed))
                            print('H27 actual ordinary course',places,feed,'nutrition',n,'supported_hours',[x['supported_hours'] for x in doses],flush=True)
                            self.assertTrue(rt.verify()['valid'])
                        finally:rt.close()

    def test_capacity_history_is_relational_not_just_own_record(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'source',{})
            try:
                self.initialize(rt,1)
                self.assertEqual(rt.step('adult',requested_action='SING',target='teacher')['status'],'PERFORMED')
                w=rt.ledger.world()[1];prior=deepcopy(w)
                for mode in ('remove','duplicate','foreign','widen','unbounded','retarget','sever'):
                    with self.subTest(mode=mode):
                        b=deepcopy(w);rows=b['positioned_material_records'];c=b['institutions']['hall_board']['practice_opening_procedure']
                        if mode=='remove':rows.clear()
                        elif mode=='duplicate':rows.append(deepcopy(rows[0]))
                        elif mode=='foreign':rows[0]['actor']='nadia'
                        elif mode=='widen':c['concurrent_places']=2
                        elif mode=='unbounded':c.pop('concurrent_places')
                        elif mode=='retarget':c['source_ref']='fiction:other'
                        else:b['relations']['rel:adult:teacher']['history'].clear()
                        old=deepcopy(b)
                        with self.assertRaisesRegex(ValueError,'PRACTICE_OPENING_'):
                            self.gate(b,'nadia')
                        self.assertEqual(b,old)
                self.assertEqual(w,prior);self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
