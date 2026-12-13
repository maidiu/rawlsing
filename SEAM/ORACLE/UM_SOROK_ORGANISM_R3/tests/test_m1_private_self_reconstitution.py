"""Native private self-object: own performed histories, actual WAIT, fallible language."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.historical_self_organization import project_qualified_self_model
from um_sorok_organism.reflective_regulation import offer_private_comparisons
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.expectation_afterlife import lived_affect_standing

FOUNDING='I sat down at home and felt that this interval was mine.'
OTHER='I rested in the workshop after a demanding morning.'
CLAIM='I should reserve my quiet moments for myself.'
PRODUCT='Perhaps my quiet is not always something to guard.'
ADDRESS_MEMORY='I remember B saying we can sit together.'
REMOTE_PRODUCT='Even while I am doing something on my own, that company matters to me.'


class PrivateSelfReconstitution(unittest.TestCase):
    def arm(self,db,mode):
        social=mode.startswith('social_')
        ctl={'stage':'origin','source':None,'self':None,'offers':[],'affect_offers':[],'affect':None,'expressions':0,'social_offers':[],'social_affect_offers':[],'social_affect':None,'social_mediation_offers':[],'remote_offers':[]}
        def policy(task,p):
            stage=ctl['stage']
            if task=='expression':
                if p.get('expression_phase')=='PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT':
                    ctl['expressions']+=1
                    if stage=='remote_compare':
                        self.assertEqual(set(p['actor_accessible']['selected_remembered_contents']),
                            {ADDRESS_MEMORY,OTHER if mode=='social_remote_present' else FOUNDING})
                        return {'task':task,'private_self_language':REMOTE_PRODUCT}
                    self.assertEqual(set(p['actor_accessible']['selected_remembered_contents']),{FOUNDING,OTHER})
                    self.assertNotIn(CLAIM,canonical(p))
                    return {'task':task,'private_self_language':None if mode in ('silence','silence_bypass') else PRODUCT}
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                    if stage=='own_address':
                        self.assertEqual(p['actor_accessible']['selected_remembered_articulation'],PRODUCT)
                        return {'task':task,'speech':'I would like a little more company sometimes.'}
                    return {'task':task,'speech':'We can sit together if you like.'}
                self.assertNotIn(PRODUCT,canonical(p))
                return {'task':task,'surface':'An ordinary interval.'}
            aid=p.get('actor',{}).get('id')
            if task=='actor_attempt' and stage in ('own_address','other_address'):
                other='b' if stage=='own_address' else 'a'
                rows=[q for q in p.get('addressed_lexical_options',[]) if
                    q['world_request'].get('addressed_party_ref')==other and q.get('project_id') is None]
                if stage=='other_address' and mode=='social_unaddressed':
                    return {'task':task,'action':'SPEAK','speech_intent':'Say something without an address.'}
                self.assertEqual(len(rows),1,rows)
                if stage=='own_address':
                    sources=p.get('private_language_speech_options',[])
                    chosen=[q for q in sources if q.get('remembered_content')==PRODUCT]
                    self.assertEqual(len(chosen),1)
                    return {'task':task,'practical_option_id':rows[0]['option_id'],
                            'speech_private_product_id':chosen[0]['option_id']}
                return {'task':task,'practical_option_id':rows[0]['option_id'],'speech_intent':'Offer company.'}
            if aid!='a':
                return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if stage=='remote_compare':
                    options=p.get('private_comparison_options',[])
                    target=[q for q in options if q.get('lived_affect_object',{}).get('form_ref')==ctl['social_affect']
                            and q.get('received_event_memory')]
                    companion=OTHER if mode=='social_remote_present' else FOUNDING
                    plain=[q for q in options if q.get('remembered_content_hypothesis')==companion
                        and q.get('affect_ref') is None and not any(k in q for k in (
                            'operative_self_object','lived_affect_object','relation_object','affective_motif_object','material_investment_object'))]
                    self.assertEqual((len(target),len(plain)),(1,1))
                    from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
                    response={'task':task,'selection':{'roster':'private_comparison_options',
                        'index':options.index(target[0]),'companion_index':options.index(plain[0])}}
                    if mode=='social_remote_legacy':response['private_rehearsal_content']=REMOTE_PRODUCT
                    else:response['private_rehearsal_realization']='ACTOR_LIMITED_SELF_LANGUAGE'
                    return expand_actor_attempt_selection(p,response)
                if stage=='compare':
                    options=p.get('private_comparison_options',[])
                    target=[q for q in options if q.get('operative_self_object',{}).get('self_ref')==ctl['self']]
                    plain=[q for q in options if q.get('remembered_content_hypothesis')==FOUNDING
                        and q.get('affect_ref') is None and 'operative_self_object' not in q]
                    other=[q for q in options if q.get('remembered_content_hypothesis')==OTHER and q.get('affect_ref') is None]
                    self.assertEqual((len(target),len(plain),len(other)),(1,0 if mode=='old' else 1,1))
                    a=plain[0] if mode=='generic' else target[0];b=other[0]
                    from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
                    response={'task':task,'selection':{'roster':'private_comparison_options',
                        'index':options.index(a),'companion_index':options.index(b)}}
                    if mode in ('legacy','legacy_bypass'):response['private_rehearsal_content']=PRODUCT
                    else:response['private_rehearsal_realization']='ACTOR_LIMITED_SELF_LANGUAGE'
                    return expand_actor_attempt_selection(p,response)
                return {'task':task,'action':'REST'}
            self.assertEqual(task,'development')
            e=p['experience'];cs=[]
            if stage=='origin':
                cs=[{'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'REST','orientation_mode':'APPROACH'}]
            elif stage=='self':
                cs=[{'kind':'ACTOR_SELF_MODEL','source_orientation_ref':ctl['source'],
                     'operative_action':'REST','orientation_mode':'APPROACH','claim':CLAIM},
                    {'kind':'MEMORY','content':FOUNDING,'cue_terms':['rest']}]
            elif stage=='filler':
                cs=[{'kind':'MEMORY','content':'Another actual interval '+str(e['clock']),'cue_terms':['rest']}]
            elif stage=='companion':
                cs=[{'kind':'MEMORY','content':OTHER,'cue_terms':['rest']}]
            elif stage=='compare':
                rows=[q for q in p.get('historically_possible_related_self_reconstitutions',[])
                      if 'private_self_revision_basis' in q]
                ctl['offers']=deepcopy(rows)
                if rows and mode not in ('decline','affect_only','bypass') and not social:
                    ix=next(i for i,q in enumerate(p['historically_possible_related_self_reconstitutions'])
                        if q.get('private_self_revision_basis') and q['revision_mode']=='INHIBIT')
                    from um_sorok_organism.inference_handoffs import expand_development_decisions
                    c=expand_development_decisions(p,{'task':'development','decisions':[{
                        'offer':'historically_possible_related_self_reconstitutions','index':ix,'construct':'EXACT','augment':{}}]})['candidates'][0]
                    if mode=='forge':c['private_self_revision_basis']['comparison_digest']='invented'
                    cs=[c]
                if mode in ('bypass','silence_bypass','legacy_bypass'):
                    cs=[{'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION','self_organization_ref':ctl['self'],'revision_mode':'INHIBIT'}]
                affect=p.get('historically_possible_lived_affects',[])
                private=[(i,q) for i,q in enumerate(affect) if q.get('source_kind')=='PRIVATE_SELF_COMPARISON']
                ctl['affect_offers']=deepcopy(private)
                if mode in ('affect_only','both'):
                    self.assertEqual(len(private),1)
                    from um_sorok_organism.inference_handoffs import expand_development_decisions
                    c=expand_development_decisions(p,{'task':'development','decisions':[{
                        'offer':'historically_possible_lived_affects','index':private[0][0],
                        'construct':'LIVED_FORM_AFFECT','augment':{'affect_name':'uneasiness',
                        'personal_sense':'The familiar protection of my own quiet can also feel narrow.',
                        'course_orientation':'WITHHOLD'}}]})['candidates'][0]
                    cs.append(c)
                if social:
                    memory=p.get('historically_possible_private_product_memory')
                    self.assertTrue(memory)
                    cs.append({**memory,'cue_terms':['wait']})
            elif stage=='other_address':
                rows=[q for q in p.get('historically_possible_related_self_reconstitutions',[])
                      if 'addressed_private_self_revision_basis' in q]
                ctl['social_offers']=deepcopy(rows)
                if rows and mode in ('social_accept','social_forge','social_both','social_mediation_inhibited'):
                    c=deepcopy(next(q for q in rows if q['revision_mode']=='INHIBIT'))
                    if mode=='social_forge':c['addressed_private_self_revision_basis']['own_address']['other_ref']='invented'
                    cs=[c]
                affect=p.get('historically_possible_lived_affects',[])
                val=[(i,q) for i,q in enumerate(affect) if q.get('source_kind')=='ADDRESSED_SELF_ENCOUNTER']
                ctl['social_affect_offers']=deepcopy(val)
                if mode in ('social_affect','social_both','social_affect_forge','social_mediation','social_mediation_inhibited','social_mediation_decline','social_mediation_forge') or mode.startswith('social_remote'):
                    self.assertEqual(len(val),1)
                    from um_sorok_organism.inference_handoffs import expand_development_decisions
                    c=expand_development_decisions(p,{'task':task,'decisions':[{
                        'offer':'historically_possible_lived_affects','index':val[0][0],'construct':'LIVED_FORM_AFFECT',
                        'augment':{'affect_name':'anticipatory warmth',
                        'personal_sense':'It matters that I can be in company without guarding every quiet moment.',
                        'course_orientation':'APPROACH'}}]})['candidates'][0]
                    if mode=='social_affect_forge':c['basis']['addressed_self_affect_scope']['other_ref']='c'
                    cs.append(c)
                    if mode.startswith('social_remote'):
                        ref=val[0][1]['current_cue_ref']
                        self.assertTrue(any(q.get('received_event_memory_ref')==ref
                            for q in p.get('historically_possible_received_event_memories',[])))
                        cs.append({'kind':'MEMORY','received_event_memory_ref':ref,
                                   'content':ADDRESS_MEMORY,'cue_terms':['speak']})
            elif stage=='remote_compare':
                vals=[(i,q) for i,q in enumerate(p.get('historically_possible_lived_affects',[]))
                    if 'remembered_addressed_affect_source' in q]
                ctl['remote_offers']=deepcopy(vals)
                if vals and mode!='social_remote_decline':
                    self.assertEqual(len(vals),1)
                    from um_sorok_organism.inference_handoffs import expand_development_decisions
                    c=expand_development_decisions(p,{'task':task,'decisions':[{
                        'offer':'historically_possible_lived_affects','index':vals[0][0],'construct':'LIVED_FORM_AFFECT',
                        'augment':{'affect_name':'longing','personal_sense':'I can miss this company during my own quiet.',
                                   'course_orientation':'APPROACH'}}]})['candidates'][0]
                    if mode=='social_remote_forge':c['basis']['remembered_addressed_affect_scope']['other_ref']='c'
                    cs.append(c)
            elif stage=='social_mediation':
                offers=[q for q in p.get('historically_possible_self_affect_mediations',[])
                        if 'addressed_company' in q['self_affect_mediation_basis']['receipt']]
                ctl['social_mediation_offers']=deepcopy(offers)
                if offers and mode!='social_mediation_decline':
                    ix=next(i for i,q in enumerate(p['historically_possible_self_affect_mediations'])
                        if 'addressed_company' in q['self_affect_mediation_basis']['receipt']
                        and q['orientation_mode']=='WITHHOLD')
                    from um_sorok_organism.inference_handoffs import expand_development_decisions
                    c=expand_development_decisions(p,{'task':task,'decisions':[{
                        'offer':'historically_possible_self_affect_mediations','index':ix,
                        'construct':'EXACT','augment':{}}]})['candidates'][0]
                    if mode=='social_mediation_forge':
                        c['self_affect_mediation_basis']['receipt']['addressed_company']['other_ref']='c'
                    cs.append(c)
            elif stage=='child_affect':
                rows=[q for q in p.get('historically_possible_lived_affects',[])
                    if q.get('object_affect_ref')==ctl['affect'] and q.get('source_kind')=='RECEIVED_SIGN']
                self.assertTrue(rows)
                cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'tenderness',
                     'personal_sense':'There is room for that uneasiness without condemning myself.',
                     'course_orientation':'APPROACH'}]
                mediation=[q for q in p.get('historically_possible_self_affect_mediations',[])
                           if q['orientation_mode']=='WITHHOLD']
                self.assertEqual(len(mediation),1)
                cs.append(mediation[0])
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        rt=reopen()
        def a():return rt.ledger.actor('a')[1]
        def step(op=None,**kw):
            q=rt.step('a',requested_action=op,**kw) if op else rt.step('a')
            self.assertEqual(q['status'],'PERFORMED',str(q));return q
        def snapshot():return rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']
        def selfrow(actor):return next(x for x in actor['self_model']['operative'] if x['id']==ctl['self'])
        def currents():return [q for q in rt.situated('a')['currents'] if q.get('ref')==ctl['self']]
        try:
            actor=adult('a','A');actor['body'].update(rest=.92,nutrition=.95)
            peers=[adult('b','B')]
            if social:
                peers.append(adult('c','C'))
                for peer in peers:
                    peer['forms']['ordinary-speech']={'id':'ordinary-speech','actor':peer['id'],
                        'kind':'PRACTICE','content':'Fictional incumbent speaking practice','enables':['SPEAK'],
                        'origin':['sourcefree-fictional-adult-fixture'],'cues':[],'always_recruitable':True,
                        'scope':{'locations':['workshop']},'access':'tacit','lifecycle':'ACTIVE','strength':.5}
            rt.ledger.initialize(blank_world(),[actor,*peers])
            if social:
                rt.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY',
                    'source_ref':'fictional-social-court','paths':[
                    {'observer':i,'source_actor':j,'location':'workshop','from_clock':0,'through_clock':100,
                     'hearing':not(mode=='social_unheard' and i=='a' and j=='b'),
                     'sound_path':'blocked' if mode=='social_unheard' and i=='a' and j=='b' else 'audible',
                     'visual':True,'light':'lit','sightline':'unobstructed','facing':'source'}
                    for i in ('a','b','c') for j in ('a','b','c') if i!=j]})
            step();ctl['source']=a()['historical_orientations'][0]['id']
            ctl['stage']='self';step();ctl['self']=a()['self_model']['operative'][0]['id']
            self.assertTrue(any(q['polarity']=='APPROACH' for q in currents()))
            ctl['stage']='quiet';step('MOVE',object_ref='workshop')
            self.assertFalse(currents())
            if mode=='old':
                ctl['stage']='filler'
                for _ in range(14):step()
            ctl['stage']='companion';step()
            self.assertTrue(any(q.get('operative_self_object',{}).get('self_ref')==ctl['self']
                for q in offer_private_comparisons(a(),rt.ledger.world()[1]['clock'],'workshop',['WAIT','REST','ORIENT'])))
            ctl['stage']='compare';before=snapshot()
            if mode in ('forge','bypass','silence_bypass','legacy_bypass'):
                expected_error='PRIVATE_SELF_REVISION_UNQUALIFIED' if mode=='forge' else 'PRIVATE_SELF_REVISION_REQUIRES_QUALIFIED_COMPARISON'
                with self.assertRaisesRegex(InvalidDevelopment,expected_error):rt.step('a')
                self.assertEqual(snapshot(),before)
                return
            self.assertEqual(step()['attempt'],'WAIT')
            expected=mode in ('accept','decline','old','affect_only','both') or social
            self.assertEqual(bool(ctl['offers']),expected)
            self.assertEqual(bool(ctl['affect_offers']),expected)
            self.assertEqual(ctl['expressions'],0 if mode=='legacy' else 1)
            aa=a();row=selfrow(aa)
            self.assertEqual([v['mode'] for v in row['revisions']],['INHIBIT'] if mode in ('accept','old','both') else [])
            self.assertEqual(len(aa['historical_orientations']),1)
            self.assertFalse(aa['projects'])
            self.assertFalse(rt.ledger.actor('b')[1]['self_model'].get('operative',[]))
            self.assertFalse(currents())
            vals=[q for q in aa['forms'].values() if q.get('lived_affect',{}).get('basis',{}).get('source_kind')=='PRIVATE_SELF_COMPARISON']
            self.assertEqual(len(vals),int(mode in ('affect_only','both')))
            if vals:
                val=vals[0];ctl['affect']=val['id']
                self.assertEqual(val['scope'],{'locations':['home']})
                self.assertTrue(lived_affect_standing(aa,val))
                self.assertFalse(any(q.get('ref')==val['id'] for q in rt.situated('a')['currents']))
                cut=deepcopy(aa)
                for m in cut['memories']:m['private_rehearsals']=[]
                self.assertFalse(lived_affect_standing(cut,cut['forms'][val['id']]))
            if mode in ('accept','old','both'):
                rev=row['revisions'][0];b=rev['private_self_revision_basis']
                self.assertEqual(b['reflection_location'],'workshop')
                self.assertEqual(b['operative_self_object']['origin_location'],'home')
                self.assertEqual(project_qualified_self_model(aa),aa['self_model'])
                for kind in ('product','founding_memory','companion_memory','private_interval','companion_episode','origin_orientation'):
                    cut=deepcopy(aa)
                    if kind=='product':
                        for m in cut['memories']:m['private_rehearsals']=[q for q in m.get('private_rehearsals',[]) if q['id']!=b['comparison_ref']]
                    elif kind in ('founding_memory','companion_memory'):
                        ref=b['operative_self_object']['founding_memory_ref'] if kind=='founding_memory' else b['companion_memory_ref']
                        cut['memories']=[m for m in cut['memories'] if m['id']!=ref]
                    elif kind=='private_interval':
                        cut['participation_history']=[q for q in cut['participation_history'] if q['event_ref']!=rev['event']]
                    elif kind=='companion_episode':
                        cut['lived_genesis_episodes']=[q for q in cut['lived_genesis_episodes'] if q['id']!=b['companion_witness']['episode_ref']]
                    else:cut['historical_orientations']=[]
                    self.assertEqual(selfrow(cut)['revisions'],row['revisions'])
                    self.assertFalse(project_qualified_self_model(cut)['operative'][0]['revisions'],kind)
            if social:
                ctl['stage']='quiet'
                for peer in ('b','c'):
                    self.assertEqual(rt.step(peer,requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                if mode!='social_no_speech':
                    ctl['stage']='own_address';self.assertEqual(step()['attempt'],'SPEAK')
                    paths=[q for q in a()['evidence_paths'] if any(x['kind']=='OWN_SELECTED_PRIVATE_PRODUCT_ADDRESS'
                            for x in q.get('addressed_self_expression_analytic_only',[]))]
                    self.assertEqual(len(paths),1)
                ctl['stage']='other_address';before=snapshot()
                if mode in ('social_forge','social_affect_forge'):
                    error='ADDRESSED_PRIVATE_SELF_REVISION_UNQUALIFIED' if mode=='social_forge' else 'LIVED_AFFECT_UNISSUED_HISTORY'
                    with self.assertRaisesRegex(InvalidDevelopment,error):rt.step('b')
                    self.assertEqual(snapshot(),before);return
                other='c' if mode=='social_other' else 'b'
                self.assertEqual(rt.step(other)['status'],'PERFORMED')
                self.assertEqual(bool(ctl['social_offers']),mode in ('social_accept','social_decline','social_affect','social_both','social_mediation','social_mediation_inhibited','social_mediation_decline','social_mediation_forge') or mode.startswith('social_remote'))
                self.assertEqual(bool(ctl['social_affect_offers']),bool(ctl['social_offers']))
                aa=a();rr=selfrow(aa)['revisions']
                self.assertEqual([q['mode'] for q in rr],['INHIBIT'] if mode in ('social_accept','social_both','social_mediation_inhibited') else [])
                if rr:
                    basis=rr[0]['addressed_private_self_revision_basis']
                    self.assertEqual(basis['own_address']['other_ref'],'b')
                    self.assertEqual(basis['received_later_address']['other_ref'],'b')
                    self.assertLess(basis['own_address']['clock'],basis['received_later_address']['clock'])
                    self.assertEqual(project_qualified_self_model(aa),aa['self_model'])
                    for part in ('own_address','received_later_address'):
                        cut=deepcopy(aa)
                        for path in cut['evidence_paths']:
                            if path.get('event')==basis[part]['event_ref']:
                                path.pop('addressed_self_expression_analytic_only',None)
                        self.assertFalse(project_qualified_self_model(cut)['operative'][0]['revisions'])
                        self.assertEqual(selfrow(cut)['revisions'],rr)
                vals=[f for f in aa['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='ADDRESSED_SELF_ENCOUNTER']
                self.assertEqual(len(vals),int(mode in ('social_affect','social_both','social_mediation','social_mediation_inhibited','social_mediation_decline','social_mediation_forge') or mode.startswith('social_remote')))
                for val in vals:
                    ctl['social_affect']=val['id']
                    self.assertTrue(lived_affect_standing(aa,val))
                    self.assertEqual(val['scope'],{'locations':['workshop'],'counterpart':'b'})
                    receipt=val['lived_affect']['basis']
                    episode,=[e for e in aa['lived_genesis_episodes']
                               if e['event_ref']==receipt['current_event_ref']
                               and e['experience_ref']==receipt['current_experience_ref']]
                    self.assertIsNone(episode['actor_felt_attempt'])
                    self.assertEqual(episode['received_relief'],{})
                    self.assertEqual(episode['selection_source'],'NO_OWN_SELECTED_ATTEMPT')
                    self.assertEqual([q['sign_ref'] for q in episode['observed_address_receipts']],
                                     [receipt['current_cue_ref']])
                    self.assertEqual([q['other_ref'] for q in episode['observed_address_receipts']],['b'])
                    # No fabricated own participation or generic observed
                    # episode can replace the actual addressed receipt.
                    for cut_kind in ('marker','other','receipt'):
                        severed=deepcopy(aa)
                        e=next(e for e in severed['lived_genesis_episodes'] if e['id']==episode['id'])
                        if cut_kind=='marker':e.pop('observed_address_receipts')
                        elif cut_kind=='other':e['observed_address_receipts'][0]['other_ref']='c'
                        else:
                            for path in severed['evidence_paths']:
                                if path['event']==e['event_ref']:
                                    path.pop('received_event_source_analytic_only',None)
                        self.assertFalse(lived_affect_standing(severed,val),cut_kind)
                    def recruited():return any(q.get('ref')==val['id'] and q.get('directly_recruited') is True
                                               for q in rt.situated('a')['currents'])
                    self.assertTrue(recruited())
                    cut=deepcopy(aa)
                    for path in cut['evidence_paths']:path.pop('addressed_self_expression_analytic_only',None)
                    self.assertFalse(lived_affect_standing(cut,val))
                    ctl['stage']='quiet'
                    self.assertEqual(rt.step('b',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    self.assertFalse(recruited()) # c remains but cannot substitute
                    self.assertEqual(rt.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    self.assertTrue(recruited())
                    if mode.startswith('social_remote'):
                        ctl['stage']='quiet'
                        if mode!='social_remote_present':step('MOVE',object_ref='home')
                        ctl['stage']='remote_compare'
                        if mode=='social_remote_forge':
                            before=snapshot()
                            with self.assertRaisesRegex(InvalidDevelopment,'LIVED_AFFECT_UNISSUED_HISTORY'):rt.step('a')
                            self.assertEqual(snapshot(),before);return
                        self.assertEqual(step()['attempt'],'WAIT')
                        self.assertEqual(bool(ctl['remote_offers']),mode not in ('social_remote_present','social_remote_legacy'))
                        aa=a();new=[q for q in aa['forms'].values() if 'remembered_addressed_affect_source' in q.get('lived_affect',{}).get('basis',{})]
                        self.assertEqual(len(new),int(mode=='social_remote_accept'))
                        for f in new:
                            b=f['lived_affect']['basis'];scope=b['remembered_addressed_affect_scope'];src=b['remembered_addressed_affect_source']
                            self.assertEqual(f['scope'],{'locations':['home']});self.assertEqual(f['lived_affect']['depth'],2)
                            self.assertEqual(scope['other_ref'],'b');self.assertEqual(scope['parent_affect_ref'],val['id'])
                            self.assertEqual(scope['companion_operation'],'REST');self.assertTrue(lived_affect_standing(aa,f))
                            self.assertFalse(selfrow(aa)['revisions']);self.assertFalse(recruited())
                            def remote():return any(q.get('ref')==f['id'] and q.get('directly_recruited') is True for q in rt.situated('a')['currents'])
                            ctl['stage']='quiet';step();self.assertTrue(remote())
                            self.assertEqual(rt.step('b',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                            self.assertFalse(remote())
                            self.assertEqual(rt.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                            step();self.assertTrue(remote())
                            for kind in ('parent','memory','companion','actual_product'):
                                cut=deepcopy(aa)
                                if kind=='parent':cut['forms'].pop(val['id'])
                                elif kind=='memory':cut['memories']=[m for m in cut['memories'] if m['id']!=src['address_memory_ref']]
                                elif kind=='companion':cut['lived_genesis_episodes']=[e for e in cut['lived_genesis_episodes'] if e['id']!=src['companion_episode_ref']]
                                else:
                                    for m in cut['memories']:m['private_rehearsals']=[r for r in m.get('private_rehearsals',[]) if r['id']!=src['comparison_ref']]
                                self.assertFalse(lived_affect_standing(cut,f),kind)
                        ctl['stage']='quiet'
                        if mode!='social_remote_present':
                            step('MOVE',object_ref='workshop');self.assertTrue(recruited())
                    if mode.startswith('social_mediation'):
                        ctl['stage']='social_mediation'
                        # No standing self at workshop. Requested activity
                        # cannot generate an elective historical receipt.
                        step('REST');self.assertFalse(ctl['social_mediation_offers'])
                        if mode=='social_mediation_forge':
                            before=snapshot()
                            with self.assertRaisesRegex(InvalidDevelopment,'SELF_AFFECT_MEDIATION_UNQUALIFIED'):rt.step('a')
                            self.assertEqual(snapshot(),before);return
                        step();self.assertEqual(len(ctl['social_mediation_offers']),3)
                        aa=a();rows=[q for q in aa['historical_orientations'] if q.get('acquisition')=='LIVED_SELF_AFFECT_MEDIATION']
                        self.assertEqual(len(rows),int(mode!='social_mediation_decline'))
                        for med in rows:
                            b=med['self_affect_mediation_basis']['receipt']
                            self.assertEqual(b['addressed_company']['other_ref'],'b')
                            self.assertEqual(b['carriers']['affect_ref'],val['id'])
                            self.assertNotIn('self_polarities',b)
                            self.assertEqual(selfrow(aa)['revisions'],rr)
                            def pressure():return [q for q in rt.situated('a')['currents'] if q.get('ref')==med['id']]
                            self.assertEqual([q['polarity'] for q in pressure()],['WITHHOLD'])
                            ctl['stage']='quiet'
                            self.assertEqual(rt.step('b',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                            self.assertFalse(pressure())
                            self.assertEqual(rt.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                            self.assertTrue(pressure())
                            from um_sorok_organism.historical_private_self import _self_affect_exercise_basis
                            for cut_kind in ('presence','recruitment','affect','source'):
                                cut=deepcopy(aa)
                                if cut_kind=='affect':cut['forms'].pop(val['id'])
                                elif cut_kind=='source':
                                    for path in cut['evidence_paths']:path.pop('addressed_self_expression_analytic_only',None)
                                else:
                                    for path in cut['evidence_paths']:
                                        if path['event']==med['origin_event']:
                                            if cut_kind=='presence':path['received_cue_refs'].remove(b['addressed_company']['presence_sign_ref'])
                                            else:path['pre_event_affective_recruitment_analytic_only']=[]
                                self.assertIsNone(_self_affect_exercise_basis(cut,med['origin_event'],med['origin_experience_ref'],b['id']),cut_kind)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        rt=reopen()
        try:
            ctl['stage']='quiet';step('MOVE',object_ref='home')
            self.assertEqual(bool(currents()),mode not in ('accept','old','both','social_accept','social_both','social_mediation_inhibited'))
            self.assertTrue(any(q.get('ref')==ctl['source'] and q.get('polarity')=='APPROACH'
                for q in rt.situated('a')['currents']))
            if ctl['affect']:
                aa=a();val=aa['forms'][ctl['affect']]
                self.assertTrue(lived_affect_standing(aa,val))
                current=[q for q in rt.situated('a')['currents'] if q.get('ref')==val['id']]
                self.assertEqual(bool(current),mode=='affect_only')
                if mode=='affect_only':
                    self.assertEqual(current[0]['kind'],'LIVED_AFFECT_CURRENT')
                    self.assertEqual(current[0]['orientation'],'WITHHOLD')
                    ctl['stage']='child_affect';step()
                    aa=a();children=[q for q in aa['forms'].values() if q.get('lived_affect',{}).get('basis',{}).get('object_affect_ref')==val['id']]
                    self.assertEqual(len(children),1);child=children[0]
                    self.assertEqual(child['lived_affect']['depth'],2)
                    self.assertEqual(child['scope'],val['scope'])
                    self.assertTrue(lived_affect_standing(aa,child))
                    self.assertFalse(selfrow(aa)['revisions'])
                    rows=[q for q in aa['historical_orientations'] if q.get('acquisition')=='LIVED_SELF_AFFECT_MEDIATION']
                    self.assertEqual(len(rows),1);med=rows[0]
                    view=rt.situated('a')
                    self.assertTrue(any(q.get('ref')==med['id'] and q.get('polarity')=='WITHHOLD' for q in view['currents']))
                    self.assertTrue(any(q.get('action')=='REST' and q.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION'
                        for q in view['candidate_actions']))
                    cut=deepcopy(aa)
                    for m in cut['memories']:m['private_rehearsals']=[]
                    self.assertFalse(lived_affect_standing(cut,cut['forms'][child['id']]))
                    from um_sorok_organism.constitution import materialize,compose,actor_access
                    world=rt.ledger.world()[1]
                    bad=compose(materialize(cut,world),actor_access(cut,world))
                    self.assertFalse(any(q.get('ref')==med['id'] for q in bad.currents))
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_private_self_revision(self):
        for mode in ('accept','decline','legacy','silence','generic','forge','old','affect_only','both','bypass','silence_bypass','legacy_bypass'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_actual_private_articulation_and_later_social_encounter(self):
        for mode in ('social_accept','social_decline','social_forge','social_other',
                     'social_unaddressed','social_unheard','social_no_speech','social_affect','social_both','social_affect_forge','social_mediation','social_mediation_inhibited',
                     'social_mediation_decline','social_mediation_forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)


    def test_remembered_address_and_distinct_own_local_life(self):
        for mode in ('social_remote_accept','social_remote_decline','social_remote_present','social_remote_legacy','social_remote_forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
