"""Actual R66 continuation: exercised acquired inquiry becomes a source of
new expressive purpose and a distinct later reception by another person.
Controlled callbacks, not inferred speaker intent or lexical mastery.
"""
import shutil, unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.cultural_mediation import exercised_cultural_inquiry_sources, SUSPENDED
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment
from test_h21_m2_particular_access import issue_access
from um_sorok_organism.material_conjunction import admit_authored_structural_history
import test_h18_m1_developmental_reconstitution as h18
import test_h19_m1_cross_setting_regulation as h19

class CulturalReciprocity(unittest.TestCase):
    def test_actual_cultural_reciprocity(self):
        h18.DevelopmentalReconstitution().child_course(
            lambda db:h19.CrossSettingRegulation().continue_child(db,self.continuation))

    def continuation(self,base):
        ctl={'stage':'quiet','mode':'admit','offers':[]}
        def policy(task,p):
            who=p.get('actor',{}).get('id');stage=ctl['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if who=='mother':
                    if stage=='return_call' and p.get('requesting_actor')=='nadia':
                        qs=[q for q in p['practical_options'] if q['operation']=='SPEAK' and q.get('project_id')=='revisit-shared-expression']
                        return {'task':task,'practical_option_id':qs[0]['option_id']} if qs else {'task':task,'action':'REFUSE'}
                    if stage in ('inquiry','suspend'):
                        q,=[q for q in p['practical_options'] if q.get('cultural_reference_ref')==ctl['ref'] and q.get('grounds_status')=='ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE']
                        return {'task':task,'practical_option_id':q['option_id']}
                    if stage=='receive':
                        qs=[q for q in p['practical_options'] if q['operation']=='SPEAK' and q.get('project_id')]
                        self.assertTrue(qs,'no speech project');return {'task':task,'practical_option_id':qs[0]['option_id']}
                    if stage=='later':
                        qs=[q for q in p['practical_options'] if q['operation']=='SPEAK' and q.get('project_id')=='revisit-shared-expression']
                        return {'task':task,'practical_option_id':qs[0]['option_id']} if qs else {'task':task,'action':'WAIT'}
                if who=='nadia' and stage=='return_call':
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and q['world_request']['addressed_party_ref']=='mother']
                    return {'task':task,'practical_option_id':q['option_id']}
                if who=='nadia' and stage=='child_receive':return {'task':task,'action':'ORIENT'}
                if who=='nadia' and stage=='child_later':
                    qs=[q for q in p['practical_options'] if q['operation']=='ORIENT' and q.get('project_id')=='listen-again']
                    return {'task':task,'practical_option_id':qs[0]['option_id']} if qs else {'task':task,'action':'WAIT'}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development');cs=[];exp=p['experience']
            if who=='mother' and stage=='receive':
                rows=[q for q in p.get('historically_exercised_cultural_inquiry_sources',[]) if q['reference_ref']==ctl['ref']]
                ctl['offers']=deepcopy(rows)
                self.assertEqual(bool(rows),ctl['mode'] not in ('injected','blocked','independent'))
                if ctl['mode'] in ('admit','forge','independent','child_abstain'):
                    sign,=[q for q in exp['perceived_cues'] if q.get('kind')=='performed_speak' and q.get('source_actor')=='mother']
                    presence,=[q for q in exp['perceived_cues'] if q.get('kind')=='coactor_present' and q.get('source_actor')=='nadia']
                    b={'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']], 'prior_episode_refs':[],'source_form_refs':[]}
                    if ctl['mode']!='independent':b.update(prior_episode_refs=[rows[0]['episode_ref']],exercised_cultural_inquiry_source_ref=rows[0]['id'] if ctl['mode']!='forge' else 'invented')
                    cs=[{'kind':'ADD_FORM','formation_basis':b,'form':{'id':'return-shared-expression','kind':'MEDIATOR','content':'The earlier shared looking becomes a new occasion for expression.','cues':['nadia'],'enables':['SPEAK'],'scope':{'locations':['home']}},'new_undertaking':{'id':'revisit-shared-expression','object':'Make another shared expressive occasion','motive':'Give room to shared attention','means':['SPEAK'],'priority':.8}}]
            if who=='mother' and stage=='suspend':
                cs=p.get('historically_possible_cultural_revisions',[]);self.assertEqual(len(cs),1);self.assertEqual(cs[0]['practice_ref'],ctl['ref'])
            if who=='nadia' and stage=='child_receive' and ctl.get('child_source') and ctl['mode']!='child_abstain':
                sign,=[q for q in exp['perceived_cues'] if q.get('kind')=='performed_orient' and q.get('source_actor')=='nadia']
                presence,=[q for q in exp['perceived_cues'] if q.get('kind')=='coactor_present' and q.get('source_actor')=='mother']
                cs=[{'kind':'ADD_FORM','formation_basis':{'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']], 'prior_episode_refs':[ctl['child_source']],'source_form_refs':[]},'form':{'id':'listen-again-form','kind':'MEDIATOR','content':'Her expression makes listening again possible.','cues':['mother'],'enables':['ORIENT'],'scope':{'locations':['home']}},'new_undertaking':{'id':'listen-again','object':'Return to listening','motive':'Attend again','means':['ORIENT'],'priority':.7}}]
            return {'task':task,'candidates':cs}
        def rt_at(db):return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        r=rt_at(base)
        try:
            old=max(r.ledger.actor('mother')[1]['cultural_reference_practices'],key=lambda x:x['origin_clock'])
            self.assertEqual(old['particular_speaker_ref'],'nadia');ctl.update(ref=old['id'],obj=old['object_ref'])
            self.assertFalse([x for x in exercised_cultural_inquiry_sources(r.ledger.actor('mother')[1],'home',r.ledger.world()[1]['clock']+1) if x['reference_ref']==old['id']])
        finally:r.close()
        for mode in ('admit','abstain','injected','blocked','independent','child_abstain','forge'):
            with self.subTest(mode=mode):
                db=Path(base).with_name('h27-'+mode+'.db');shutil.copyfile(base,db);r=rt_at(db)
                ctl.update(stage='inquiry',mode=mode,offers=[],child_source=None)
                try:
                    if mode=='blocked':
                        now=r.ledger.world()[1]['clock'];issue_access(r,ctl['obj'],'mother',now+5,now+10)
                    inquiry=r.step('mother',requested_action='INSPECT',object_ref=ctl['obj']) if mode in ('injected','independent') else r.step('mother')
                    self.assertEqual(inquiry['status'],'BLOCKED' if mode=='blocked' else 'PERFORMED')
                    ctl['stage']='receive'
                    if mode=='forge':
                        snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                        with self.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_EXERCISED_CULTURAL_INQUIRY_SOURCE'):r.step('mother')
                        self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));continue
                    res=r.step('mother');self.assertEqual((res['attempt'],res['status']),('SPEAK','PERFORMED'))
                    formed=mode in ('admit','independent','child_abstain');a=r.ledger.actor('mother')[1]
                    self.assertEqual('return-shared-expression' in a['forms'],formed)
                    if formed:
                        f=a['forms']['return-shared-expression'];self.assertTrue(historical_form_standing(a,f))
                        if mode in ('admit','child_abstain'):
                            u=f['historical_formation']['exercised_cultural_inquiry_use'];self.assertEqual(u,ctl['offers'][0])
                            for field,key,value in [('evidence_paths','event',u['event_ref']),('object_encounters','id',u['encounter_ref']),('cultural_demonstrations','id',old['source_demonstration_ref']),('participation_history','event_ref',u['event_ref']),('lived_genesis_episodes','id',u['episode_ref'])]:
                                bad=deepcopy(a);bad[field]=[x for x in bad[field] if x.get(key)!=value];self.assertFalse(historical_form_standing(bad,f),field)
                            bad=deepcopy(a);next(x for x in bad['cultural_reference_practices'] if x['id']==old['id'])['status']=SUSPENDED
                            self.assertTrue(historical_form_standing(bad,f))
                        else:self.assertNotIn('exercised_cultural_inquiry_use',f['historical_formation'])
                    snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt_at(db);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()))
                    ctl['stage']='later';result=r.step('mother');self.assertEqual(result['attempt'],'SPEAK' if formed else 'WAIT');self.assertEqual(result['status'],'PERFORMED')
                    ctl['stage']='return_call';call=r.step('nadia');self.assertEqual(call['attempt'],'SIGNAL');self.assertEqual(call['status'],'PERFORMED' if formed else 'PARTIAL')
                    if formed:self.assertEqual(call['coactor'],'SPEAK')
                    child=r.ledger.actor('nadia')[1]
                    if formed:
                        eps=[e for e in child['lived_genesis_episodes'] if any(x.get('source_actor')=='mother' and x.get('kind')=='performed_speak' for x in e.get('personally_perceived_sign_sources',[]))]
                        self.assertTrue(eps);self.assertEqual(eps[-1]['clock'],r.ledger.world()[1]['clock']);ctl['child_source']=eps[-1]['id']
                    ctl['stage']='child_receive';self.assertEqual(r.step('nadia')['attempt'],'ORIENT')
                    child_formed=formed and mode!='child_abstain'
                    child=r.ledger.actor('nadia')[1];self.assertEqual('listen-again-form' in child['forms'],child_formed)
                    ctl['stage']='child_later';later=r.step('nadia');self.assertEqual(later['attempt'],'ORIENT' if child_formed else 'WAIT')
                    if mode=='admit':
                        # Real later PARTIAL inquiry and voluntary suspension of the
                        # original reference, not synthetic deletion of its history.
                        v,w=r.ledger.world();now=w['clock'];src='fiction:h27-partial-reference'
                        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':src,
                            'positions':[{'id':src+':father','actor':'father','field':src,'value':'open','source_ref':src,'effective_from':now,'effective_until':now}],
                            'rules':[{'id':src+':rule','operation':'INSPECT','location':'home','source_ref':src,'target_object_ref':ctl['obj'],'effective_from':now,'effective_until':now,'all_of':[{'kind':'RECORDED_POSITION','field':src,'equals':'open'}]}]}
                        r.ledger.seal_source(src,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
                        v,w=r.ledger.world();admit_authored_structural_history(w,set(r.ledger.actors()),spec)
                        r.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_PARTICULAR_CONDITION',None,{'source_ref':src,'not_actor_experience':True})
                        ctl['stage']='suspend';self.assertEqual(r.step('mother')['status'],'PARTIAL')
                        after=r.ledger.actor('mother')[1];self.assertEqual(next(q for q in after['cultural_reference_practices'] if q['id']==ctl['ref'])['status'],SUSPENDED)
                        self.assertTrue(historical_form_standing(after,after['forms']['return-shared-expression']))
                        ctl['stage']='later';self.assertEqual(r.step('mother')['attempt'],'SPEAK')
                    self.assertTrue(r.verify()['valid'])
                    print('H27 cultural reciprocity',mode,'source',bool(ctl['offers']),'later speech',result['attempt'],'child',later['attempt'],flush=True)
                finally:r.close()

if __name__=='__main__':unittest.main()
