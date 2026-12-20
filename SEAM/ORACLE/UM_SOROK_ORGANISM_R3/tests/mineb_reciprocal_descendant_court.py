"""Actual independent labor sanction, differentiated paid/unpaid value histories, cold reentry."""
import hashlib,sys,json,tempfile
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes()
if hashlib.sha256(b).hexdigest()!='c2df9c0103db4ce7b4d680b7a0ca64286f6fcc32466306692c49159ca21b5dcb':raise ValueError('SOURCE_ID')
s=b.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:90])
 s=s.replace(old,new)
rep('def arm(self,db,mode):','def arm(self,db,mode,pressure,reconstitution):')
rep('offered=[];seen=[]','offered=[];seen=[];observed={};probe_offers={};stage.update(sanction=False,probe=None,inspect_notice=None,second=False);reconstitution_offers=[];reconstitution_candidates=[]')
rep("                if p['actor']['id']!='a':return {'task':task,'action':'WAIT'}", """                if p['actor']['id']!='a':
                    if p['actor']['id']=='b' and stage['sanction'] and pressure!='abstain':
                        target='a' if pressure=='sanction' else 'c'
                        q,=[x for x in p['practical_options'] if x['operation']=='SUSPEND_WAGE_WORK' and x['world_request'].get('addressed_party_ref')==target]
                        return {'task':task,'practical_option_id':q['option_id']}
                    return {'task':task,'action':'WAIT'}
                if stage['inspect_notice']:
                    q,=[q for q in p['practical_options'] if q.get('operation')=='INSPECT' and q.get('world_request',{}).get('material_object_ref')==stage['inspect_notice']]
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage['probe']=='receive_form':return {'task':task,'action':'REST'}
                if stage['probe']=='cold_form':
                    q=[q for q in p['practical_options'] if q.get('project_id')=='reciprocal-recovery' and q['operation']=='REST'];return {'task':task,'practical_option_id':q[0]['option_id']} if q else {'task':task,'action':'WAIT'}
                if stage['probe']:
                    rows=[q for q in p['practical_options'] if q.get('project_id') and q['operation']=='SING' and q.get('singing_course_context')]
                    rows=[q for q in rows if q['world_request'].get('addressed_party_ref') is None and q['world_request'].get('material_object_ref') is None]
                    observed[stage['probe']]=deepcopy(rows)
                    if stage['probe']=='after' and reconstitution=='no_exercise':return {'task':task,'action':'WAIT'}
                    paid=[q for q in rows if q['singing_course_context']['kind']=='REMUNERATED_SINGING']
                    ordinary=[q for q in rows if q['singing_course_context']['kind']=='UNPAID_SINGING']
                    self.assertEqual(len(ordinary),1)
                    # Same controlled policy in every arm, both carrier orientations matter.
                    accepted=[q for q in paid+ordinary if any(x['course_orientation']=='APPROACH' for x in q.get('course_affective_organizations',[]) if x.get('basis',{}).get('singing_course_context')) and not any(x['course_orientation']=='WITHHOLD' for x in q.get('course_affective_organizations',[]))]
                    return {'task':task,'practical_option_id':accepted[0]['option_id']} if accepted else {'task':task,'action':'WAIT'}""")
