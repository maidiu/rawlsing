"""M1 FAC26: positive determination with continuing direct countercurrents."""
import copy
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world


class ContradictoryCoenactment(unittest.TestCase):
    def arm(self,db,mode,material=False,plural=False,delayed=False,mediated_only=False):
        op='INSPECT' if material else 'SING'
        sign_kind='performed_'+op.lower()
        stage={'new':not material,'act':'WAIT','acquire':3 if plural else 1,'direct':False,'extra':False,'counter':False};offers=[]
        objects=[];revision_offers=[];revision_target=[];association_offers=[]
        def bound_options(p):
            return [a for o in p['options'] if o['action']==op for a in o.get('practical_alternatives',[])
                    if a.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE']
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if stage['act']=='JOINT':
                    rows=[r for o in p['options'] for r in o.get('relational_coenactments',[])]
                    if material:
                        self.assertEqual({r['practical_binding']['material_object_ref'] for r in rows},set(objects))
                        row=next(r for r in rows if r['practical_binding']['material_object_ref']==objects[0])
                        if mode=='wrong_object':
                            other=next(r for r in rows if r['practical_binding']['material_object_ref']==objects[1])
                            return {'task':task,'action':op,'relational_coenactment_ref':row['id'],
                                    'practical_option_id':other['option_ref']}
                    else:row=rows[0]
                    self.assertEqual([g['form_ref'] for g in row['retained_opposition']],['song-caution'])
                    if mediated_only:
                        self.assertEqual(row['determination_mode'],'MEDIATED_WITHOUT_DIRECT_APPROACH')
                        self.assertNotIn('direct_form_ref',row)
                        self.assertNotIn('additional_direct_grounds',row)
                        self.assertTrue(all(ref.startswith('motif:') for ref in row['support_refs']))
                    else:self.assertEqual([g['form_ref'] for g in row['additional_direct_grounds']],['song-joy'])
                    if plural:
                        self.assertEqual(len(row['additional_mediated_grounds']),1)
                        self.assertEqual(len(row['retained_mediated_opposition']),1)
                        self.assertEqual(row['retained_mediated_opposition'][0]['mediated_current']['polarity'],'WITHHOLD')
                        self.assertEqual(len(row['support_refs']),2 if mediated_only else 4)
                    self.assertTrue(row['semantic_selection_only'])
                    self.assertTrue(row['contradiction_not_resolved_by_positive_joint_course'])
                    from um_sorok_organism.psychodynamics import choose_relational_coenactment
                    self.assertIsNone(choose_relational_coenactment(p['options'],p['actor']['body']))
                    if mode in ('revise','decline_revision','forge_revision'):
                        revision_target[:]=[row['motif_ref']]
                    if mode=='unattributed':
                        return {'task':task,'action':op,**({'practical_option_id':row['option_ref']} if material else {})}
                    return {'task':task,'action':op,'relational_coenactment_ref':row['id'],'practical_option_id':row['option_ref']}
                if stage['act']=='LATER':
                    return {'task':task,'action':'REST' if any('new-rest' in o.get('basis',[]) for o in p['options'] if o['action']=='REST') else 'WAIT'}
                if material and stage['act']==op:
                    choice=next(a for a in bound_options(p) if a['world_request']['material_object_ref']==objects[0])
                    return {'task':task,'action':op,'practical_option_id':choice['option_id']}
                return {'task':task,'action':stage['act']}
            if task!='development':raise AssertionError(task)
            if material and (not objects or p.get('experience',{}).get('actor')!='a'):
                return {'task':task,'candidates':[]}
            if stage['new']:
                stage['new']=False
                return {'task':task,'candidates':[
                    *[{'kind':'ADD_FORM','form':{'id':fid,'kind':'PRACTICE','content':fid,'cues':['never_current'],
                    'always_recruitable':True,'enables':[op],'strength':.05,'scope':{'locations':['home']}}} for fid in ('care','avoid')],
                    {'kind':'LINK_FORMS','source':'care','target':'avoid','relation':'INHIBITS'}]}
            rows=p.get('historically_possible_coactivation_motifs',[])
            if rows and stage['acquire']:
                # Distinct actual later receipts can reorganize overlapping
                # historical forms differently, without a scalar vote.
                index=(3 if plural else 1)-stage['acquire'];stage['acquire']-=1
                relation,polarity=[('SUPPORTS','APPROACH'),('INTERPRETS_THROUGH','APPROACH'),('CONFLICTS_WITH','WITHHOLD')][index]
                return {'task':task,'candidates':[{'kind':'ACQUIRE_RELATIONAL_MOTIF','coactivation_basis_ref':rows[0]['id'],
                    'motif':{'source_forms':['avoid','care'],'locations':['home'],'cue_terms':[],
                        'effects':[{'kind':'RELATION_MEDIATION','source':'avoid','target':'care','relation':relation,'mediated_action':op,'polarity':polarity}]}}]}
            if stage['direct']:
                stage['direct']=False;e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']==sign_kind)
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'song-joy','kind':'TENSION','content':'The activity is worth continuing.','cues':[sign_kind],'enables':[op],'strength':.05,'scope':{'locations':['home']},
                    'tendencies':[{'action':op,'polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]}
            if stage['extra'] or stage['counter']:
                extra=stage['extra'];stage['extra']=stage['counter']=False
                e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']==sign_kind)
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{
                    'id':'song-curiosity' if extra else 'song-caution','kind':'TENSION',
                    'content':'Another way to inhabit the song.' if extra else 'Being heard also makes this uncomfortable.',
                    'cues':[sign_kind],'enables':[op],'strength':.05,'scope':{'locations':['home']},
                    'tendencies':[{'action':op,'polarity':'APPROACH' if extra else 'WITHHOLD'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]}
            if stage['act']=='JOINT' and mode in ('revise','decline_revision','forge_revision'):
                rows=[q for q in p.get('historically_possible_coactivation_revisions',[])
                      if 'elected_contradiction_receipt' in q['basis']]
                revision_offers.extend(copy.deepcopy(rows))
                self.assertEqual(len(rows),3)
                if mode!='decline_revision':
                    q,=[q for q in rows if q['basis']['motif_ref']==revision_target[0]]
                    return {'task':task,'candidates':[{'kind':'REORGANIZE_RELATIONAL_MOTIF',
                        'motif_id':revision_target[0],
                        'coactivation_revision_basis_ref':'invented' if mode=='forge_revision' else q['basis_ref'],
                        'new_relation':'COMPETES','new_polarity':'WITHHOLD'}]}
            if stage.get('associate'):
                rows=p.get('historically_possible_coenactment_associations',[])
                association_offers.extend(copy.deepcopy(rows))
                q,=[q for q in rows if q['target_form_ref']=='new-rest']
                if mode=='decline_association':return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'ACQUIRE_RELATIONAL_MOTIF',
                    'coenactment_association_basis_ref':'invented' if mode=='forge_association' else q['id'],
                    'motif':{'source_forms':q['source_form_refs'],'locations':[q['location']],
                             'cue_terms':[],'effects':[{'kind':'RECRUIT_FORM','target_form':'new-rest'}]}}]}
            if stage['act']=='REST':
                rows=p.get('historically_possible_coenactment_formations',[]);offers.extend(copy.deepcopy(rows))
                if rows and mode not in ('abstain','unattributed'):
                    r=rows[0];e=p['experience'];return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'new-rest','kind':'PRACTICE','content':'A quiet pause can continue the pleasure of the activity.','cues':['performed_rest'],'enables':['REST'],'scope':{'locations':['home']}},
                        'formation_basis':{'experience_ref':e['ref'],'cue_refs':[r['current_sign_ref']],'prior_episode_refs':[r['prior_episode_ref']],'source_form_refs':[],
                        'coenactment_formation_basis_ref':'invented' if mode=='forge' else r['id']}}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(db,semantic=svc)
        try:
            a=adult('a','A');a['body'].update(rest=.99,nutrition=.99,comfort=.99)
            if material:
                b=adult('b','B');b['body'].update(rest=.99,nutrition=.99,comfort=.99)
                rt.ledger.initialize(blank_world(),[a,b])
                for _ in range(2):
                    self.assertEqual(rt.step('b',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
                objects.extend(sorted(rt.ledger.world()[1]['material_objects']))
                self.assertEqual(len(objects),2)
                stage['new']=True
            else:rt.ledger.initialize(blank_world(),[a])
            rt.step('a');rt.step('a');rt.step('a')
            if plural:
                rt.step('a');rt.step('a')
                acquired=rt.ledger.actor('a')[1]['relational_motifs']
                self.assertEqual(len(acquired),3)
                self.assertEqual(len({q['origin'][0] for q in acquired}),3)
            if not mediated_only:
                stage.update(act=op,direct=True);rt.step('a')
                stage['extra']=True;rt.step('a')
            else:stage['act']=op
            stage['counter']=True;rt.step('a')
            stage['act']='JOINT'
            if mode=='wrong_object':
                before=rt.ledger.actor('a');world=rt.ledger.world()
                with self.assertRaisesRegex(ValueError,'OPERATIVE_UNQUALIFIED_RELATIONAL_COENACTMENT_OPTION'):
                    rt.step('a')
                self.assertEqual(rt.ledger.actor('a'),before);self.assertEqual(rt.ledger.world(),world)
                return
            if mode=='forge_revision':
                before=rt.ledger.actor('a');world=rt.ledger.world()
                with self.assertRaisesRegex(InvalidDevelopment,'COACTIVATION_REVISION_UNISSUED'):
                    rt.step('a')
                self.assertEqual(rt.ledger.actor('a'),before);self.assertEqual(rt.ledger.world(),world)
                return
            self.assertEqual(rt.step('a')['attempt'],op)
            actor=rt.ledger.actor('a')[1];witness=actor['evidence_paths'][-1]['pre_world_operative_policy_witness_analytic_only']
            if mode in ('revise','decline_revision'):
                from um_sorok_organism.relational_metabolism import project_coactivation_motif
                self.assertEqual(len(revision_offers),3)
                m,=[m for m in actor['relational_motifs'] if m['id']==revision_target[0]]
                q=project_coactivation_motif(actor,m)
                self.assertEqual(q['effects'][0]['polarity'],'WITHHOLD' if mode=='revise' else 'APPROACH')
                if mode=='revise':
                    rev,=q['coactivation_effect_revisions']
                    self.assertEqual(rev['basis']['previous_effect']['polarity'],'APPROACH')
                    self.assertEqual(rev['basis']['elected_contradiction_receipt']['coenactment_ref'],
                                     witness['relational_coenactment']['id'])
                    # The actual subsequent psychodynamic consumer changes,
                    # rather than merely storing a revised interpretation.
                    world=rt.ledger.world()[1]
                    situated=compose(materialize(actor,world),actor_access(actor,world))
                    currents=[c for c in situated.currents if c.get('kind')=='RELATIONALLY_MEDIATED_ACTION_CURRENT'
                              and c.get('motif_ref')==m['id'] and c.get('action')==op]
                    self.assertEqual([c['polarity'] for c in currents],['WITHHOLD'])
                    cut=copy.deepcopy(actor)
                    path=next(p for p in cut['evidence_paths'] if p['event']==rev['basis']['event_ref'])
                    path.pop('pre_world_operative_policy_witness_analytic_only')
                    projected=project_coactivation_motif(cut,next(x for x in cut['relational_motifs'] if x['id']==m['id']))
                    self.assertEqual(projected['effects'][0]['polarity'],'APPROACH')
                    self.assertFalse(projected['coactivation_effect_revisions'])
            if mode!='unattributed':
                selected=witness['relational_coenactment']
                expected=['song-caution']
                if plural:expected.append('motif:'+selected['retained_mediated_opposition'][0]['motif_ref'])
                self.assertEqual(witness['retained_countercurrent_refs'],sorted(expected))
                if mediated_only:
                    self.assertEqual(selected['determination_mode'],'MEDIATED_WITHOUT_DIRECT_APPROACH')
                    self.assertTrue(all(ref.startswith('motif:') for ref in witness['recruited_ground_refs_at_choice']))
                else:self.assertEqual(witness['relational_coenactment']['additional_direct_grounds'][0]['form_ref'],'song-joy')
            else:self.assertNotIn('relational_coenactment',witness)
            if delayed:
                stage['act']='WAIT'
                for _ in range(66):self.assertEqual(rt.step('a')['attempt'],'WAIT')
            old=rt.ledger.actor('a')[1];w=rt.ledger.world()[1];stage['act']='REST'
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_COENACTMENT_FORMATION_SOURCE'):rt.step('a')
                self.assertEqual(rt.ledger.actor('a')[1],old);self.assertEqual(rt.ledger.world()[1],w);return
            self.assertEqual(rt.step('a')['status'],'PERFORMED');a=rt.ledger.actor('a')[1];w=rt.ledger.world()[1]
            self.assertEqual(bool(offers),mode!='unattributed');formed=mode in ('admit','revise','decline_revision','associate','decline_association','forge_association');self.assertEqual('new-rest' in a['forms'],formed)
            if formed:
                f=a['forms']['new-rest'];b=f['historical_formation']['coenactment_formation_basis'];self.assertTrue(historical_form_standing(a,f))
                for field,ref in [('lived_genesis_episodes',b['prior_episode_ref']),('lived_genesis_episodes',b['receiving_episode_ref']),('relational_motifs',b['motif_ref'])]:
                    cut=copy.deepcopy(a);cut[field]=[q for q in cut[field] if q['id']!=ref];self.assertFalse(historical_form_standing(cut,f))
                if mediated_only:
                    self.assertEqual(b['determination_mode'],'MEDIATED_WITHOUT_DIRECT_APPROACH')
                    self.assertNotIn('direct_form_ref',b)
                    self.assertFalse({'song-joy','song-curiosity'}&set(a['forms']))
                    for source in ('care','avoid'):
                        cut=copy.deepcopy(a);cut['forms'].pop(source)
                        self.assertFalse(historical_form_standing(cut,f))
                else:
                    cut=copy.deepcopy(a);cut['forms'].pop(b['direct_form_ref']);self.assertFalse(historical_form_standing(cut,f))
                cut=copy.deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if (p.get('pre_world_operative_policy_witness_analytic_only') or {}).get('relational_coenactment',{}).get('id')!=b['coenactment_ref']];self.assertFalse(historical_form_standing(cut,f))
                for ref in (('song-caution',) if mediated_only else ('song-joy','song-caution')):
                    cut=copy.deepcopy(a);cut['forms'].pop(ref)
                    self.assertFalse(historical_form_standing(cut,f))
                self.assertEqual(a['relational_motifs'],old['relational_motifs'])
                if plural:
                    for ground in b['additional_mediated_grounds']+b['retained_mediated_opposition']:
                        mid=ground['motif_ref']
                        cut=copy.deepcopy(a);cut['relational_motifs']=[q for q in cut['relational_motifs'] if q['id']!=mid]
                        self.assertFalse(historical_form_standing(cut,f))
                        cut=copy.deepcopy(a)
                        path=next(p for p in cut['evidence_paths'] if (p.get('pre_world_operative_policy_witness_analytic_only') or {}).get('relational_coenactment',{}).get('id')==b['coenactment_ref'])
                        receipt=path['situated_coactivation_analytic_only']
                        receipt['operative_mediations']=[q for q in receipt['operative_mediations'] if q['motif_ref']!=mid]
                        from um_sorok_organism.types import stable_id
                        receipt['id']=stable_id('situated_coactivation',{k:v for k,v in receipt.items() if k!='id'})
                        self.assertFalse(historical_form_standing(cut,f))
                if material:
                    material_receipt=b['particular_material_receipt']
                    self.assertEqual(material_receipt['material_object_ref'],objects[0])
                    cut=copy.deepcopy(a)
                    cut['object_encounters']=[q for q in cut['object_encounters'] if q['id']!=material_receipt['encounter_ref']]
                    self.assertFalse(historical_form_standing(cut,f))
                    forged=copy.deepcopy(a)
                    for q in forged['object_encounters']:
                        if q['id']==material_receipt['encounter_ref']:q['material_object_ref']=objects[1]
                    self.assertFalse(historical_form_standing(forged,f))
            if mode in ('associate','decline_association','forge_association'):
                # Let the actual receiving sign expire. The target must be
                # absent before a new associative course is even offered.
                stage['act']='WAIT'
                for _ in range(8):rt.step('a')
                a=rt.ledger.actor('a')[1];world=rt.ledger.world()[1]
                pre=compose(materialize(a,world),actor_access(a,world))
                self.assertNotIn('new-rest',{q['id'] for q in pre.recruited})
                stage.update(act=op,associate=True)
                if mode=='forge_association':
                    before=rt.ledger.actor('a');world=rt.ledger.world()
                    with self.assertRaisesRegex(InvalidDevelopment,'COENACTMENT_ASSOCIATION_UNQUALIFIED'):
                        rt.step('a')
                    self.assertEqual(rt.ledger.actor('a'),before);self.assertEqual(rt.ledger.world(),world)
                    return
                self.assertEqual(rt.step('a')['status'],'PERFORMED')
                stage['associate']=False
                self.assertEqual(len(association_offers),1)
                a=rt.ledger.actor('a')[1];world=rt.ledger.world()[1]
                routes=[m for m in a['relational_motifs'] if 'coenactment_association_origin' in m]
                self.assertEqual(len(routes),int(mode=='associate'))
                after=compose(materialize(a,world),actor_access(a,world))
                self.assertEqual('new-rest' in {q['id'] for q in after.recruited},mode=='associate')
                if routes:
                    route=routes[0];origin=route['coenactment_association_origin']
                    self.assertEqual([q['motif_ref'] for q in after.currents if q.get('kind')=='HISTORICALLY_RECRUITED_VIA_MOTIF'
                                      and q.get('ref')=='new-rest'],[route['id']])
                    from um_sorok_organism.relational_metabolism import project_coenactment_association
                    self.assertIsNotNone(project_coenactment_association(a,route))
                    self.assertIn(origin['current_receipt_ref'],after.readset)
                    self.assertIn(origin['coenactment_ref'],after.readset)
                    # The acquired route remains standing but cannot revive
                    # a lifecycle-dormant or bodily ineligible target.
                    cut=copy.deepcopy(a);cut['forms']['new-rest']['lifecycle']='DORMANT'
                    self.assertIsNotNone(project_coenactment_association(cut,route))
                    self.assertNotIn('new-rest',{q['id'] for q in compose(materialize(cut,world),actor_access(cut,world)).recruited})
                    cut=copy.deepcopy(a);cut['forms']['new-rest']['body_min']=1.0;cut['body']['motor']=.5
                    self.assertIsNotNone(project_coenactment_association(cut,route))
                    self.assertNotIn('new-rest',{q['id'] for q in compose(materialize(cut,world),actor_access(cut,world)).recruited})
                    cut=copy.deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('event')!=origin['current_event_ref']]
                    self.assertIsNone(project_coenactment_association(cut,route))
                    cut=copy.deepcopy(a);cut['relational_motifs']=[m for m in cut['relational_motifs'] if m['id']!=route['id']]
                    self.assertTrue(historical_form_standing(cut,cut['forms']['new-rest']))
                    self.assertNotIn('new-rest',{q['id'] for q in compose(materialize(cut,world),actor_access(cut,world)).recruited})
                formed=mode=='associate'  # next practical recruitment, not form existence
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        stage['act']='LATER';cold=ConstitutiveRuntime(db,semantic=svc)
        try:
            r=cold.step('a');self.assertEqual(r['attempt'],'REST' if formed else 'WAIT');self.assertEqual(r['status'],'PERFORMED');self.assertTrue(cold.verify()['valid'])
        finally:cold.close()

    def test_joint_exercise_becomes_optional_new_formation(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','unattributed','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode)

    def test_particular_material_election_and_later_formation(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','unattributed','forge','wrong_object'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode,material=True)

    def test_plural_mediations_and_retained_indirect_opposition(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('admit','abstain','unattributed','forge'):
                with self.subTest(mode=mode):self.arm(str(Path(d)/(mode+'.db')),mode,plural=True)

    def test_old_plural_conjunction_can_still_become_new_formation(self):
        with tempfile.TemporaryDirectory() as d:
            self.arm(str(Path(d)/'old.db'),'admit',plural=True,delayed=True)

    def test_relational_organization_itself_determines_approach(self):
        with tempfile.TemporaryDirectory() as d:
            for plural in (False,True):
                for mode in ('admit','abstain','unattributed','forge'):
                    with self.subTest(mode=mode,plural=plural):
                        self.arm(str(Path(d)/(str(plural)+mode+'.db')),mode,plural=plural,mediated_only=True)

    def test_elected_contradiction_can_reorganize_one_mediation(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('revise','decline_revision','forge_revision'):
                with self.subTest(mode=mode):
                    self.arm(str(Path(d)/(mode+'.db')),mode,plural=True,mediated_only=True)

    def test_lived_conjunction_can_acquire_new_associative_recruitment(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('associate','decline_association','forge_association'):
                with self.subTest(mode=mode):
                    self.arm(str(Path(d)/(mode+'.db')),mode,plural=True,mediated_only=True)
