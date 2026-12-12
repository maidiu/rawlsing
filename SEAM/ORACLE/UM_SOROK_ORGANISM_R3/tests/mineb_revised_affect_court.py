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
rep('offered=[];seen=[]','offered=[];seen=[];observed={};probe_offers={};stage.update(sanction=False,probe=None,inspect_notice=None,adapted="adapted" in sys.argv);reconstitution_offers=[];reconstitution_candidates=[]')
rep("                if p['actor']['id']!='a':return {'task':task,'action':'WAIT'}", """                if p['actor']['id']!='a':
                    if p['actor']['id']=='b' and stage['sanction'] and pressure!='abstain':
                        target='a' if pressure=='sanction' else 'c'
                        q,=[x for x in p['practical_options'] if x['operation']=='SUSPEND_WAGE_WORK' and x['world_request'].get('addressed_party_ref')==target]
                        return {'task':task,'practical_option_id':q['option_id']}
                    return {'task':task,'action':'WAIT'}
                if stage['inspect_notice']:
                    q,=[q for q in p['practical_options'] if q.get('operation')=='INSPECT' and q.get('world_request',{}).get('material_object_ref')==stage['inspect_notice']]
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage['probe']=='rest_receive':return {'task':task,'action':'REST'}
                if stage['probe']=='cold_rest':
                    q=[q for q in p['practical_options'] if q.get('project_id')=='sing-rest' and q['operation']=='REST'];return {'task':task,'practical_option_id':q[0]['option_id']} if q else {'task':task,'action':'WAIT'}
                if stage['probe']:
                    rows=[q for q in p['practical_options'] if q.get('project_id') and q['operation']=='SING' and q.get('singing_course_context')]
                    rows=[q for q in rows if q['world_request'].get('addressed_party_ref') is None and q['world_request'].get('material_object_ref') is None]
                    observed[stage['probe']]=deepcopy(rows)
                    paid=[q for q in rows if q['singing_course_context']['kind']=='REMUNERATED_SINGING']
                    ordinary=[q for q in rows if q['singing_course_context']['kind']=='UNPAID_SINGING']
                    self.assertEqual(len(ordinary),1)
                    if reconstitution=='unpaid_exercise' and stage['probe']=='after':return {'task':task,'practical_option_id':ordinary[0]['option_id']}
                    # Same controlled policy in every arm, both carrier orientations matter.
                    accepted=[q for q in paid+ordinary if any(x['course_orientation']=='APPROACH' for x in q.get('course_affective_organizations',[]) if x.get('basis',{}).get('singing_course_context')) and not any(x['course_orientation']=='WITHHOLD' for x in q.get('course_affective_organizations',[]))]
                    return {'task':task,'practical_option_id':accepted[0]['option_id']} if accepted else {'task':task,'action':'WAIT'}""")
rep("                if p['actor']['id']!='a':return {'task':task,'candidates':[]}","""                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if stage['inspect_notice']:
                    qs=[q for q in p.get('historically_possible_course_affect_revisions',[]) if not q.get('related_exercised_affect_use')];reconstitution_offers.extend(deepcopy(qs));reconstitution_candidates.append(deepcopy(p))
                    self.assertEqual(len(qs),2 if pressure=='sanction' and mode=='affect' else 0)
                    kinds={'paid':['REMUNERATED_SINGING'],'unpaid':['UNPAID_SINGING'],'unpaid_exercise':['UNPAID_SINGING'],'both':['REMUNERATED_SINGING','UNPAID_SINGING'],'reverse':['UNPAID_SINGING','REMUNERATED_SINGING'],'decline_descendant':['REMUNERATED_SINGING','UNPAID_SINGING'],'requested_receiving':['REMUNERATED_SINGING','UNPAID_SINGING'],'repeat':['REMUNERATED_SINGING','UNPAID_SINGING'],'missingissuer':['REMUNERATED_SINGING','UNPAID_SINGING'],'duplicate':['REMUNERATED_SINGING','REMUNERATED_SINGING']}.get(reconstitution,[])
                    if stage.get('second_inspection'):kinds=['REMUNERATED_SINGING']
                    if qs and kinds:
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        field='historically_possible_course_affect_revisions';ds=[];cs=[]
                        for target in kinds:
                            q,=[q for q in qs if q['target_singing_course_context']['kind']==target];v={'affect_name':'changed practical valuation','personal_sense':'The encountered public statement can change how this course matters in relation to the other course.','course_orientation':'APPROACH' if target=='REMUNERATED_SINGING' and not stage.get('second_inspection') else 'WITHHOLD'}
                            cs.append({'kind':'REVISE_ACTIVITY_AFFECT','basis':q,**v});ds.append({'offer':field,'index':qs.index(q),'construct':'COURSE_AFFECT_REVISION','augment':v})
                        if reconstitution=='duplicate':return {'task':task,'candidates':cs}
                        native=expand_development_decisions(p,{'task':'development','decisions':ds})
                        self.assertEqual(native['candidates'],cs);return native
                    return {'task':task,'candidates':[]}
                if stage['probe']=='rest_receive':
                    rows=[q for q in p.get('historically_exercised_affect_sources',[]) if q.get('exercised_course_revision_receipt')];observed['revised_sources']=deepcopy(rows)
                    expected=stage['adapted'] and reconstitution in ('paid','both','reverse','decline_descendant','repeat','unpaid_exercise');self.assertEqual(bool(rows),expected)
                    if not rows or reconstitution=='decline_descendant':return {'task':task,'candidates':[]}
                    q,=rows;e=p['experience'];sign,=[z for z in e['perceived_cues'] if z.get('kind')=='performed_rest' and z.get('source_actor')=='a']
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_affect_source_ref':q['id'],'retain_current_receipt_witness':True},'form':{'id':'singing-and-recovery','kind':'MEDIATOR','content':'The changed significance of singing can be part of maintaining my own bodily recovery.','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']}},'new_undertaking':{'id':'sing-rest','object':'Recovery as a distinct part of vocal life','motive':'Maintain my capacity beyond the remuneration of a performance','means':['REST'],'priority':.8}}]}
                if stage['probe']:
                    probe_offers[stage['probe']]={'activity':deepcopy(p.get('historically_possible_activity_affects',[])), 'relation':deepcopy(p.get('historically_possible_reconstitutive_relation_revisions',[])), 'signs':deepcopy(p['experience']['perceived_cues'])}
                    return {'task':task,'candidates':[]}""")