rep("                if p['actor']['id']!='a':return {'task':task,'candidates':[]}","""                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if stage['inspect_notice']:
                    qs=p.get('historically_possible_course_affect_revisions',[]);reconstitution_offers.extend(deepcopy(qs));reconstitution_candidates.append(deepcopy(p))
                    if stage['second']==3:
                        options=[q for q in qs if q['target_singing_course_context']['kind']=='REMUNERATED_SINGING'];dep=[q for q in options if q.get('related_exercised_affect_use')];plain=[q for q in options if not q.get('related_exercised_affect_use')];self.assertEqual((len(dep),len(plain)),(1,1));stage['third_options']=deepcopy(options)
                        if reconstitution=='third_decline':return {'task':task,'candidates':[]}
                        q=dep[0] if reconstitution.startswith('third_dep') else plain[0]
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        v={'affect_name':'further paid-course revaluation','personal_sense':'Having exercised the changed unpaid valuation, I can reconsider the paid course.','course_orientation':'WITHHOLD'}
                        return expand_development_decisions(p,{'task':'development','decisions':[{'offer':'historically_possible_course_affect_revisions','index':qs.index(q),'construct':'COURSE_AFFECT_REVISION','augment':v}]})
                    if stage['second']:
                        plain=[q for q in qs if not q.get('related_exercised_affect_use')];dependent=[q for q in qs if q.get('related_exercised_affect_use')];self.assertEqual(len(plain),2)
                        stage['second_offers']=deepcopy(qs)
                        adapted='adapted' in sys.argv;expected=adapted and reconstitution!='no_exercise'
                        self.assertEqual(len(dependent),int(expected))
                        if expected:self.assertEqual(dependent[0]['target_singing_course_context']['kind'],'UNPAID_SINGING')
                        if reconstitution in ('decline','no_exercise'):return {'task':task,'candidates':[]}
                        if reconstitution=='ordinary':q,=[q for q in plain if q['target_singing_course_context']['kind']=='UNPAID_SINGING']
                        elif not dependent:return {'task':task,'candidates':[]}
                        else:q=dependent[0]
                        v={'affect_name':'reconsidered unpaid singing','personal_sense':'Having lived through the changed paid course, I can reconsider the place of singing without wages.','course_orientation':'WITHHOLD'}
                        if reconstitution=='forge':
                            q=deepcopy(q);q['related_exercised_affect_use']['episode_ref']='forged episode';return {'task':task,'candidates':[{'kind':'REVISE_ACTIVITY_AFFECT','basis':q,**v}]}
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        return expand_development_decisions(p,{'task':'development','decisions':[{'offer':'historically_possible_course_affect_revisions','index':qs.index(q),'construct':'COURSE_AFFECT_REVISION','augment':v}]})
                    self.assertEqual(len(qs),2)
                    kinds=['REMUNERATED_SINGING']
                    if qs and kinds:
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        field='historically_possible_course_affect_revisions';ds=[];cs=[]
                        for target in kinds:
                            q,=[q for q in qs if q['target_singing_course_context']['kind']==target];v={'affect_name':'changed practical valuation','personal_sense':'The encountered public statement can change how this course matters in relation to the other course.','course_orientation':'APPROACH' if target=='REMUNERATED_SINGING' else 'WITHHOLD'}
                            cs.append({'kind':'REVISE_ACTIVITY_AFFECT','basis':q,**v});ds.append({'offer':field,'index':qs.index(q),'construct':'COURSE_AFFECT_REVISION','augment':v})
                        if reconstitution=='duplicate':return {'task':task,'candidates':cs}
                        native=expand_development_decisions(p,{'task':'development','decisions':ds})
                        self.assertEqual(native['candidates'],cs);return native
                    return {'task':task,'candidates':[]}
                if stage['probe']=='receive_form':
                    rows=[q for q in p.get('historically_exercised_affect_sources',[]) if q.get('exercised_course_revision_receipt',{}).get('revision_ref')==stage['third_revision_ref']]
                    expected=reconstitution not in ('third_dep_no_exercise','third_dep_requested_receiving');self.assertEqual(len(rows),int(expected));stage['descendant_offers']=deepcopy(rows)
                    if not rows or reconstitution=='third_dep_decline_formation':return {'task':task,'candidates':[]}
                    q,=rows;e=p['experience'];sign,=[z for z in e['perceived_cues'] if z.get('kind')=='performed_rest' and z.get('source_actor')=='a']
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_affect_source_ref':q['id'],'retain_current_receipt_witness':True},'form':{'id':'reciprocal-recovery-form','kind':'MEDIATOR','content':'My lived changes in paid and unpaid singing can inform a distinct concern for recovery.','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']}},'new_undertaking':{'id':'reciprocal-recovery','object':'Maintain a distinct restorative interval through changing vocal life','motive':'Recovery has its own place alongside paid and unpaid singing.','means':['REST'],'priority':.8}}]}
                if stage['probe']:
                    probe_offers[stage['probe']]={'activity':deepcopy(p.get('historically_possible_activity_affects',[])), 'relation':deepcopy(p.get('historically_possible_reconstitutive_relation_revisions',[])), 'signs':deepcopy(p['experience']['perceived_cues'])}
                    return {'task':task,'candidates':[]}""")
