"""A-G15: H30 disposable candidate, two owner files; no production write.
Acquired cultural and practical standing persists across independent station failure,
repair and reassignment. Controlled callbacks; no live provider, no engineering writes.
"""
from copy import deepcopy
from pathlib import Path
import tempfile,json,hashlib
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction,temporal_material_gate_boundaries
from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND
from um_sorok_organism.historical_formation import historical_form_standing,exercised_formation_source_rows

def req(ok,what):
    if not ok: raise AssertionError(what)

def arm(db,adapt,admit,support,home_mode='qualified',repair_mode='alternate',invite_other='teacher',compare_wanted=None):
    ctl={'stage':'quiet','object':None,'support':'MAKE_SPACE'}
    def choose(p,project,op):
        rows=[q for q in p.get('practical_options',[]) if q.get('project_id')==project and q['operation']==op and not q.get('invited_actor_refs') and q['world_request'].get('addressed_party_ref') is None]
        if not rows:return {'task':'actor_attempt','action':'WAIT'}
        return {'task':'actor_attempt','practical_option_id':rows[0]['option_id']}
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        who=p['actor']['id'];stage=ctl['stage']
        if task=='actor_attempt':
            if who=='teacher' and p.get('requesting_actor'):return {'task':task,'action':ctl['support']}
            if who=='boarder' and p.get('requesting_actor'):return {'task':task,'action':'WAIT'}
            if who=='boarder' and stage in ('invest-first','invest-second'):
                obj=ctl['first' if stage=='invest-first' else 'second']
                q,=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE' and q['world_request']['material_object_ref']==obj]
                return {'task':task,'practical_option_id':q['option_id']}
            if who=='boarder' and stage=='repair':
                rows=[q for q in p['practical_options'] if q['operation']=='REPAIR' and q['world_request'].get('material_object_ref')]
                ctl['repair_options']=deepcopy(rows)
                wanted=[q for q in rows if q.get('acquired_object_orientations')==['SUSTAIN']]
                if not wanted:return {'task':task,'action':'WAIT'}
                q,=wanted;return {'task':task,'practical_option_id':q['option_id']}
            if who=='nadia':
                if stage=='compare-original':
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE' and q['operation']=='INSPECT' and q['world_request']['material_object_ref']==ctl['first']]
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage=='inspect-repaired':
                    rows=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q.get('grounds_status')=='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE']
                    ctl['inspect_options']=deepcopy(rows)
                    # Actual currently accessible repair sign, not the private cause, hidden world state or caller object.
                    signs=[q for q in p['accessible']['cues'] if q.get('kind')=='performed_repair' and q.get('source_actor')=='boarder']
                    ctl['repair_signs']=deepcopy(signs)
                    if not signs:return {'task':task,'action':'WAIT'}
                    sign,=signs
                    q,=[q for q in rows if q['world_request']['material_object_ref']==sign['material_object_ref']]
                    ctl['chosen_inspect']=q['world_request']['material_object_ref']
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage=='binding-probe':
                    ctl['sing_options']=deepcopy([q for q in p['practical_options'] if q['operation']=='SING' and q.get('project_id')=='return-to-song'])
                    ctl['ensemble']=deepcopy(p.get('ensemble_options',[]))
                    offers=[q for q in ctl['sing_options'] if q.get('grounds_status')=='HISTORICALLY_SITUATED_OBJECT_INVITATION']
                    ctl['invitation_offers']=deepcopy(offers)
                    if ctl.get('force_bad_option'):return {'task':task,'practical_option_id':ctl['force_bad_option']}
                    if not ctl.get('chosen_inspect'):return {'task':task,'action':'WAIT'}
                    req(offers,'AG15_REQUIRED_ACTOR_BOUND_OBJECT_OTHER_OPTIONS_ABSENT')
                    if compare_wanted is not None:
                        q,=[q for q in offers if q.get('acquired_object_orientations')==['SUSTAIN'] and q['world_request']['addressed_party_ref']==invite_other]
                    else:
                        q,=[q for q in offers if q['world_request']['material_object_ref']==ctl['chosen_inspect'] and q['world_request']['addressed_party_ref']==invite_other]
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage in ('learn','inquiry'):
                    grade='UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE' if stage=='learn' else 'ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE'
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')==grade and q['world_request'].get('material_object_ref')==ctl['object']]
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage=='form':return choose(p,'movement','SING')
                if stage in ('open','replace'):return choose(p,'return-to-song','SING')
                if stage=='practice':return choose(p,'movement','PRACTICE')
                if stage=='later':return choose(p,'continue-practice','PRACTICE')
                if stage=='home-receive':return choose(p,'home-orient','ORIENT')
                if stage=='home-later':return choose(p,'notice-home','ORIENT')
            return {'task':task,'action':'WAIT'}
        req(task=='development',task)
        if who=='boarder' and stage in ('invest-first','invest-second'):
            obj=ctl['first' if stage=='invest-first' else 'second']
            offers=p.get('historically_possible_material_meanings',[])
            refs={q['material_object_ref'] for q in offers};req(obj in refs,('received object',refs))
            if repair_mode=='abstain':return {'task':task,'candidates':[]}
            keep=ctl['second'] if repair_mode=='alternate' else ctl['first']
            return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':obj,'orientation':'SUSTAIN' if obj==keep else 'WITHHOLD'} for obj in [obj]]}
        if who!='nadia':return {'task':task,'candidates':[]}
        exp=p['experience'];cs=[]
        if compare_wanted and stage in ('compare-original','inspect-repaired'):
            obj=ctl['first'] if stage=='compare-original' else ctl['chosen_inspect']
            req(any(q['material_object_ref']==obj for q in p.get('historically_possible_material_meanings',[])),'own material offer')
            wanted=ctl['first' if compare_wanted=='original' else 'second']
            return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':obj,'orientation':'SUSTAIN' if obj==wanted else 'WITHHOLD'}]}
        if stage=='learn':cs=p.get('historically_possible_cultural_references',[])
        if stage=='form' and exp.get('own_action')=='SING':
            q,=[q for q in p.get('historically_exercised_cultural_inquiry_sources',[]) if q['object_ref']==ctl['object']]
            sign,=[c for c in exp['perceived_cues'] if c.get('kind')=='performed_sing' and c.get('source_actor')=='nadia']
            presence,=[c for c in exp['perceived_cues'] if c.get('kind')=='coactor_present' and c.get('source_actor')=='teacher']
            cs=[{'kind':'ADD_FORM','formation_basis':{'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']],'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_cultural_inquiry_source_ref':q['id']},'form':{'id':'shared-song','kind':'MEDIATOR','content':'Return to a shared occasion for expression.','cues':['teacher'],'enables':['SING'],'scope':{'locations':['hall']}},'new_undertaking':{'id':'return-to-song','object':'Return to expressive activity','motive':'Another occasion for expression','means':['SING'],'priority':.8}}]
        if stage=='practice' and exp.get('own_action')=='PRACTICE' and exp.get('status')=='PERFORMED':
            q,=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='shared-song']
            if admit:
                sign,=[c for c in exp['perceived_cues'] if c.get('kind')=='performed_practice' and c.get('source_actor')=='nadia']
                presence,=[c for c in exp['perceived_cues'] if c.get('kind')=='coactor_present' and c.get('source_actor')=='teacher']
                cs=[{'kind':'ADD_FORM','formation_basis':{'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':['shared-song'],'exercised_form_source_refs':['shared-song']},'source_links':[{'source_form_ref':'shared-song','relation':'DERIVED_FROM'}],'form':{'id':'practice-after-song','kind':'MEDIATOR','content':'Return to bodily practice following an expressive occasion.','cues':['teacher'],'enables':['PRACTICE'],'scope':{'locations':['hall']}},'new_undertaking':{'id':'continue-practice','object':'Take up further movement practice','motive':'Return to movement','means':['PRACTICE'],'priority':.9}}]
        if stage=='home-receive':
            offers=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='practice-after-song']
            ctl['home_offers']=deepcopy(offers)
            if (offers and home_mode=='qualified') or home_mode=='independent':
                q=offers[0] if offers else None;sign,=[c for c in exp['perceived_cues'] if c.get('kind')=='performed_orient' and c.get('source_actor')=='nadia']
                cs=[{'kind':'ADD_FORM','formation_basis':{'experience_ref':exp['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['prior_episode_ref']] if home_mode=='qualified' else [],'source_form_refs':['practice-after-song'] if home_mode=='qualified' else [],**({'exercised_form_source_refs':['practice-after-song']} if home_mode=='qualified' else {})},'form':{'id':'notice-home-form','kind':'MEDIATOR','content':'The repeated movement in the hall suggests another occasion to attend to familiar surroundings.','cues':['performed_orient'],'enables':['ORIENT'],'scope':{'locations':['home']}},'new_undertaking':{'id':'notice-home','object':'Another occasion to notice familiar surroundings','motive':'Attend again in this setting','means':['ORIENT'],'priority':.9}}]
        return {'task':task,'candidates':cs}
    def rt():return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
    r=rt()
    def w():return r.ledger.world()[1]
    def n():return r.ledger.actor('nadia')[1]
    def rows():return [x for x in w()['positioned_material_records'] if x['kind']==PRACTICE_OPENING_KIND]
    def gate(a='nadia'):return evaluate_material_conjunction(w(),a,'hall','PRACTICE')['decision']
    def act(a,op,expect='PERFORMED',**kw):
        x=r.step(a,requested_action=op,**kw);req(x['status']==expect,(a,op,x));return x
    def selected(op,expect='PERFORMED',**kw):
        x=r.step('nadia',**kw);req((x['attempt'],x['status'])==(op,expect),(ctl['stage'],op,x));return x
    def make(a):
        old=set(w()['material_objects']);stock=w()['sites']['hall']['stock'];act(a,'MAKE_OBJECT');q,=set(w()['material_objects'])-old;req(w()['sites']['hall']['stock']==stock-2,'production cost');return q
    try:
        world=blank_world();board=world['institutions']['hall_board'];board['members']=['teacher'];world['sites']['hall'].update(access='public',stock=8,material_use_grants=['teacher','boarder'])
        charter={'id':'hall:practice','source_ref':'fiction:ag13-station','duration_ticks':70,'concurrent_places':1,'material_minimum_condition':.55}
        if adapt:charter['reassign_station_within_place']=True
        board['practice_opening_procedure']=charter
        learner=newborn('nadia','Nadia');learner['body'].update(motor=.45,rest=1.,nutrition=.95);learner['projects']=[{'id':'movement','object':'ordinary bodily and vocal practice','means':['SING','PRACTICE'],'status':'active'},{'id':'home-orient','object':'ordinary attention to surroundings','means':['ORIENT'],'status':'active'}]
        teacher=adult('teacher','Teacher');teacher['projects']=[{'id':'culture','object':'share cultural activity','means':['MAKE_SPACE','SPEAK','MAKE_OBJECT'],'status':'active'}]
        people=[learner,teacher,adult('boarder','Boarder'),adult('other','Other')]
        for a in people:a['location']='hall';a['body'].update(rest=1.,nutrition=.95)
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':charter['source_ref'],'positions':[],'rules':[{'id':'practice-window','operation':'PRACTICE','location':'hall','source_ref':charter['source_ref'],'effective_from':0,'effective_until':None,'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':charter['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
        admit_authored_structural_history(world,{a['id'] for a in people},spec);r.ledger.initialize(world,people,source_seals=[('hall_charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':charter})])
        for a in people:
            if w()['positions'][a['id']]!='hall':act(a['id'],'MOVE',object_ref='hall')
        first=make('teacher');ctl['object']=first;act('teacher','SPEAK',object_ref=first)
        ctl['stage']='learn';selected('INSPECT');ctl['stage']='inquiry';selected('INSPECT');ctl['stage']='form';selected('SING');req(not rows(),'formation is not grant')
        ctl['stage']='open';selected('SING',target='teacher',object_ref=first);original,=deepcopy(rows());req(gate()=='PERMITTED_BY_ALL_RULES','initial grant');req(original['station_object_ref']==first,'initial station')
        ctl['stage']='practice';selected('PRACTICE')
        req(('practice-after-song' in n()['forms'])==admit,'formation admission')
        frozen_song=deepcopy(n()['forms']['shared-song']);frozen_practice=deepcopy(n()['forms'].get('practice-after-song'))
        ctl['stage']='quiet';second=make('boarder');ctl.update(first=first,second=second);act('other','INSPECT',object_ref=second);act('other','SING',target='teacher',object_ref=second);req(gate('other')=='BLOCKED','capacity')
        current=w();bound=next(x['at'] for x in temporal_material_gate_boundaries(current,'nadia','hall','PRACTICE',current['clock'],current['clock']+30) if x['after_decision']=='BLOCKED');r.background(bound-current['clock'],[])
        req(gate()=='BLOCKED','wear gate');req(w()['material_objects'][second]['condition']<.55,'worn second');
        for a in ('nadia','teacher','other','boarder'):act(a,'REST')
        before=n()['body']['motor'];act('nadia','PRACTICE','BLOCKED');req(n()['body']['motor']==before,'no blocked gain')
        req(historical_form_standing(n(),n()['forms']['shared-song']),'old purpose standing after wear')
        if admit:req(historical_form_standing(n(),n()['forms']['practice-after-song']),'practice standing after wear')
        act('nadia','INSPECT',object_ref=second);ctl['stage']='replace';selected('SING',target='teacher',object_ref=second);req(rows()==[original],'worn alternate cannot grant')
        if compare_wanted:
            ctl['stage']='compare-original';selected('INSPECT')
        for phase in ('invest-first','invest-second'):
            ctl['stage']=phase;res=r.step('boarder');req(res['attempt']=='INSPECT' and res['status']=='PERFORMED','comparative receipt')
        before_repairs=deepcopy(w()['material_objects']);stock=w()['sites']['hall']['stock'];preworld=hashlib.sha256(json.dumps(w(),sort_keys=True).encode()).hexdigest();prebody=deepcopy(r.ledger.actor('boarder')[1]['body']);ctl['stage']='repair';result=r.step('boarder');
        expected=second if repair_mode=='alternate' else first if repair_mode=='original' else None
        req(result['attempt']==('REPAIR' if expected else 'WAIT'),result)
        req(w()['sites']['hall']['stock']==stock-int(expected is not None),'repair cost')
        for obj in (first,second):
            req((w()['material_objects'][obj]['condition']>before_repairs[obj]['condition'])==(obj==expected),('selected material effect',obj))
        req(gate()==('PERMITTED_BY_ALL_RULES' if repair_mode=='original' else 'BLOCKED'),'original objective access')
        ctl['stage']='inspect-repaired';selected('INSPECT' if expected else 'WAIT');req({q['world_request']['material_object_ref'] for q in ctl['inspect_options']}=={first,second},'two visible choices');req(ctl.get('chosen_inspect')==expected,'inspection follows actual personally accessible repair sign')
        ctl['stage']='binding-probe';ctl['support']=support
        preinvite_world=hashlib.sha256(json.dumps(w(),sort_keys=True).encode()).hexdigest()
        preinvite_body=deepcopy(n()['body'])
        plan=r.plan('nadia')
        offers=ctl['invitation_offers']
        chosen_obj=(first if compare_wanted=='original' else second) if compare_wanted else expected
        if compare_wanted:
            req({q['world_request']['material_object_ref'] for q in offers}=={first,second},'both historical material alternatives actually available')
            req({q['world_request']['material_object_ref'] for q in offers if q.get('acquired_object_orientations')==['SUSTAIN']}=={chosen_obj},'actor-relative orientation remains separately recruited')
        if expected:
            req((plan.action,plan.target,plan.object_ref)==('SING',invite_other,chosen_obj),('bound invitation',plan,offers))
            req(len({q['world_request']['addressed_party_ref'] for q in offers})>=2,'multiple personally received Others remain selectable')
            req(plan.practical_selection['selected_historical_object_invitation']['object_ref']==chosen_obj,'exact selected receipt')
            from um_sorok_organism.practical_difference import offer_historically_situated_object_invitations
            from um_sorok_organism.constitution import actor_access
            orig=n(); access=actor_access(orig,w());option=next(q for q in r.situated('nadia')['candidate_actions'] if q['action']=='SING')
            basis=plan.practical_selection['selected_historical_object_invitation'];ev=basis['inspection_event_ref']
            for field in ('evidence_paths','lived_genesis_episodes','object_encounters','participation_history'):
                detached=deepcopy(orig);detached[field]=[q for q in detached[field] if q.get('event',q.get('event_ref'))!=ev]
                negative=offer_historically_situated_object_invitations(detached,access,option)
                req(not any(q['historical_object_invitation_basis']['inspection_event_ref']==ev for q in negative),('severance',field,negative))
            without_other=deepcopy(access);without_other.cues[:]=[c for c in without_other.cues if not(c.get('kind')=='coactor_present' and c.get('source_actor')==invite_other)]
            req(not any(q['world_request']['addressed_party_ref']==invite_other for q in offer_historically_situated_object_invitations(orig,without_other,option)),'absent Other must not be offered')
            without_object=deepcopy(access);without_object.cues[:]=[c for c in without_object.cues if not(c.get('kind')=='material_object_present' and c.get('material_object_ref')==chosen_obj)]
            req(not any(q['world_request']['material_object_ref']==chosen_obj for q in offer_historically_situated_object_invitations(orig,without_object,option)),'absent object must not be offered')
            snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
            for method in (r.plan,r.step):
                try:method('nadia',target=invite_other,object_ref=chosen_obj)
                except ValueError as e:req('OBJECT_INVITATION_CANNOT_BE_EXTERNALLY_REBOUND' in str(e),str(e))
                else:raise AssertionError('caller rebound')
            ctl['force_bad_option']='forged-object-invitation'
            try:r.step('nadia')
            except ValueError as e:req('UNKNOWN_OR_AMBIGUOUS_PRACTICAL_OPTION_ID' in str(e),str(e))
            else:raise AssertionError('forged option')
            del ctl['force_bad_option'];req(snap==(r.ledger.world(),r.ledger.actors(),r.verify()['events']),'atomic negative')
            # Cold re-entry before the invitation, not merely after it.
            r.close();r=rt();req(snap==(r.ledger.world(),r.ledger.actors(),r.verify()['events']),'cold exact before invitation')
            x=selected('SING','PERFORMED' if support=='MAKE_SPACE' and invite_other=='teacher' else 'PARTIAL')
            rec=n()['evidence_paths'][-1]['selected_historical_object_invitation_analytic_only'];req(rec==basis,'exact durable selected invitation witness')
            req(not any(p.get('selected_historical_object_invitation_analytic_only') for p in r.ledger.actor(invite_other)[1]['evidence_paths']),'no copied private witness')
        else:
            req(plan.action=='WAIT' and not offers,'no actual selected inquiry, no bound invitation')
            x=selected('WAIT')
        invitation_status=x['status'] if expected else None
        actual=adapt and support=='MAKE_SPACE' and repair_mode=='alternate' and invite_other=='teacher' and chosen_obj==second;available=actual or repair_mode=='original';rr=rows();req(len(rr)==(2 if actual else 1),'successor count');req(rr[0]==original,'history preserved');req(gate('other')=='BLOCKED','no freed capacity')
        if actual:
            nxt=rr[1];req(nxt['replaces_opening_ref']==original['id'] and nxt['effective_until']==original['effective_until'] and nxt['station_object_ref']==second,'exact conserved successor')
        req(gate()==('PERMITTED_BY_ALL_RULES' if available else 'BLOCKED'),'new gate')
        snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt();req(snap==(r.ledger.world(),r.ledger.actors()),'cold exact continuity')
        req(n()['forms']['shared-song']==frozen_song,'song form unchanged');req(n()['forms'].get('practice-after-song')==frozen_practice,'practice form unchanged')
        ctl['stage']='later';x=r.step('nadia');later=x['attempt'];after=n()['body']['motor'];
        # We do not require a specific denied selection; availability filtering may prevent it.
        req(abs(after-before-(.008 if available and admit else 0.))<1e-7,('later motor',before,after,x));req(later=='PRACTICE' if available and admit else (later=='WAIT' or x['status']=='BLOCKED'),('later',x))
        later_status=x['status'];ctl['stage']='quiet';act('nadia','MOVE',object_ref='home');act('nadia','REST');ctl['stage']='home-receive';selected('ORIENT')
        expect_offer=available and admit;expect_home=(expect_offer and home_mode=='qualified') or home_mode=='independent';req(bool(ctl['home_offers'])==expect_offer,('home offers',ctl['home_offers'],expect_offer))
        req(('notice-home-form' in n()['forms'])==expect_home,'cross-setting formation')
        home_basis=None
        if expect_home:
            f=n()['forms']['notice-home-form'];req(historical_form_standing(n(),f),'home standing');b=f['historical_formation']
            if home_mode=='independent':req(not b.get('exercised_formation_uses') and not b.get('cross_setting_exercised_formation_receipt'),'no invented source')
        if expect_home and home_mode=='qualified':
            u,=b['exercised_formation_uses'];rec=b['cross_setting_exercised_formation_receipt'];req((u['location'],u['operation'],rec['location'],rec['operation'])==('hall','PRACTICE','home','ORIENT'),'distinct source receiving means')
            home_basis={'source_location':u['location'],'source_operation':u['operation'],'receiving_location':rec['location'],'receiving_operation':rec['operation'],'source_event':u['event_ref'],'source_project':u['project_ref']}
            bad=deepcopy(n());bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=u['event_ref']];req(not historical_form_standing(bad,bad['forms']['notice-home-form']),'source severance')
        snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt();req(snap==(r.ledger.world(),r.ledger.actors()),'cold home')
        ctl['stage']='home-later';y=r.step('nadia');req(y['attempt']==('ORIENT' if expect_home else 'WAIT'),('home later',y))
        req(r.verify()['valid'],'ledger validity')
        return {'pre_repair_world_sha256':preworld,'pre_repair_body':prebody,'inspection_selected':'alternate' if ctl.get('chosen_inspect')==second else 'original' if ctl.get('chosen_inspect')==first else 'none','repair_sign_count':len(ctl['repair_signs']),'repair_mode':repair_mode,'selected_repair': 'alternate' if expected==second else 'original' if expected==first else 'none','repair_options':[{ 'object':'alternate' if q['world_request']['material_object_ref']==second else 'original', 'orientations':q.get('acquired_object_orientations',[])} for q in ctl['repair_options']], 'actor_inspect_alternatives':len(ctl['inspect_options']), 'sing_object_bound':bool(expected),'invited_other':invite_other if expected else None,'invitation_options':len(offers),'selected_invitation_status':invitation_status,'comparison':compare_wanted,'selected_invitation_object':'original' if chosen_obj==first else 'alternate' if chosen_obj==second else None,'preinvite_world_sha256':preinvite_world,'preinvite_body':preinvite_body, 'adaptive_charter':adapt,'admitted_practice_purpose':admit,'support':support,'standing_song':historical_form_standing(n(),n()['forms']['shared-song']),'standing_practice':admit and historical_form_standing(n(),n()['forms']['practice-after-song']),'original_tenure':[original['effective_from'],original['effective_until']],'station_records':len(rr),'grant':actual,'later':later,'status':later_status,'home_mode':home_mode,'home_offer':bool(ctl['home_offers']),'home_formed':expect_home,'home_later':y['attempt'],'home_basis':home_basis,'before_motor':before,'after_motor':after,'stock':w()['sites']['hall']['stock'],'other_gate':gate('other')}
    finally:r.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        out=[arm(Path(d)/f'{i}.db',*a) for i,a in enumerate([(True,True,'MAKE_SPACE','qualified','alternate'),(True,True,'MAKE_SPACE','qualified','original'),(True,True,'MAKE_SPACE','qualified','abstain'),(True,True,'REFUSE','qualified','alternate'),(True,True,'MAKE_SPACE','qualified','alternate','boarder'),(True,True,'MAKE_SPACE','qualified','alternate','teacher','alternate'),(True,True,'MAKE_SPACE','qualified','alternate','teacher','original')])]
        req(len({q['pre_repair_world_sha256'] for q in out[:5]})==1,'matched world before repair');req(all(q['pre_repair_body']==out[0]['pre_repair_body'] for q in out[:5]),'matched adult body before repair');req(out[-2]['preinvite_world_sha256']==out[-1]['preinvite_world_sha256'] and out[-2]['preinvite_body']==out[-1]['preinvite_body'],'matched comparative world/body before invitation');print(json.dumps(out,sort_keys=True))
