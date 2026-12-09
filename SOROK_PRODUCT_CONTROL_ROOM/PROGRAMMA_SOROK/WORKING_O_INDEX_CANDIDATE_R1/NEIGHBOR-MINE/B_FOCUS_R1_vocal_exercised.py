"""Exact inherited vocal livelihood, vary later actual selected purpose and test generic acquisition source."""
import hashlib,sys,json,tempfile
from pathlib import Path
p=Path(sys.argv[1]);raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!='739ffe93e35599aaf2fbb2f3ef3a82511179c1355dda2b5d4ad9fdcb980d4f93':raise ValueError('SOURCE_ID')
s=raw.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:100])
 s=s.replace(old,new)
rep('def arm(self,db,mode):','def arm(self,db,mode,contrast):')
rep("ctl={'phase':'signal','other':None,'project':None};offers=[]","ctl={'phase':'signal','other':None,'project':None};offers=[];general=[];special=[]")
rep("                if ph=='later':\n                    rows=", """                if ph=='later' and contrast in ('plural','reverse','other'):
                    selected={'plural':['livelihood','work-seed'],'reverse':['work-seed','livelihood'],'other':['work-seed']}[contrast]
                    return {'task':task,'action':'WORK','project_ids':selected}
                if ph=='probe':
                    return {'task':task,'action':'REST'}
                if ph=='later':
                    rows=""")
rep("                if ph=='work':\n                    rows=p.get('historically_possible_vocal_livelihood_sources',[]);", """                if ph=='later':special.extend(deepcopy(p.get('historically_possible_vocal_livelihood_sources',[])))
                if ph=='probe':
                    rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='income_for_music'];general.extend(deepcopy(rows));special.extend(deepcopy(p.get('historically_possible_vocal_livelihood_sources',[])))
                    if rows and contrast!='abstain':
                        b=rows[0];e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_rest' and c.get('source_actor')=='nadia')
                        cs=cs+[{'kind':'ADD_FORM','form':{'id':'further_work_meaning','kind':'MEDIATOR','content':'The acquired work concern can support another way of organizing rest','cues':['rest'],'enables':['REST'],'scope':{'locations':[e['location']]}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[b['prior_episode_ref']],'source_form_refs':['income_for_music'],'exercised_form_source_refs':['income_for_music']},'new_undertaking':{'id':'later-rest','object':'Organize bodily recovery within ordinary activity','motive':'Reconsider rest in relation to work','means':['REST'],'priority':.5}}]
                if ph=='work':
                    rows=p.get('historically_possible_vocal_livelihood_sources',[]);""")
rep("                if ph=='renewed':", """                if ph=='after_probe':
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='later-rest' and q.get('operation')=='REST']
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                if ph=='renewed':""")
needle="            # No remembered sign treated as presently perceived."
start=s.index(needle);end=s.index('        finally:rt.close()',start)
s=s[:start]+'''            first=actor();w1=world();ep=first['lived_genesis_episodes'][-1];path=next(p for p in first['evidence_paths'] if p['event']==ep['event_ref']);first_event=ep['event_ref']
            self.assertEqual(res['status'],'PERFORMED');self.assertEqual(ep['selected_project_refs'],{'plural':['livelihood','work-seed'],'reverse':['work-seed','livelihood'],'other':['work-seed']}.get(contrast,['livelihood']))
            self.assertEqual(w1['accounts']['nadia'],.5)
            ctl['phase']='probe';x=rt.step('nadia');self.assertEqual((x['attempt'],x['status']),('REST','PERFORMED'))
            a=actor();w=world();formed='further_work_meaning' in a['forms'];self.assertEqual(formed,bool(general) and contrast!='abstain')
            if general:self.assertEqual(general[0]['prior_episode_ref'],ep['id'])
            if formed:
                self.assertTrue(historical_form_standing(materialize(a,w),a['forms']['further_work_meaning']))
                cut=deepcopy(a);cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=first_event]
                self.assertFalse(historical_form_standing(materialize(cut,w),a['forms']['further_work_meaning']))
                if contrast in ('plural','reverse'):
                    # Both purposes must be conserved. These are copied-source tests, not ledger edits.
                    for mutation in ('other_operational','other_lived','joint_option','full_set','path_set','participation','formed_link'):
                        bad=deepcopy(a);bp=next(q for q in bad['evidence_paths'] if q['event']==first_event);be=next(q for q in bad['lived_genesis_episodes'] if q['event_ref']==first_event);other=next(q for q in bad['projects'] if q['id']=='work-seed')
                        if mutation=='other_operational':other['operational_history']=[q for q in other['operational_history'] if q['event']!=first_event]
                        if mutation=='other_lived':other['lived_attempt_history']=[q for q in other['lived_attempt_history'] if q['event']!=first_event]
                        if mutation=='joint_option':bp['practical_option_ref']='forged';be['selected_practical_option_ref']='forged'
                        if mutation=='full_set':bp['pre_event_formed_course_sources_analytic_only'][0]['selected_project_refs']=['livelihood']
                        if mutation=='path_set':bp['selected_project_refs']=['livelihood']
                        if mutation=='participation':next(q for q in bad['participation_history'] if q['event_ref']==first_event)['own_status']='BLOCKED'
                        if mutation=='formed_link':bad['activity_links']=[q for q in bad['activity_links'] if not (q.get('source')=='income_for_music' and q.get('target')=='livelihood')]
                        self.assertFalse(historical_form_standing(materialize(bad,w),a['forms']['further_work_meaning']),mutation)
                self.assertEqual(a,actor());self.assertEqual(w,world())
            rt.close();rt=runtime();ctl['phase']='after_probe';x=rt.step('nadia');self.assertEqual((x['attempt'],x['status']),('REST' if formed else 'WAIT','PERFORMED'));self.assertTrue(rt.verify()['valid'])
            return {'contrast':contrast,'selected':ep['selected_project_refs'],'purpose':path['purpose_status'],'option':path.get('practical_option_ref'),'addressed':ep.get('selected_addressed_party_ref'),'selected_object':ep.get('selected_material_object_ref'),'pre_event_sources':len([q for q in path.get('pre_event_formed_course_sources_analytic_only',[]) if q['source_form_ref']=='income_for_music']),'generic_offer':bool(general),'specific_vocal_offer':bool(special),'formed':formed,'later_action':x['attempt'],'later_wage':world()['accounts']['nadia']}
''' + s[end:]
ns={'__name__':'derived_vocal','sys':sys};exec(compile(s,'<derived_vocal>','exec'),ns)
with tempfile.TemporaryDirectory() as d:
 rows=[ns['VocalLivelihood']().arm(str(Path(d)/c),'inhabited',c) for c in ('single','plural','reverse','other','abstain')]
print(json.dumps(rows,sort_keys=True,indent=2))