rep("w['accounts']['music_venue']=.1 if mode=='shortfall' else 2.","w['accounts']['music_venue']=6.")
start=s.index("            self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')");end=s.index('    def test_paid_unpaid_declined_untrained_and_shortfall',start)
s=s[:start]+'''            from um_sorok_organism.expectation_afterlife import _affect_history,project_course_affect
            from um_sorok_organism.labor_dependency import work_permission
            from um_sorok_organism.types import digest
            from um_sorok_organism.development import InvalidDevelopment
            from unittest.mock import patch
            import um_sorok_organism.runtime as native
            def actor():return r.ledger.actor('a')[1]
            def world():return r.ledger.world()[1]
            def claim_count():return sum(q.get('worker')=='a' and q.get('contribution_operation')=='SING' for q in world()['material_claims'])
            def carriers(a):return {f['id']:(e,f) for e in a['expectations'] for f in e.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')}
            def orientation(a):return {f['basis']['singing_course_context']['kind']:project_course_affect(a,e,f)['course_orientation'] for e,f in carriers(a).values()}
            original=deepcopy(carriers(actor()));self.assertEqual(len(original),2);self.assertTrue(all(_affect_history(actor(),*row) for row in original.values()))
            original_orient=orientation(actor());self.assertEqual(original_orient,{'REMUNERATED_SINGING':'WITHHOLD','UNPAID_SINGING':'APPROACH'})
            start_money=world()['accounts']['a'];payer=world()['accounts']['music_venue'];start_claims=claim_count()
            stage.update(choice=None,affect_phase=None,sanction=True);sanc=r.step('b');stage['sanction']=False
            self.assertEqual((sanc['attempt'],sanc['status']),('SUSPEND_WAGE_WORK','PERFORMED'))
            self.assertEqual(world()['accounts']['music_venue'],payer-1.);self.assertEqual(world()['accounts']['a'],start_money)
            self.assertEqual(work_permission(world(),'a','home',operation='SING'),'EMPLOYER_SANCTION_PREVENTS_PAID_WORK')
            notice,=[n['id'] for n in world()['public_notices'] if n.get('public_terms')==['employment_suspension','income_access']];stage['inspect_notice']=notice
            prior=deepcopy((world(),r.ledger.actors(),r.ledger.events()));pre_digest=digest(prior)
            if False:
                orig=native.admit
                def missing(*a,**kw):return orig(*a,**{**kw,'issued_course_affect_revisions':kw['issued_course_affect_revisions'][:1]})
                from contextlib import nullcontext
                with (patch.object(native,'admit',missing) if reconstitution=='missingissuer' else nullcontext()):
                    with self.assertRaisesRegex(InvalidDevelopment,'COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY'):r.step('a')
                self.assertEqual((world(),r.ledger.actors(),r.ledger.events()),prior);self.assertTrue(r.verify()['valid']);return {'arm':reconstitution,'atomic_refusal':True,'pre':pre_digest}
            inspected=r.step('a');stage['inspect_notice']=None
            self.assertEqual((inspected['attempt'],inspected['status'],inspected['objective_outcome']),('INSPECT','PERFORMED','PUBLIC_NOTICE_INSPECTED'));self.assertEqual(len(reconstitution_offers),2)
            pay=True;unpay=False;expected={'REMUNERATED_SINGING':'APPROACH' if pay else 'WITHHOLD','UNPAID_SINGING':'WITHHOLD' if unpay else 'APPROACH'};self.assertEqual(orientation(actor()),expected)
            inspection_digest=digest({'world':world(),'body':actor()['body'],'others':{k:v for k,v in r.ledger.actors().items() if k!='a'}})
            revisions=[q for e in actor()['expectations'] for q in e.get('course_value_revisions',[])];self.assertEqual(len(revisions),int(pay)+int(unpay))
            cuts=[]
            if revisions:
                # Each target prefix is independent of the other's newly admitted revision.
                for rev in revisions:
                    cut=deepcopy(actor());kind=rev['basis']['target_singing_course_context']['kind'];e=next(e for e in cut['expectations'] if e['id']==rev['basis']['target_expectation_ref']);e['course_value_revisions']=[q for q in e['course_value_revisions'] if q['id']!=rev['id']];self.assertEqual(orientation(cut),{**expected,kind:original_orient[kind]});cuts.append('single_revision:'+kind)
                b=revisions[0]['basis']
                for key,field in [('notice_exposures','notice_exposure_ref'),('evidence_paths','event_ref'),('lived_genesis_episodes','event_ref'),('participation_history','event_ref')]:
                    cut=deepcopy(actor());v=b[field];cut[key]=[q for q in cut[key] if q.get('id' if key=='notice_exposures' else 'event' if key=='evidence_paths' else 'event_ref')!=v];self.assertEqual(orientation(cut),original_orient);cuts.append('common:'+key)
            stage['probe']='during';result=r.step('a');stage['probe']=None
            self.assertEqual((result['attempt'],result['status']),('WAIT' if unpay else 'SING','PERFORMED'));during=result['attempt'];self.assertEqual(claim_count(),start_claims);self.assertEqual(world()['accounts']['a'],start_money)
            self.assertFalse(any(q['singing_course_context']['kind']=='REMUNERATED_SINGING' for q in observed['during']))
            # Restore actual feasibility without forcing the learned response.
            r.background(5,[]);r.step('a',requested_action='REST');self.assertEqual(work_permission(world(),'a','home',operation='SING'),'QUALIFIED_WORK_CONTRACT_ACTIVE')
            snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
            before=world()['accounts']['a'];n=claim_count();stage['probe']='after';result=r.step('a');stage['probe']=None
            self.assertEqual((result['attempt'],result['status']),('WAIT' if reconstitution=='no_exercise' else 'SING','PERFORMED'));self.assertEqual(world()['accounts']['a']-before,0. if reconstitution=='no_exercise' else .25);self.assertEqual(claim_count()-n,int(reconstitution!='no_exercise'))
            self.assertEqual({q['singing_course_context']['kind']:[f['course_orientation'] for f in q['course_affective_organizations'] if f.get('basis',{}).get('singing_course_context')] for q in observed['after']},{k:[v] for k,v in expected.items()});self.assertEqual({k:v[1] for k,v in carriers(actor()).items()},{k:v[1] for k,v in original.items()});self.assertTrue(r.verify()['valid'])
            r.step('a',requested_action='REST');old={x['id'] for x in world()['public_notices']};stage.update(sanction=True,second=True);sanc2=r.step('b');stage['sanction']=False
            self.assertEqual((sanc2['attempt'],sanc2['status']),('SUSPEND_WAGE_WORK','PERFORMED'));self.assertEqual(work_permission(world(),'a','home',operation='SING'),'EMPLOYER_SANCTION_PREVENTS_PAID_WORK')
            new,=[x['id'] for x in world()['public_notices'] if x['id'] not in old and x.get('public_terms')==['employment_suspension','income_access']];stage['inspect_notice']=new
            prior=deepcopy((world(),r.ledger.actors(),r.ledger.events()));before2=digest(prior)
            if 'adapted' in sys.argv and reconstitution in ('forge','missing'):
                orig=native.admit
                def missing(*a,**kw):return orig(*a,**{**kw,'issued_course_affect_revisions':[q for q in kw['issued_course_affect_revisions'] if not q.get('related_exercised_affect_use')]})
                from contextlib import nullcontext
                with patch.object(native,'admit',missing) if reconstitution=='missing' else nullcontext():
                    with self.assertRaisesRegex(InvalidDevelopment,'COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY'):r.step('a')
                self.assertEqual((world(),r.ledger.actors(),r.ledger.events()),prior);self.assertTrue(r.verify()['valid']);return {'arm':reconstitution,'second_refusal':True,'before2':before2}
            q=r.step('a');stage['inspect_notice']=None;self.assertEqual((q['attempt'],q['status']),('INSPECT','PERFORMED'));self.assertTrue(r.verify()['valid'])
            dependency='adapted' in sys.argv and reconstitution.startswith('third_');ordinary=reconstitution=='ordinary';changed=dependency or ordinary
            self.assertEqual(orientation(actor()),{'REMUNERATED_SINGING':'APPROACH','UNPAID_SINGING':'WITHHOLD' if changed else 'APPROACH'})
            second_matched=digest({'world':world(),'body':actor()['body'],'others':{k:v for k,v in r.ledger.actors().items() if k!='a'}})
            allrevs=[q for e in actor()['expectations'] for q in e.get('course_value_revisions',[])];self.assertEqual(len(allrevs),1+int(changed));newcuts=[]
            if changed:
                ur,=[v for v in allrevs if v['basis']['target_singing_course_context']['kind']=='UNPAID_SINGING'];pr,=[v for v in allrevs if v['basis']['target_singing_course_context']['kind']=='REMUNERATED_SINGING'];use=ur['basis'].get('related_exercised_affect_use');self.assertEqual(bool(use),dependency)
                from um_sorok_organism.expectation_afterlife import exercised_affect_source_rows
                source,=[q for q in exercised_affect_source_rows(actor(),'home',ur['basis']['clock']) if q.get('exercised_course_revision_receipt') and q['affect_ref']==pr['basis']['target_affect_ref']]
                if dependency:self.assertEqual(source,use)
                for k in ('prior_revision','prior_inspection','exercise_path','exercise_episode','exercise_participation','exercise_operational','exercise_sign','later_inspection','later_revision'):
                    aa=deepcopy(actor());ev=source['event_ref']
                    if k=='prior_revision':
                        for e in aa['expectations']:e['course_value_revisions']=[v for v in e.get('course_value_revisions',[]) if v['id']!=pr['id']]
                    elif k=='prior_inspection':aa['notice_exposures']=[v for v in aa['notice_exposures'] if v['id']!=pr['basis']['notice_exposure_ref']]
                    elif k=='exercise_path':aa['evidence_paths']=[v for v in aa['evidence_paths'] if v['event']!=ev]
                    elif k=='exercise_episode':aa['lived_genesis_episodes']=[v for v in aa['lived_genesis_episodes'] if v['event_ref']!=ev]
                    elif k=='exercise_participation':aa['participation_history']=[v for v in aa['participation_history'] if v['event_ref']!=ev]
                    elif k=='exercise_operational':
                        for p in aa['projects']:p['operational_history']=[v for v in p.get('operational_history',[]) if v['event']!=ev]
                    elif k=='exercise_sign':
                        p,=[p for p in aa['evidence_paths'] if p['event']==ev];p['lived_affect_signs_analytic_only']=[v for v in p['lived_affect_signs_analytic_only'] if v['ref']!=source['exercised_course_revision_receipt']['received_course_sign_ref']]
                    elif k=='later_inspection':aa['notice_exposures']=[v for v in aa['notice_exposures'] if v['id']!=ur['basis']['notice_exposure_ref']]
                    else:
                        for e in aa['expectations']:e['course_value_revisions']=[v for v in e.get('course_value_revisions',[]) if v['id']!=ur['id']]
                    expected_unpaid='APPROACH' if dependency or k.startswith('later') else 'WITHHOLD';expected_paid='WITHHOLD' if k in ('prior_revision','prior_inspection') else 'APPROACH'
                    self.assertEqual(orientation(aa),{'REMUNERATED_SINGING':expected_paid,'UNPAID_SINGING':expected_unpaid},k);newcuts.append(k)
            frozen=(world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((world(),r.ledger.actors()),frozen);stage['probe']='second_during';q=r.step('a');stage['probe']=None
            self.assertEqual((q['attempt'],q['status']),('WAIT' if changed else 'SING','PERFORMED'));self.assertTrue(r.verify()['valid']);self.assertEqual({k:v[1] for k,v in carriers(actor()).items()},{k:v[1] for k,v in original.items()})
            # Exercise the second (unpaid) revised valuation despite its withholding orientation.
            stage['choice']='ordinary';q=r.step('a');stage['choice']=None;self.assertEqual((q['attempt'],q['status']),('SING','PERFORMED'))
            r.background(5,[]);r.step('a',requested_action='REST');self.assertEqual(work_permission(world(),'a','home',operation='SING'),'QUALIFIED_WORK_CONTRACT_ACTIVE')
            old={x['id'] for x in world()['public_notices']};stage.update(sanction=True,second=3);q=r.step('b');stage['sanction']=False;self.assertEqual((q['attempt'],q['status']),('SUSPEND_WAGE_WORK','PERFORMED'))
            new,=[x['id'] for x in world()['public_notices'] if x['id'] not in old and x.get('public_terms')==['employment_suspension','income_access']];stage['inspect_notice']=new
            before3=digest((world(),r.ledger.actors(),r.ledger.events()));q=r.step('a');stage['inspect_notice']=None;self.assertEqual((q['attempt'],q['status']),('INSPECT','PERFORMED'))
            second_paid_changed=reconstitution!='third_decline';self.assertEqual(orientation(actor()),{'REMUNERATED_SINGING':'WITHHOLD' if second_paid_changed else 'APPROACH','UNPAID_SINGING':'WITHHOLD'})
            match3=digest({'world':world(),'body':actor()['body'],'others':{k:v for k,v in r.ledger.actors().items() if k!='a'}})
            rs=[q for e in actor()['expectations'] for q in e.get('course_value_revisions',[])];self.assertEqual(len(rs),2+int(second_paid_changed));thirdcuts=[]
            if second_paid_changed:
                paid=sorted([q for q in rs if q['basis']['target_singing_course_context']['kind']=='REMUNERATED_SINGING'],key=lambda q:q['basis']['clock']);first,third=paid;middle,=[q for q in rs if q['basis']['target_singing_course_context']['kind']=='UNPAID_SINGING'];self.assertEqual(bool(third['basis'].get('related_exercised_affect_use')),reconstitution.startswith('third_dep'))
                if reconstitution.startswith('third_dep'):
                    u=third['basis']['related_exercised_affect_use'];self.assertEqual(u['exercised_course_revision_receipt']['revision_ref'],middle['id']);self.assertEqual(middle['basis']['related_exercised_affect_use']['exercised_course_revision_receipt']['revision_ref'],first['id'])
                for cut in ('first_exercise','middle_revision','middle_exercise','third_revision'):
                    aa=deepcopy(actor())
                    if cut=='first_exercise':ev=middle['basis']['related_exercised_affect_use']['event_ref'];aa['evidence_paths']=[x for x in aa['evidence_paths'] if x['event']!=ev]
                    elif cut=='middle_revision':
                        for e in aa['expectations']:e['course_value_revisions']=[v for v in e.get('course_value_revisions',[]) if v['id']!=middle['id']]
                    elif cut=='middle_exercise':
                        ev=next(q['related_exercised_affect_use']['event_ref'] for q in stage['third_options'] if q.get('related_exercised_affect_use'));aa['evidence_paths']=[x for x in aa['evidence_paths'] if x['event']!=ev]
                    else:
                        for e in aa['expectations']:e['course_value_revisions']=[v for v in e.get('course_value_revisions',[]) if v['id']!=third['id']]
                    expected_paid='APPROACH' if reconstitution.startswith('third_dep') or cut=='third_revision' else 'WITHHOLD';expected_unpaid='APPROACH' if cut in ('first_exercise','middle_revision') else 'WITHHOLD'
                    self.assertEqual(orientation(aa),{'REMUNERATED_SINGING':expected_paid,'UNPAID_SINGING':expected_unpaid},cut);thirdcuts.append(cut)
            r.background(5,[]);r.step('a',requested_action='REST');self.assertEqual(work_permission(world(),'a','home',operation='SING'),'QUALIFIED_WORK_CONTRACT_ACTIVE')
            frozen=(world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((world(),r.ledger.actors()),frozen);before=world()['accounts']['a'];stage['probe']='third_after';q=r.step('a');stage['probe']=None;self.assertEqual((q['attempt'],q['status']),('WAIT' if second_paid_changed else 'SING','PERFORMED'));self.assertEqual(world()['accounts']['a']-before,0. if second_paid_changed else .25);self.assertTrue(r.verify()['valid'])
            # Actual voluntary third-revised paid course, then a distinct receiving activity.
            stage['third_revision_ref']=third['id'];r.step('a',requested_action='REST')
            if reconstitution!='third_dep_no_exercise':
                stage['choice']='paid';q=r.step('a');stage['choice']=None;self.assertEqual((q['attempt'],q['status']),('SING','PERFORMED'))
            else:
                q=r.step('a');self.assertEqual((q['attempt'],q['status']),('WAIT','PERFORMED'))
            before_receive=digest({'world':world(),'body':actor()['body'],'others':{k:v for k,v in r.ledger.actors().items() if k!='a'}})
            stage['probe']='receive_form';q=r.step('a',requested_action='REST') if reconstitution=='third_dep_requested_receiving' else r.step('a');stage['probe']=None;self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
            from um_sorok_organism.historical_formation import historical_form_standing
            formed=reconstitution in ('third_dep','third_direct');self.assertEqual('reciprocal-recovery-form' in actor()['forms'],formed)
            post_receive=digest({'world':world(),'body':actor()['body'],'others':{k:v for k,v in r.ledger.actors().items() if k!='a'}});cuts4=[]
            if formed:
                aa=actor();f=aa['forms']['reciprocal-recovery-form'];self.assertTrue(historical_form_standing(aa,f));source=f['historical_formation']['exercised_affect_use'];self.assertEqual(source['exercised_course_revision_receipt']['revision_ref'],third['id'])
                for cut in ('first_exercise','middle_revision','middle_exercise','third_revision','third_exercise','receiving_episode'):
                    a=deepcopy(aa);ff=a['forms']['reciprocal-recovery-form']
                    if cut=='first_exercise':ev=middle['basis']['related_exercised_affect_use']['event_ref'];a['evidence_paths']=[x for x in a['evidence_paths'] if x['event']!=ev]
                    elif cut=='middle_revision':
                        for e in a['expectations']:e['course_value_revisions']=[v for v in e.get('course_value_revisions',[]) if v['id']!=middle['id']]
                    elif cut=='middle_exercise':ev=next(q['related_exercised_affect_use']['event_ref'] for q in stage['third_options'] if q.get('related_exercised_affect_use'));a['evidence_paths']=[x for x in a['evidence_paths'] if x['event']!=ev]
                    elif cut=='third_revision':
                        for e in a['expectations']:e['course_value_revisions']=[v for v in e.get('course_value_revisions',[]) if v['id']!=third['id']]
                    elif cut=='third_exercise':a['evidence_paths']=[x for x in a['evidence_paths'] if x['event']!=source['event_ref']]
                    else:a['lived_genesis_episodes']=[x for x in a['lived_genesis_episodes'] if x['event_ref']!=f['historical_formation']['event']]
                    standing=historical_form_standing(a,ff);self.assertEqual(standing,reconstitution=='third_direct' and cut in ('first_exercise','middle_revision','middle_exercise'),cut);cuts4.append({'cut':cut,'standing':standing})
            frozen=(world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((world(),r.ledger.actors()),frozen);rest0=actor()['body']['rest'];stage['probe']='cold_form';q=r.step('a');stage['probe']=None;self.assertEqual((q['attempt'],q['status']),('REST' if formed else 'WAIT','PERFORMED'));self.assertTrue(r.verify()['valid'])
            return {'arm':reconstitution,'before2':before2,'second_matched':second_matched,'before3':before3,'match3':match3,'before_receive':before_receive,'post_receive':post_receive,'formed':formed,'cold':q['attempt'],'rest_before':rest0,'rest_after':actor()['body']['rest'],'cuts':cuts4,'original_pair_unchanged':{k:v[1] for k,v in carriers(actor()).items()}=={k:v[1] for k,v in original.items()}}
        finally:r.close()
''' + s[end:]
ns={'__name__':'derived_pressure','sys':sys};exec(compile(s,'<derived_pressure>','exec'),ns)
with tempfile.TemporaryDirectory() as d:
 rows=[ns['RemuneratedCulturalCourse']().arm(Path(d)/r,'affect','sanction',r) for r in ('third_dep','third_direct','third_dep_decline_formation','third_dep_no_exercise','third_dep_requested_receiving')]
 matched=[r for r in rows if r['arm']!='no_exercise'];
 if len({r['before2'] for r in matched})!=1 or len({r['second_matched'] for r in matched if 'second_matched' in r})!=1 or len({r['before3'] for r in matched})!=1 or len({r['match3'] for r in matched})!=1:raise RuntimeError('matched second world/body/others lost')
matched=[r for r in rows if r['arm'] not in ('third_dep_no_exercise','third_dep_requested_receiving')];
if len({r['before_receive'] for r in matched})!=1 or len({r['post_receive'] for r in matched})!=1:raise RuntimeError('matched receiving world/body/others lost')
print(json.dumps(rows,sort_keys=True,indent=2))