rep("w['accounts']['music_venue']=.1 if mode=='shortfall' else 2.","w['accounts']['music_venue']=4.")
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
            if reconstitution in ('missingissuer','duplicate'):
                orig=native.admit
                def missing(*a,**kw):return orig(*a,**{**kw,'issued_course_affect_revisions':kw['issued_course_affect_revisions'][:1]})
                from contextlib import nullcontext
                with (patch.object(native,'admit',missing) if reconstitution=='missingissuer' else nullcontext()):
                    with self.assertRaisesRegex(InvalidDevelopment,'COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY'):r.step('a')
                self.assertEqual((world(),r.ledger.actors(),r.ledger.events()),prior);self.assertTrue(r.verify()['valid']);return {'arm':reconstitution,'atomic_refusal':True,'pre':pre_digest}
            inspected=r.step('a');stage['inspect_notice']=None
            self.assertEqual((inspected['attempt'],inspected['status'],inspected['objective_outcome']),('INSPECT','PERFORMED','PUBLIC_NOTICE_INSPECTED'));self.assertEqual(len(reconstitution_offers),2)
            pay=reconstitution in ('paid','both','reverse','decline_descendant','requested_receiving','repeat');unpay=reconstitution in ('unpaid','unpaid_exercise','both','reverse','decline_descendant','requested_receiving','repeat');expected={'REMUNERATED_SINGING':'APPROACH' if pay else 'WITHHOLD','UNPAID_SINGING':'WITHHOLD' if unpay else 'APPROACH'};self.assertEqual(orientation(actor()),expected)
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
            self.assertEqual((result['attempt'],result['status']),('SING' if pay or not unpay or reconstitution=='unpaid_exercise' else 'WAIT','PERFORMED'));self.assertEqual(world()['accounts']['a']-before,.25 if pay else 0.);self.assertEqual(claim_count()-n,int(pay))
            self.assertEqual({q['singing_course_context']['kind']:[f['course_orientation'] for f in q['course_affective_organizations'] if f.get('basis',{}).get('singing_course_context')] for q in observed['after']},{k:[v] for k,v in expected.items()});self.assertEqual({k:v[1] for k,v in carriers(actor()).items()},{k:v[1] for k,v in original.items()});self.assertTrue(r.verify()['valid'])
            # Continue the same actual history through a distinct receiving operation.
            from um_sorok_organism.historical_formation import historical_form_standing
            from um_sorok_organism.expectation_afterlife import exercised_affect_source_rows
            initial_expected=stage['adapted'] and (pay or reconstitution=='unpaid_exercise');pre_rows=[q for q in exercised_affect_source_rows(actor(),'home',world()['clock']+1) if q.get('exercised_course_revision_receipt')];self.assertEqual(bool(pre_rows),initial_expected)
            stage['probe']='rest_receive';q=r.step('a',requested_action='REST') if reconstitution=='requested_receiving' else r.step('a');stage['probe']=None
            self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'));formed=initial_expected and reconstitution not in ('decline_descendant','requested_receiving');self.assertEqual('singing-and-recovery' in actor()['forms'],formed)
            newcuts=[];source=None;after_revision=None
            if formed:
                state=actor();f=state['forms']['singing-and-recovery'];self.assertTrue(historical_form_standing(state,f));source=f['historical_formation']['exercised_affect_use'];receipt=source['exercised_course_revision_receipt'];self.assertEqual(receipt['singing_course_context']['kind'],'UNPAID_SINGING' if reconstitution=='unpaid_exercise' else 'REMUNERATED_SINGING');self.assertEqual(source['operation'],'SING')
                ev=source['event_ref'];rid=receipt['revision_ref'];rev=next(q for e in state['expectations'] for q in e.get('course_value_revisions',[]) if q['id']==rid)
                for cutname in ('revision','inspection','course_path','context','frozen_revision','selected_option','course_sign','participation','operational_receipt','current_receipt'):
                    aa=deepcopy(state);ff=aa['forms']['singing-and-recovery'];p=next(q for q in aa['evidence_paths'] if q['event']==ev)
                    if cutname=='revision':
                        for e in aa['expectations']:
                            if e.get('course_value_revisions'):e['course_value_revisions']=[q for q in e['course_value_revisions'] if q['id']!=rid]
                    elif cutname=='inspection':aa['notice_exposures']=[q for q in aa['notice_exposures'] if q['id']!=rev['basis']['notice_exposure_ref']]
                    elif cutname=='course_path':aa['evidence_paths']=[q for q in aa['evidence_paths'] if q['event']!=ev]
                    elif cutname=='context':p['singing_course_context']={'kind':'INVENTED_CONTEXT'}
                    elif cutname=='frozen_revision':p['selected_exercised_affect_candidates_analytic_only'][0]['course_revision_ref']='invented'
                    elif cutname=='selected_option':p['practical_option_ref']='invented'
                    elif cutname=='course_sign':p['lived_affect_signs_analytic_only']=[q for q in p['lived_affect_signs_analytic_only'] if q['ref']!=receipt['received_course_sign_ref']]
                    elif cutname=='participation':aa['participation_history']=[q for q in aa['participation_history'] if q['event_ref']!=ev]
                    elif cutname=='operational_receipt':
                        project=next(q for q in aa['projects'] if q['id']==source['project_ref']);project['operational_history']=[q for q in project['operational_history'] if q['event']!=ev]
                    else:aa['evidence_paths']=[q for q in aa['evidence_paths'] if q['event']!=ff['historical_formation']['event']]
                    self.assertFalse(historical_form_standing(aa,ff),cutname);newcuts.append(cutname)
            if reconstitution=='repeat':
                stage.update(sanction=True,second_inspection=True);old={q['id'] for q in world()['public_notices']};second=r.step('b');stage['sanction']=False;self.assertEqual((second['attempt'],second['status']),('SUSPEND_WAGE_WORK','PERFORMED'))
                new,=[q['id'] for q in world()['public_notices'] if q['id'] not in old and q.get('public_terms')==['employment_suspension','income_access']];stage['inspect_notice']=new;self.assertEqual(r.step('a')['status'],'PERFORMED');stage['inspect_notice']=None
                self.assertEqual(orientation(actor())['REMUNERATED_SINGING'],'WITHHOLD')
                if formed:
                    self.assertTrue(historical_form_standing(actor(),actor()['forms']['singing-and-recovery']));self.assertEqual(actor()['forms']['singing-and-recovery']['historical_formation']['exercised_affect_use'],source);after_revision='original exercise still standing despite later reversal'
                # Current cue-dependent recruitment is separate from historical standing.
                stage['probe']='cold_rest';expired=r.step('a');stage['probe']=None;self.assertEqual((expired['attempt'],expired['status']),('WAIT','PERFORMED'))
                # A fresh separately elected ordinary REST restores local cues, not the old paid orientation.
                stage['action']='REST';self.assertEqual(r.step('a')['status'],'PERFORMED');stage['action']='WAIT'
                self.assertEqual(orientation(actor())['REMUNERATED_SINGING'],'WITHHOLD')
            frozen=(world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((world(),r.ledger.actors()),frozen);stage['probe']='cold_rest';q=r.step('a');stage['probe']=None;self.assertEqual((q['attempt'],q['status']),('REST' if formed else 'WAIT','PERFORMED'));self.assertTrue(r.verify()['valid'])
            return {'arm':reconstitution,'formed':formed,'cold':q['attempt'],'source_rows':len(pre_rows),'newcuts':newcuts,'later_revision':after_revision,'historical_course_use':source['exercised_course_revision_receipt'] if source else None}

        finally:r.close()
''' + s[end:]
ns={'__name__':'derived_pressure','sys':sys};exec(compile(s,'<derived_pressure>','exec'),ns)
with tempfile.TemporaryDirectory() as d:
 rows=[ns['RemuneratedCulturalCourse']().arm(Path(d)/r,'affect','sanction',r) for r in ('decline','paid','unpaid','both','reverse','decline_descendant','requested_receiving','repeat','unpaid_exercise')]
print(json.dumps(rows,sort_keys=True,indent=2))
