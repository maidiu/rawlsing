"""Actual admitted aggregate care and cold recruited addressed call; derived cuts only."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_material_provisioning_r16 import family
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.co_regulation_history import sourcefree_co_regulation_proposal, addressed_signal_alternatives
from um_sorok_organism.constitution import materialize,actor_access
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY

class ActualCareStanding(unittest.TestCase):
    def test_cold_signal_and_indispensable_source_cuts(self):
        for opted in (True,False):
            for accept in (True,False):
                with self.subTest(opted=opted,accept=accept),TemporaryDirectory() as d:
                    db=str(Path(d)/'life'); stage={'call':False}
                    selected=[]
                    def cb(task,p):
                        if task=='actor_attempt':
                            if stage['call'] and p['actor']['id']=='nadia':
                                rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                                if rows:
                                    selected.append(rows[0]);return {'task':task,'action':'SIGNAL','practical_option_id':rows[0]['option_id']}
                            return {'task':task,'action':'WAIT'}
                        if task=='development':
                            rows=p.get('historically_possible_co_regulation',[]) if p['actor']['id']=='nadia' else []
                            return {'task':task,'candidates':sourcefree_co_regulation_proposal(rows) if accept else []}
                        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                        raise AssertionError(task)
                    svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(db,semantic=svc)
                    try:
                        w,a=family();w['positions'].clear()
                        if opted:w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                        r.ledger.initialize(w,list(a.values()))
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','location':'home','start_clock':0,'end_clock':4,'max_hours_per_active_day':4,'description':'actual care'})
                        r.background(4,[{'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','recipient':'nadia','location':'home','source_ref':src['source_ref'],'hours_per_active_day':4,'provisional_exposure_fraction':1.0}])
                        r.step('nadia',requested_action='ORIENT')
                        w=r.ledger.world()[1];n=r.ledger.actor('nadia')[1]
                        self.assertEqual(bool(n['co_regulation_orientations']),accept)
                        def alternatives(w,n):return addressed_signal_alternatives(materialize(n,w),actor_access(n,w),{'action':'SIGNAL'})
                        self.assertEqual(bool(alternatives(w,n)),accept)
                        if accept:
                            for cut in ('period','allocation','effect','personal','foreign','origin','duplicate','magnitude'):
                                with self.subTest(cut=cut):
                                    v,x=deepcopy(w),deepcopy(n);o=x['co_regulation_orientations'][0]
                                    if cut=='period':v['historical_periods']=[]
                                    if cut=='allocation':v['historical_time_allocations']=[]
                                    if cut=='effect':v['reproductive_labor_periods']=[]
                                    if cut=='personal':x['undergone_care_periods']=[]
                                    if cut=='foreign':o['caregiver_ref']='father'
                                    if cut=='origin':o['origin_event']='invented'
                                    if cut=='duplicate':x['undergone_care_periods'].append(deepcopy(x['undergone_care_periods'][0]))
                                    if cut=='magnitude':x['undergone_care_periods'][0]['aggregate_modeled_care_hours']+=1
                                    snap=deepcopy(x)
                                    self.assertFalse(alternatives(v,x))
                                    self.assertEqual(x,snap)
                            self.assertTrue(alternatives(w,n))
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    finally:r.close()
                    r=ConstitutiveRuntime(db,semantic=svc)
                    try:
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                        stage['call']=True;out=r.step('nadia')
                        self.assertEqual(out['attempt'],'SIGNAL' if accept else 'WAIT')
                        self.assertEqual(bool(selected),accept)
                        self.assertTrue(r.verify()['valid'])
                    finally:r.close()
