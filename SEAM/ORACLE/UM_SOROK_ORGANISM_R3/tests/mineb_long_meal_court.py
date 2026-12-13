"""Extend R2n's exact twelve-encounter history into material self-reproduction."""
import sys,hashlib
from pathlib import Path
parent=Path(sys.argv[1]);raw=parent.read_bytes()
if hashlib.sha256(raw).hexdigest()!='033664a088eacaff46949cabaa2469cf205008b78baf10f808cc372d3aa3c037':raise ValueError('R2n exact court')
s=raw.decode()
# Amend the exact nested R2k derivation, not its historical data or owner.
anchor="rep(a,b)\nrep(\"for r in ('third_dep','third_direct','third_decline')\",\"for r in ('third_dep',)\")"
addition='''rep(a,b)
rep("                if stage['probe']:", """                if stage['probe']=='receive_meal':
                    rows=[q for q in p['practical_options'] if q.get('operation')=='EAT' and q.get('project_id') is None and q.get('world_request',{}).get('addressed_party_ref') is None and q.get('world_request',{}).get('material_object_ref') is None]
                    self.assertTrue(rows, 'no elective meal option');return {'task':task,'practical_option_id':rows[0]['option_id']}
                if stage['probe']=='cold_meal':
                    rows=[q for q in p['practical_options'] if q.get('operation')=='EAT' and q.get('project_id')=='reciprocal-meal'];return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                if stage['probe']:""")
# Second occurrence of the generic probe is in the development callback.
old="                if stage['probe']:\\n                    probe_offers[stage['probe']]="
new="""                if stage['probe']=='receive_meal':
                    rows=[q for q in p.get('historically_exercised_affect_sources',[]) if q.get('exercised_course_revision_receipt',{}).get('revision_ref')==stage['latest_revision']]
                    self.assertEqual(len(rows),1);stage['meal_offer']=deepcopy(rows[0])
                    if __import__('os').environ['MINEB_MEAL_ARM']=='decline':return {'task':task,'candidates':[]}
                    q=rows[0];e=p['experience'];sign,=[z for z in e['perceived_cues'] if z.get('kind')=='performed_eat' and z.get('source_actor')=='a']
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_affect_source_ref':q['id'],'retain_current_receipt_witness':True},'form':{'id':'reciprocal-meal-form','kind':'MEDIATOR','content':'The changes in the singing life can become a reason to take nourishment seriously in its own right.','cues':['eat'],'enables':['EAT'],'scope':{'locations':['home']}},'new_undertaking':{'id':'reciprocal-meal','object':'Maintain nourishment alongside paid and unpaid activity','motive':'My bodily life need not be reduced to the conflicting demands of singing.','means':['EAT'],'priority':.8}}]}
                if stage['probe']:
                    probe_offers[stage['probe']]="""
rep(old,new)
old="            return {'arm':reconstitution,'before2':before2,'second_matched':second_matched,'before3':before3,'match3':match3,'history':history,'state_digest':state_digest,'first_exercise_cut_restore':True} "
new="""            stage['latest_revision']=rs[-1]['id'];stage['choice']='ordinary';q=r.step('a');stage['choice']=None;self.assertEqual((q['attempt'],q['status']),('SING','PERFORMED'))
            before_meal=digest({'world':world(),'body':actor()['body'],'others':{k:v for k,v in r.ledger.actors().items() if k!='a'}})
            food0=world()['sites']['home']['food'];nutrition0=actor()['body']['nutrition'];stage['probe']='receive_meal';q=r.step('a');stage['probe']=None
            self.assertEqual((q['attempt'],q['status']),('EAT','PERFORMED'));self.assertEqual(world()['sites']['home']['food'],food0-1);self.assertGreater(actor()['body']['nutrition'],nutrition0)
            after_meal=digest({'world':world(),'body':actor()['body'],'others':{k:v for k,v in r.ledger.actors().items() if k!='a'}})
            formed=__import__('os').environ['MINEB_MEAL_ARM']=='accept';self.assertEqual('reciprocal-meal-form' in actor()['forms'],formed)
            cuts=[]
            if formed:
                from um_sorok_organism.historical_formation import historical_form_standing
                aa=actor();f=aa['forms']['reciprocal-meal-form'];self.assertTrue(historical_form_standing(aa,f));self.assertEqual(f['historical_formation']['exercised_affect_use']['exercised_course_revision_receipt']['revision_ref'],rs[-1]['id'])
                for rev in rs[1:]:
                    cut=deepcopy(aa);ev=rev['basis']['related_exercised_affect_use']['event_ref'];cut['evidence_paths']=[x for x in cut['evidence_paths'] if x['event']!=ev]
                    self.assertFalse(historical_form_standing(cut,cut['forms']['reciprocal-meal-form']));cuts.append(ev)
                cut=deepcopy(aa);ev=f['historical_formation']['event'];cut['lived_genesis_episodes']=[x for x in cut['lived_genesis_episodes'] if x['event_ref']!=ev];self.assertFalse(historical_form_standing(cut,cut['forms']['reciprocal-meal-form']));cuts.append(ev)
            frozen=(world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((world(),r.ledger.actors()),frozen)
            food1=world()['sites']['home']['food'];nutrition1=actor()['body']['nutrition'];stage['probe']='cold_meal';q=r.step('a');stage['probe']=None
            self.assertEqual((q['attempt'],q['status']),('EAT' if formed else 'WAIT','PERFORMED'));self.assertEqual(world()['sites']['home']['food'],food1-int(formed));self.assertTrue(r.verify()['valid'])
            return {'arm':__import__('os').environ['MINEB_MEAL_ARM'],'before2':before2,'second_matched':second_matched,'before3':before3,'match3':match3,'state12':state_digest,'before_meal':before_meal,'after_meal':after_meal,'formed':formed,'cold':q['attempt'],'food_before_cold':food1,'food_after_cold':world()['sites']['home']['food'],'nutrition_before_cold':nutrition1,'nutrition_after_cold':actor()['body']['nutrition'],'cuts':cuts,'original_pair_unchanged':{k:v[1] for k,v in carriers(actor()).items()}=={k:v[1] for k,v in original.items()}} """
rep(old,new)
rep("for r in ('third_dep','third_direct','third_decline')","for r in ('third_dep',)")'''
# First generic probe text appears twice in underlying script, so replace only
# the actor-attempt occurrence using the following unique line.
addition=addition.replace('rep("                if stage[\'probe\']:",', 'rep("                if stage[\'probe\']:\\n                    rows=[q for q in p[\'practical_options\'] if q.get(\'project_id\') and q[\'operation\']==\'SING\' and q.get(\'singing_course_context\')]",',1).replace('                if stage[\'probe\']:""")','                if stage[\'probe\']:\n                    rows=[q for q in p[\'practical_options\'] if q.get(\'project_id\') and q[\'operation\']==\'SING\' and q.get(\'singing_course_context\')]""")',1)
if s.count(anchor)!=1:raise ValueError('derived anchor')
s=s.replace(anchor,addition,1);sys.argv=[str(parent),*sys.argv[2:]]
exec(compile(s,'<checked_r2n_meal_derivation>','exec'),{'__name__':'__main__'})
