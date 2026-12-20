"""An independently produced alternative station can renew an existing
finite place without allocating another place or extending its tenure.
Actual world/Other actions, not psychic acquisition or a universal charter.
"""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import (
    admit_authored_structural_history,evaluate_material_conjunction,
    temporal_material_gate_boundaries)
from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND


class ReproductiveStationSuccession(unittest.TestCase):
    def runtime(self,path,control):
        def callback(task,p):
            if task=='actor_attempt':
                return {'task':task,'action':control['support'] if p.get('requesting_actor') else 'REST'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(path),semantic=ValidatingSemanticService(CallbackLLMProvider(callback)))

    def initialize(self,r,adapt=True):
        w=blank_world();board=w['institutions']['hall_board'];board['members']=['teacher']
        w['sites']['hall'].update(access='public',stock=8,material_use_grants=['teacher','boarder'])
        c={'id':'hall:practice','source_ref':'fiction:station-continuation','duration_ticks':70,
            'concurrent_places':1,'material_minimum_condition':.55}
        if adapt:c['reassign_station_within_place']=True
        board['practice_opening_procedure']=c
        n=newborn('nadia','Nadia');n['body'].update(motor=.45,rest=1.,nutrition=.95)
        n['projects']=[{'id':'practice','object':'ordinary movement practice','means':['PRACTICE','SING'],'status':'active'}]
        t=adult('teacher','Teacher');t['projects']=[{'id':'culture','object':'cultural activity','means':['MAKE_SPACE'],'status':'active'}]
        people=[n,t,adult('boarder','Boarder'),adult('other','Other')]
        for a in people:a['location']='hall';a['body'].update(rest=1.,nutrition=.95)
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':c['source_ref'],'positions':[],'rules':[
            {'id':'station-practice','operation':'PRACTICE','location':'hall','source_ref':c['source_ref'],'effective_from':0,'effective_until':None,
             'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':c['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
        admit_authored_structural_history(w,{a['id'] for a in people},spec)
        r.ledger.initialize(w,people,source_seals=[('hall_charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':c})])
        for a in people:
            if self.w(r)['positions'][a['id']]!='hall':self.act(r,a['id'],'MOVE',object_ref='hall')

    def w(self,r):return r.ledger.world()[1]
    def act(self,r,a,op,status='PERFORMED',**kw):
        out=r.step(a,requested_action=op,**kw);self.assertEqual(out['status'],status,out);return out
    def gate(self,w,a='nadia'):return evaluate_material_conjunction(w,a,'hall','PRACTICE')['decision']
    def rows(self,w):return [x for x in w['positioned_material_records'] if x['kind']==PRACTICE_OPENING_KIND]
    def make(self,r,worker):
        before=set(self.w(r)['material_objects']);stock=self.w(r)['sites']['hall']['stock']
        self.act(r,worker,'MAKE_OBJECT');w=self.w(r)
        self.assertEqual(w['sites']['hall']['stock'],stock-2)
        ref,=set(w['material_objects'])-before
        self.assertEqual((w['material_objects'][ref]['maker'],w['material_objects'][ref]['owner']),(worker,'hall_board'))
        return ref
    def sing(self,r,a,ref,status='PERFORMED'):
        return self.act(r,a,'SING',status,target='teacher',object_ref=ref)

    def test_actual_station_succession_and_capacity_conservation(self):
        for adapt in (True,False):
            with self.subTest(adapt=adapt),tempfile.TemporaryDirectory() as d:
                db=Path(d)/'life';control={'support':'MAKE_SPACE'};r=self.runtime(db,control)
                try:
                    self.initialize(r,adapt)
                    first=self.make(r,'teacher')
                    self.act(r,'nadia','INSPECT',object_ref=first)
                    self.sing(r,'nadia',first)
                    original,=deepcopy(self.rows(self.w(r)))
                    self.assertEqual(self.gate(self.w(r)),'PERMITTED_BY_ALL_RULES')
                    self.act(r,'nadia','PRACTICE')
                    # Another person really produces and repairs a different
                    # station. Nothing about this changes Nadia's assignment.
                    second=self.make(r,'boarder')
                    self.assertEqual(self.w(r)['sites']['hall']['stock'],4)
                    self.assertEqual(self.rows(self.w(r)),[original])
                    self.act(r,'other','INSPECT',object_ref=second)
                    self.sing(r,'other',second)
                    self.assertEqual(self.gate(self.w(r),'other'),'BLOCKED')
                    # Same wear owner as ordinary-life compression; no
                    # hand-authored failed condition or skipped time.
                    w=self.w(r);until=temporal_material_gate_boundaries(w,'nadia','hall','PRACTICE',w['clock'],w['clock']+30)
                    boundary=next(x['at'] for x in until if x['after_decision']=='BLOCKED')
                    r.background(boundary-w['clock'],[])
                    self.assertEqual(self.gate(self.w(r)),'BLOCKED')
                    self.assertLess(self.w(r)['material_objects'][second]['condition'],.55)
                    for a in ('nadia','teacher','other'):self.act(r,a,'REST')
                    before=r.ledger.actor('nadia')[1]['body']['motor']
                    self.act(r,'nadia','PRACTICE','BLOCKED')
                    # A foreign inspection, actual joint song, or a refusal
                    # cannot substitute for the learner's own encounter and
                    # the separate contribution of the institutional Other.
                    self.sing(r,'nadia',second)
                    self.assertEqual(self.rows(self.w(r)),[original])
                    self.act(r,'nadia','INSPECT',object_ref=second)
                    # Even actual own inspection plus cooperation cannot
                    # constitute an adequate substitute from worn matter.
                    self.sing(r,'nadia',second)
                    self.assertEqual(self.rows(self.w(r)),[original])
                    self.act(r,'boarder','REPAIR',object_ref=second)
                    self.assertEqual(self.w(r)['sites']['hall']['stock'],3)
                    self.assertGreater(self.w(r)['material_objects'][second]['condition'],.55)
                    self.assertEqual(self.gate(self.w(r)),'BLOCKED')
                    control['support']='REFUSE';self.sing(r,'nadia',second,'PARTIAL')
                    self.assertEqual(self.rows(self.w(r)),[original])
                    control['support']='MAKE_SPACE';self.sing(r,'nadia',second)
                    rows=self.rows(self.w(r));self.assertEqual(rows[0],original)
                    self.assertEqual(len(rows),2 if adapt else 1)
                    self.assertEqual(self.gate(self.w(r)),'PERMITTED_BY_ALL_RULES' if adapt else 'BLOCKED')
                    if adapt:
                        successor=rows[1]
                        self.assertEqual(successor['replaces_opening_ref'],original['id'])
                        self.assertEqual(successor['effective_until'],original['effective_until'])
                        self.assertEqual(successor['station_object_ref'],second)
                        self.assertEqual(self.gate({**self.w(r),'clock':successor['effective_from']-1}),'BLOCKED')
                        # Tampering with provenance is refused, not a silent
                        # extra place or a restoration of the superseded station.
                        for mode in ('remove','change_parent','extend','duplicate'):
                            bad=deepcopy(self.w(r));rr=self.rows(bad)
                            if mode=='remove':bad['positioned_material_records'].remove(rr[1])
                            elif mode=='change_parent':rr[1]['replaces_opening_ref']='foreign'
                            elif mode=='extend':rr[1]['effective_until']+=1
                            else:bad['positioned_material_records'].append(deepcopy(rr[1]))
                            snap=deepcopy(bad)
                            with self.assertRaisesRegex(ValueError,'PRACTICE_OPENING_'):self.gate(bad)
                            self.assertEqual(bad,snap)
                    self.act(r,'nadia','PRACTICE','PERFORMED' if adapt else 'BLOCKED')
                    after=r.ledger.actor('nadia')[1]['body']['motor']
                    self.assertAlmostEqual(after-before,.008 if adapt else 0.)
                    self.assertEqual(self.gate(self.w(r),'other'),'BLOCKED')
                    # Independent old-station repair is a legitimate alternative
                    # in the fixed charter; it must not undo the new assignment.
                    self.act(r,'boarder','REPAIR',object_ref=first)
                    self.assertEqual(self.gate(self.w(r)),'PERMITTED_BY_ALL_RULES')
                    actual=self.rows(self.w(r))
                    self.assertEqual(actual,rows)
                    if adapt:
                        gate=evaluate_material_conjunction(self.w(r),'nadia','hall','PRACTICE')
                        self.assertIn(successor['id'],gate['readset']);self.assertNotIn(original['id'],gate['readset'])
                    snap=(r.ledger.world(),r.ledger.actors());r.close();r=self.runtime(db,control)
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    # Continued ordinary exercise uses the actual new station
                    # or restored old station, with no psychic update inferred.
                    start=self.w(r)['clock'];source=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','start_clock':start,'end_clock':start+2,'max_hours_per_active_day':1.,'description':'ordinary station practice'})['source_ref']
                    p={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','source_ref':source,'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE','hours_per_active_day':1.,'provisional_exposure_fraction':1.}
                    period=r.background(2,[p])['period'];self.assertTrue(period['supported_practice_doses'])
                    while self.w(r)['clock']<=original['effective_until']:self.act(r,'teacher','REST')
                    self.assertEqual(self.gate(self.w(r)),'BLOCKED');self.assertEqual(self.gate(self.w(r),'other'),'BLOCKED')
                    self.act(r,'other','REST');self.sing(r,'other',second)
                    self.assertEqual(self.gate(self.w(r),'other'),'PERMITTED_BY_ALL_RULES')
                    self.assertEqual(self.rows(self.w(r))[-1]['actor'],'other')
                    self.assertTrue(r.verify()['valid'])
                    print('H28',adapt,'motor',before,after,'initial tenure',original['effective_from'],original['effective_until'],'station records',len(self.rows(self.w(r))),flush=True)
                finally:r.close()

    def test_charter_reassignment_needs_finite_material_place(self):
        for omitted in ('concurrent_places','material_minimum_condition'):
            w=blank_world();c={'id':'hall:practice','source_ref':'fiction:invalid','duration_ticks':20,'concurrent_places':1,'material_minimum_condition':.5,'reassign_station_within_place':True};c.pop(omitted)
            w['institutions']['hall_board']['practice_opening_procedure']=c
            from um_sorok_organism.institutional_reproduction import practice_opening_predicate
            with self.assertRaisesRegex(ValueError,'PRACTICE_OPENING_UNQUALIFIED_CHARTER'):
                practice_opening_predicate(w,'nadia','hall',{'procedure_ref':c['id']})

if __name__=='__main__':unittest.main()
