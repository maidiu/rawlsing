"""B-G16: actual heterogeneous feeding re-situation; no transfer of title."""
import tempfile,shutil,json
from pathlib import Path
from um_sorok_organism.types import canonical
from um_sorok_organism.relational_metabolism import qualified_motifs,project_affective_motif
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from neighbor_runtime import NeighborEncounter
import mii,hashlib
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.food_access_struggle import can_draw_shared_food
from um_sorok_organism.development import InvalidDevelopment
from test_contradictory_life_campaign_r65 import proj,options,selection

def need(ok,label):
    if not ok: raise RuntimeError(label)

def run():
    ctl={'stage':'care','mode':'none','formed':False,'procedure':False,'blocked':False}
    def mediated(view):
        return [x for x in view['currents'] if x.get('kind')=='RELATIONALLY_MEDIATED_ACTION_CURRENT' and x.get('action') in ('SIGN_FOOD_PETITION','FEED') and x.get('relation_source_ref')=='caring']
    def policy(task,p):
        if task=='expression':
            need('private ordinary comparison' not in canonical(p),'private leaked into expression');return {'task':task,'surface':'Ordinary life.'}
        aid=p['actor']['id'];s=ctl['stage'];mode=ctl['mode']
        if task=='actor_attempt':
            if p.get('requesting_actor') is not None:return {'task':task,'action':'REFUSE'}
            if aid=='controller' and s in ('power','fresh_power','second_power'):return selection(task,options(p,'IMPOSE','impose_third')[0])
            if aid=='third' and s=='second':
                if mode=='alone':return {'task':task,'action':'WAIT'}
                return selection(task,options(p,'SIGN_FOOD_PETITION','petition')[0])
            if aid=='giver' and s.startswith('aff_'):
                if s in ('aff_receive','aff_motif'):
                    qs=[q for q in p.get('focal_encounter_options',[]) if q['encounter_kind']=='DIRECTED_VISITOR_SPEECH'];need(len(qs)==1,'focal options')
                    return {'task':task,'action':'ORIENT','focal_encounter_id':qs[0]['attention_id']}
                if s=='aff_compare':
                    qs=p.get('private_comparison_options',[]);a=[q for q in qs if q.get('affective_motif_object',{}).get('motif_ref')==ctl['aff_motif']];b=[q for q in qs if q.get('remembered_content_hypothesis')=='earlier own expressive activity' and not any(q.get(k) for k in ('affect_ref','relation_object','lived_affect_object','affective_motif_object'))];need(len(a)==len(b)==1,'private options')
                    return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':'private ordinary comparison'}
                if s in ('aff_origin','aff_exercise'):
                    opts=options(p,'SPEAK','ordinary');ctl['aff_exercise_opts']=deepcopy(opts)
                    if opts:return selection(task,opts[0])
                return {'task':task,'action':'WAIT'}
            if aid=='giver':
                if s in ('care','later_care'):return selection(task,options(p,'CARE','care_controller')[0])
                if s in ('blocked','feed','second_feed'):return selection(task,options(p,'FEED','feed_child')[0])
                if s=='local_wake':
                    if mode=='wait':return {'task':task,'action':'WAIT'}
                    return selection(task,options(p,'FEED','feed_local')[0])
                if s in ('local_first','local_second','local_later','local_final'):
                    ctl['local_mediated']=deepcopy(mediated(p['situated']))
                    if s in ('local_later','local_final') and (mode=='choose_wait' or not any(x['action']=='FEED' for x in ctl['local_mediated'])):return {'task':task,'action':'WAIT'}
                    return selection(task,options(p,'FEED','feed_local')[0])
                if s=='later':
                    opts=options(p,'SIGN_FOOD_PETITION')
                    ctl['later_options']=deepcopy(opts)
                    ctl['later_mediated']=deepcopy(mediated(p['situated']))
                    if ctl.get('choose_care_after_reopen'):return selection(task,options(p,'CARE','care_controller')[0])
                    if any(x['action']=='FEED' for x in ctl['later_mediated']):
                        opts=options(p,'FEED','feed_child');need(bool(opts),'no actual FEED option')
                        return selection(task,opts[0])
                    if ctl['later_mediated'] and opts:return selection(task,opts[0])
                    return selection(task,options(p,'CARE','care_controller')[0])
            return {'task':task,'action':'WAIT'}
        out=[]
        if aid=='giver' and s.startswith('aff_'):
            ex=p['experience'];own=ex.get('own_action');cs=[]
            if s=='aff_origin' and own=='SPEAK':
                signs=[q for q in ex['perceived_cues'] if 'speak' in q['tags']];eps=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==ex['ref']];need(bool(signs) and len(eps)==1,'origin receipt');ctl['aff_origin']=eps[0]['id']
                cs=[{'kind':'ADD_FORM','form':{'id':'expressive_origin','kind':'MEDIATOR','content':'The ordinary possibility of speaking here.','cues':['speak'],'enables':['SPEAK'],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['ordinary']},{'kind':'MEMORY','content':'earlier own expressive activity','cue_terms':['speak']}]
            elif s in ('aff_receive','aff_motif') and own=='ORIENT':
                signs=[q for q in ex['perceived_cues'] if q.get('kind')=='visitor_speech' and 'speech' in q['tags']];need(bool(signs),'speech received')
                b=[q for q in p['historically_possible_lived_affects'] if (s=='aff_motif' or q['current_cue_ref'] in {x['id'] for x in signs}) and q['object_affect_ref']==(None if s=='aff_receive' else ctl['aff'])];need(len(b)==1,'typed affect basis')
                cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b[0],'affect_name':'welcome' if s=='aff_receive' else 'ambivalence about welcome','personal_sense':'Company here is significant.' if s=='aff_receive' else 'A different sense of company.','course_orientation':'APPROACH' if s=='aff_receive' else 'WITHHOLD'}]
                if s=='aff_receive':
                    cs.append({'kind':'ADD_FORM','form':{'id':'expressive_meaning','kind':'MEDIATOR','content':'Company makes room for expression.','cues':['speech'],'enables':[],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id'] for q in signs],'prior_episode_refs':[ctl['aff_origin']],'source_form_refs':['expressive_origin']},'source_links':[{'source_form_ref':'expressive_origin','relation':'RECRUITS','direction':'FROM_NEW_FORM'}]})
                else:
                    ms=[q for q in p['historically_possible_affective_motifs'] if q['kind']=='ACQUIRE_RELATIONAL_MOTIF' and q['basis']['source_forms']==[ctl['aff'],'expressive_origin'] and q['basis']['mediated_action']=='SPEAK'];need(len(ms)==1,'affective motif basis');b=ms[0]
                    cs.append({'kind':'ACQUIRE_RELATIONAL_MOTIF','affective_motif_basis_ref':b['basis_ref'],'motif':{'source_forms':b['basis']['source_forms'],'locations':['workshop'],'cue_terms':[],'effects':[{'kind':'RELATION_MEDIATION','source':ctl['aff'],'target':'expressive_origin','relation':'SUPPORTS','mediated_action':'SPEAK','polarity':'APPROACH'}]}})
                q=p.get('historically_possible_focal_encounter_memory');need(bool(q),'focal memory');cs.append({'kind':'MEMORY','content':'affect occasion' if s=='aff_receive' else 'motif occasion','cue_terms':['speech'],'focal_encounter_ref':q['focal_encounter_ref']})
            elif s=='aff_compare':
                ms=[q for q in p['historically_possible_affective_motifs'] if q['kind']=='REORGANIZE_RELATIONAL_MOTIF'];need(len(ms)==1,'private motif revision');ctl['aff_compare_offer']=deepcopy(ms[0])
                if ctl['affect_mode']=='change':cs=[{'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':ctl['aff_motif'],'affective_motif_revision_basis_ref':ms[0]['basis_ref'],'new_relation':'INHIBITS','new_polarity':'WITHHOLD'}]
            return {'task':task,'candidates':cs}
        if aid=='giver':
            if s=='care':
                if not ctl['formed']:
                    out.append({'kind':'ADD_FORM','form':{'id':'caring','kind':'RELATIONAL_INVESTMENT','content':'Care for this particular person.','cues':['controller','coactor'],'enables':['CARE']}});ctl['formed']=True
                out+=p.get('historically_possible_care_practices',[])
            if s=='blocked' and not ctl['blocked']:
                out.append({'kind':'ADD_FORM','form':{'id':'frustrated','kind':'RELATIONAL_INVESTMENT','cues':['performed_feed'],'enables':['ORIENT']}})
                out.append({'kind':'ADD_FORM','form':{'id':'nourishment','kind':'RELATIONAL_INVESTMENT','content':'Nourishment of this child matters in my activity.','cues':['controller'],'enables':['FEED']}})
                out.extend({'kind':'LINK_FORMS','source':'caring','target':'frustrated','relation':rel,'contexts':[]} for rel in ('RECRUITS','SUPPORTS'));ctl['blocked']=True
            if s=='inspect' and p.get('experience',{}).get('own_action')=='INSPECT' and not ctl['procedure']:
                out.append({'kind':'ADD_FORM','form':{'id':'procedure','kind':'PRACTICE','content':'The inspected shared-food petition procedure.','cues':['public_notice_visible'],'enables':['SIGN_FOOD_PETITION']}});ctl['procedure']=True
            if s=='power':
                offers=p.get('historically_possible_care_authority_revaluations',[]);ctl['offers']=deepcopy(offers)
                if True:
                    need(bool(offers),'no qualified care witness offer')
                    q=next(x for x in offers if x['lived_care_authority_basis']['previous_situated_relation']=='RECRUITS')
                    if mode!='missing_revision':
                        out.append({'kind':'REVALUE_RELATION','relation_id':q['relation_id'],'lived_care_authority_basis':q['lived_care_authority_basis'],'new_relation':'CONFLICTS_WITH','interpretive_hypothesis':'Care can coexist with opposition to this received exercise of power.'})
                    out.append({'care_authority_relation_ref': 'invented' if mode=='bad_ref' else q['relation_id'], 'kind':'ACQUIRE_RELATIONAL_MOTIF','motif':{'source_forms':['caring','procedure'],'witnessed_source_actor_ref':'controller','locations':['home'],'effects':[{'kind':'RELATION_MEDIATION','source':'caring','target':'procedure','relation':'REVALUES','mediated_action':'SIGN_FOOD_PETITION','polarity':'APPROACH'}],'interpretive_hypothesis':'Because I care for this person, I cannot acquiesce in their coercive control of nourishment.'}})
                    if mode=='unissued':out[-1]['motif']['care_authority_mediation_basis']={}
            if s=='local_first' and p.get('experience',{}).get('own_action')=='FEED':
                out.append({'kind':'ADD_FORM','form':{'id':'local_nourishment','kind':'RELATIONAL_INVESTMENT','content':'Nourishing this particular other in the workshop.','cues':['local_child'],'enables':['FEED'],'scope':{'locations':['workshop'],'counterpart':'local_child'}}})
            lifecycle=p.get('historically_possible_care_authority_lifecycle_reorganizations',[])
            if s=='local_second':
                ctl['transfer_offers']=deepcopy([q for q in lifecycle if 'new_locations' in q.get('care_authority_refunction_basis',{})])
                if mode in ('wake','stay_dormant','wait','no_sleep','forge_wake','wrong_site'):
                    need(len(ctl['transfer_offers'])==1,'missing qualified transfer offer')
                    q=deepcopy(ctl['transfer_offers'][0]);q.pop('semantic_hypothesis_required_or_abstain');q['interpretive_hypothesis']='This prior care-mediated concern has a different concrete recipient and material course here.'
                    if mode=='forge':q['care_authority_refunction_basis']['new_locations']=['hall']
                    out.append(q)
            if s in ('local_later','local_wake','wrong_site'):
                statuses=[q for q in lifecycle if 'care_authority_lifecycle_basis' in q];ctl['local_statuses']=deepcopy(statuses)
                if s=='local_later' and mode!='no_sleep':
                    need(len(statuses)==1 and statuses[0]['status']=='DORMANT','local dormancy missing')
                    q=deepcopy(statuses[0]);q.pop('semantic_hypothesis_required_or_abstain');q['interpretive_hypothesis']='Sufficient for now; I may leave this direction inactive.';out.append(q)
                if s=='local_wake' and mode in ('wake','forge_wake'):
                    need(len(statuses)==1 and statuses[0]['status']=='ACTIVE','local wake missing')
                    q=deepcopy(statuses[0]);q.pop('semantic_hypothesis_required_or_abstain');q['interpretive_hypothesis']='My unfinished attempt makes this particular concern newly significant.'
                    if mode=='forge_wake':q['care_authority_lifecycle_basis']['source']['recipient']='nadia'
                    out.append(q)
            if s in ('feed','second_feed','fresh_power','fresh_wait','second_power'):
                ctl['lifecycle_offers']=deepcopy(lifecycle)
                refunctions=[q for q in lifecycle if 'care_authority_refunction_basis' in q]
                statuses=[q for q in lifecycle if 'care_authority_lifecycle_basis' in q]
                def selected(q,h):
                    q=deepcopy(q);q.pop('semantic_hypothesis_required_or_abstain');q['interpretive_hypothesis']=h;return q
                if s=='feed':
                    need(len(refunctions)==1,'expected feeding refunction');out.append(selected(refunctions[0],'The collective right now matters as a means of nourishing this child.'))
                    if mode=='mixed_compound':
                        need(len(statuses)==1,'expected original sleep offer');out.append(selected(statuses[0],'Do not silently combine these different historical changes.'))
                if s=='second_feed' and mode!='retain':
                    need(len(statuses)==1 and statuses[0]['status']=='DORMANT','expected exact mixed sleep offer')
                    q=selected(statuses[0],'I may leave this acquired direction inactive for now.')
                    if mode=='forge_sleep':q['care_authority_lifecycle_basis']['prior_digest']='invented'
                    out.append(q)
                if s=='fresh_power' and mode in ('reopen','restore','forge_wake','compound','reopen_care','mixed_compound'):
                    need(len(statuses)==1 and statuses[0]['status']=='ACTIVE','expected wake offer')
                    q=selected(statuses[0],'This experience makes the inherited feeding significance newly available.')
                    if mode=='forge_wake':q['care_authority_lifecycle_basis']['prior_digest']='invented'
                    out.append(q)
                    if mode=='compound':
                        # A second transition at the same occurrence cannot consume
                        # a newly admitted predecessor without a new event.
                        out.append(deepcopy(q))
                if s=='second_power' and mode=='restore':
                    need(len(refunctions)==1,'expected renewed original effect')
                    out.append(selected(refunctions[0],'This new act again makes collective opposition significant to me.'))
        return {'task':task,'candidates':out}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    def rt(db):return ConstitutiveRuntime(str(db),semantic=svc)
    def actor(r,aid='giver'):return r.ledger.actor(aid)[1]
    def board(r):return r.ledger.world()[1]['institutions']['household_food_board']
    def read(r,a):
        w=r.ledger.world()[1];v=compose(materialize(a,w),actor_access(a,w));return {'mediated':[x for x in v.currents if x.get('kind')=='RELATIONALLY_MEDIATED_ACTION_CURRENT' and x.get('action') in ('SIGN_FOOD_PETITION','FEED')],'recruited':[x['id'] for x in v.recruited]}
    rows={};match=None;feed_match=None;power_match=None;second_power_match=None;second_feed_match=None
    with tempfile.TemporaryDirectory() as d:
        root=Path(d);base=root/'base.db';r=rt(base)
        try:
            g=adult('giver','Giver');g['projects']=[proj('care_controller',['CARE'],'controller'),proj('feed_child',['FEED'],'nadia'),proj('feed_local',['FEED'],'local_child'),{'id':'ordinary','object':'ordinary expression','means':['SPEAK'],'cue_terms':['first_occasion'],'contextual_only':True,'status':'active'}]
            c=adult('controller','Controller');c['body']['rest']=1.;c['projects']=[proj('impose_third',['IMPOSE'],'third')]
            t=adult('third','Third');t['projects']=[proj('petition',['SIGN_FOOD_PETITION'])]
            n=newborn('nadia','Nadia');n['body']['nutrition']=.4
            w=blank_world();w['accounts'].update({'controller':20.,'giver':6.});w['holdings']={'controller':{'food':2.},'giver':{'food':0.}}
            local=newborn('local_child','Local child',location='workshop');local['body']['nutrition']=.3;w['sites']['workshop']['food']=5.;w['neighbor_routes']={'home':['workshop'],'workshop':['home']};w['ordinary_route_network']={'source_ref':'sourcefree-workshop-route','policy':'SOURCEFREE_ORDINARY_ROUTE_NETWORK_R1','edges':[{'id':a+'-'+b,'origin':a,'destination':b,'first_clock':0,'last_clock':1000,'modes':['ACTOR','HUMAN','DEPENDENT','OBJECT']} for a,b in [('home','workshop'),('workshop','home')]]}
            r.ledger.initialize(w,[g,c,t,n,local]);src=r.register_sourcefree_pantry_concession({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','site':'home','possible_controller':'controller','eligible_petitioners':['giver','third'],'quorum':2,'source_ref':'bg12:fictional-concession'})
            for _ in range(2):need(r.step('giver')['status']=='PERFORMED','care');r.step('giver',requested_action='REST')
            ctl['stage']='quiet';r.step('controller',requested_action='INSPECT',object_ref=src['notice_ref']);need(r.step('controller',requested_action='INSTALL_PANTRY_GATE')['status']=='PERFORMED','gate')
            ctl['stage']='blocked';need(r.step('giver')['status']=='BLOCKED','blocked')
            ctl['stage']='inspect';notice=board(r)['public_notice_ref'];need(r.step('giver',requested_action='INSPECT',object_ref=notice)['status']=='PERFORMED','giver inspect');need('procedure' in actor(r)['forms'],'procedure not acquired');ctl['stage']='quiet';need(r.step('third',requested_action='INSPECT',object_ref=notice)['status']=='PERFORMED','third inspect')
            r.step('giver',requested_action='REST');r.step('controller',requested_action='REST');need(r.step('controller',requested_action='MAINTAIN_PANTRY_GATE')['status']=='PERFORMED','maintain');need(r.verify()['valid'],'base')
        finally:r.close()
        for mode,affect_mode in ((a,b) for a in ('wake','stay_dormant') for b in ('change','abstain')):
            db=root/(mode+'-'+affect_mode+'.db');shutil.copyfile(base,db);r=rt(db);ctl.update(mode=mode,affect_mode=affect_mode,stage='power',offers=[],choose_care_after_reopen=False);row={};rows[mode+'-'+affect_mode]=row
            try:
                before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                try:res=r.step('controller')
                except InvalidDevelopment as e:
                    row.update(refusal=str(e),atomic=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])==before);need(row['atomic'],'atomic');continue
                need(res['status']=='PERFORMED','power '+str(res));a=actor(r);row['offers']=len(ctl['offers']);row['projection']=read(r,a);m=(r.ledger.world(),a['body'],actor(r,'third'))
                if match is None:match=m
                else:need(m==match,'unmatched world/body/recipient')
                if a['relational_motifs']:
                    motif=a['relational_motifs'][-1];row['motif']=motif
                    detached=deepcopy(a);detached['evidence_paths']=[p for p in detached['evidence_paths'] if p['event'] not in motif['origin']];row['severed_witness_projection']=read(r,detached)
                    detached=deepcopy(a);detached['notice_exposures']=[];row['severed_notice_projection']=read(r,detached)
                    detached=deepcopy(a);detached['care_contribution_episodes']=[];row['severed_care_projection']=read(r,detached)
                    need(actor(r)==a,'read mutated history')
                snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt(db);need(snap==(r.ledger.world(),r.ledger.actors()),'cold snapshot');row['cold']=read(r,actor(r))
                ctl['stage']='later';later=r.step('giver');row['later']=[later['attempt'],later['status']];row['later_option_count']=len(ctl['later_options']);row['after_first']=deepcopy(board(r));ctl['stage']='second';second=r.step('third');row['other']=[second['attempt'],second['status']];row['after_second']=deepcopy(board(r));row['permission']=can_draw_shared_food(r.ledger.world()[1],'giver','home');ctl['stage']='quiet';r.step('controller',requested_action='MAINTAIN_PANTRY_GATE');row['after_maintain_permission']=can_draw_shared_food(r.ledger.world()[1],'giver','home');ctl['stage']='feed';ctl['lifecycle_offers']=[]
                before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                try:feed=r.step('giver')
                except InvalidDevelopment as e:
                    row['feed_refusal']=str(e);row['feed_atomic']=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])==before
                    need(row['feed_atomic'],'feed rollback');continue
                row['feed']=[feed['attempt'],feed['status']];row['feed_offers']=deepcopy(ctl['lifecycle_offers']);row['child_nutrition']=actor(r,'nadia')['body']['nutrition'];row['after_feed_permission']=can_draw_shared_food(r.ledger.world()[1],'giver','home')
                from um_sorok_organism.relational_metabolism import qualified_relational_motifs
                def lifecycle_state(a):
                    ms=a['relational_motifs'];qs=qualified_relational_motifs(a)
                    return {'raw':[m['status'] for m in ms],'qualified':[m['status'] for m in qs],'effective':[{'id':m['id'],'effects':m['effects'],'source_forms':m['source_forms'],'meaning':m.get('interpretive_hypothesis')} for m in qs],'history':deepcopy(ms[-1].get('motif_history',[])) if ms else [],'projection':read(r,a)}
                row['after_feed']=lifecycle_state(actor(r));
                if mode!='alone':
                    m=(r.ledger.world(),actor(r)['body'],actor(r,'nadia'),actor(r,'third'),actor(r,'controller'))
                    if feed_match is None:feed_match=m
                    else:need(m==feed_match,'after feed matched world/body/others')
                snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt(db);need(snap==(r.ledger.world(),r.ledger.actors()),'cold post-feed');row['cold_after_feed']=lifecycle_state(actor(r))
                ctl['stage']='quiet';need(r.step('giver',requested_action='MOVE',object_ref='workshop')['status']=='PERFORMED','departure')
                row['pre_local']=lifecycle_state(actor(r));need(not row['pre_local']['projection']['mediated'],'old authority current in new site')
                need(r.step('giver',requested_action='BUY_FOOD')['status']=='PERFORMED','first independent material purchase')
                ctl['stage']='local_first';first=r.step('giver');row['first_local']=[first['attempt'],first['status']];need(row['first_local']==['FEED','PERFORMED'],'first local FEED')
                need('local_nourishment' in actor(r)['forms'],'local form')
                ctl['stage']='quiet'
                if mode!='no_food':need(r.step('giver',requested_action='BUY_FOOD')['status']=='PERFORMED','second purchase')
                ctl['stage']='local_second';ctl['transfer_offers']=[];before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                try:second=r.step('giver')
                except InvalidDevelopment as e:
                    row['refused']=str(e);row['atomic']=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])==before;need(row['atomic'],'forged transfer rollback');continue
                row['second_local']=[second['attempt'],second['status']];row['offers']=deepcopy(ctl['transfer_offers']);row['after_transfer']=lifecycle_state(actor(r));row['local_nutrition_before_final']=actor(r,'local_child')['body']['nutrition'];row['home_nutrition']=actor(r,'nadia')['body']['nutrition'];row['home_right']=can_draw_shared_food(r.ledger.world()[1],'giver','home');row['workshop_shared']=bool(r.ledger.world()[1]['sites']['workshop'].get('shared_household_food'))
                if mode!='no_food':
                    m=(r.ledger.world(),actor(r)['body'],actor(r,'local_child'),actor(r,'nadia'),actor(r,'controller'),actor(r,'third'))
                    if second_feed_match is None:second_feed_match=m
                    else:need(m==second_feed_match,'unmatched local material histories')
                snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt(db);need(snap==(r.ledger.world(),r.ledger.actors()),'cold transfer');a=actor(r);row['cold']=lifecycle_state(a)
                if mode in ('wake','stay_dormant','wait','no_sleep','forge_wake','wrong_site'):
                    h=a['relational_motifs'][-1]['motif_history'][-1];b=h['care_authority_refunction_basis'];row['transfer_basis']=b;row['severance']={}
                    for tag,ev in [('old_home',b['prior_event']),('local_first',b['source']['first_local_source']['feeding']['event_ref']),('local_second',b['source']['later_local_source']['feeding']['event_ref'])]:
                        detached=deepcopy(a);detached['evidence_paths']=[p for p in detached['evidence_paths'] if p['event']!=ev];row['severance'][tag]=lifecycle_state(detached)
                    detached=deepcopy(a);detached['forms']['local_nourishment']['scope']['counterpart']='nadia';row['severance']['target_scope']=lifecycle_state(detached)
                    detached=deepcopy(a);detached['relational_motifs'][-1]['motif_history'][-1]['care_authority_refunction_basis']['new_locations']=['hall'];row['severance']['changed_site']=lifecycle_state(detached)
                    need(actor(r)==a,'detached reader mutation')
                ctl['stage']='quiet';need(r.step('giver',requested_action='BUY_FOOD')['status']=='PERFORMED','third purchase')
                ctl['stage']='local_later';final=r.step('giver');row['final']=[final['attempt'],final['status']];row['final_current']=deepcopy(ctl['local_mediated']);row['local_nutrition_after_final']=actor(r,'local_child')['body']['nutrition'];row['home_nutrition_after_final']=actor(r,'nadia')['body']['nutrition'];row['held_after_final']=r.ledger.world()[1]['holdings']['giver']['food']
                row['after_sleep']=lifecycle_state(actor(r));row['sleep_offers']=deepcopy(ctl['local_statuses']);need(row['after_sleep']['qualified']==['ACTIVE' if mode=='no_sleep' else 'DORMANT'],'sleep standing')
                # Actual interval, not manufactured daily encounters. Preserve every source path.
                ctl['stage']='quiet';old_a=actor(r);old_world=r.ledger.world()[1];r.background(30,[]);new_a=actor(r);row['compressed']={'clock_before':old_world['clock'],'clock_after':r.ledger.world()[1]['clock'],'age_before':old_a['age_days'],'age_after':new_a['age_days'],'episode_counts':[len(old_a.get('lived_genesis_episodes',[])),len(new_a.get('lived_genesis_episodes',[]))],'paths':[len(old_a['evidence_paths']),len(new_a['evidence_paths'])]};need(row['compressed']['episode_counts'][0]==row['compressed']['episode_counts'][1],'invented episode');row['after_interval']=lifecycle_state(new_a)
                snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt(db);need(snap==(r.ledger.world(),r.ledger.actors()),'cold after compression')
                if mode=='wrong_site':
                    ctl['stage']='quiet';need(r.step('giver',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','wrong site move');ctl['stage']='wrong_site';row['wrong_site_attempt']=r.step('giver',requested_action='FEED',target='nadia')['status'];row['wrong_site_offers']=ctl['local_statuses'];ctl['stage']='quiet';need(r.step('giver',requested_action='MOVE',object_ref='workshop')['status']=='PERFORMED','return workshop')
                ctl['stage']='local_wake';ctl['local_statuses']=[];before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                try:wake=r.step('giver')
                except InvalidDevelopment as e:
                    row['wake_refusal']=str(e);row['wake_atomic']=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])==before;need(row['wake_atomic'],'wake rollback');continue
                row['wake_attempt']=[wake['attempt'],wake['status']];row['wake_offers']=deepcopy(ctl['local_statuses']);row['after_wake']=lifecycle_state(actor(r));row['after_wake_nutrition']=actor(r,'local_child')['body']['nutrition']
                if mode=='wake':
                    a=actor(r);b=a['relational_motifs'][0]['motif_history'][-1]['care_authority_lifecycle_basis'];row['wake_basis']=b;row['wake_severance']={}
                    for tag in ('path','episode','settlement'):
                        bad=deepcopy(a);ev=a['relational_motifs'][0]['motif_history'][-1]['event']
                        if tag=='path':bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=ev]
                        elif tag=='episode':bad['lived_genesis_episodes']=[p for p in bad['lived_genesis_episodes'] if p['event_ref']!=ev]
                        else:
                            for p in bad['projects']:p['operational_history']=[q for q in p.get('operational_history',[]) if q['event']!=ev]
                        row['wake_severance'][tag]=lifecycle_state(bad);need(not row['wake_severance'][tag]['qualified'],'severed wake remained')
                    need(actor(r)==a,'severance mutated state')
                ctl['stage']='quiet';need(r.step('giver',requested_action='BUY_FOOD')['status']=='PERFORMED','later food')
                ctl['stage']='local_final';later=r.step('giver');row['after_later']=[later['attempt'],later['status']];row['later_nutrition']=actor(r,'local_child')['body']['nutrition'];row['later_held']=r.ledger.world()[1]['holdings']['giver']['food'];row['later_state']=lifecycle_state(actor(r))
                # The same continuing caregiver now enters the independently settled expressive life.
                ctl['stage']='quiet';r.step('giver',requested_action='REST');r.step('giver',requested_action='REST');r.cue(kind='ordinary_occasion',tags=['first_occasion'],location='workshop',lasting_ticks=2);ctl['stage']='aff_origin';need(r.step('giver')['attempt']=='SPEAK','actual expressive origin');need('expressive_origin' in actor(r)['forms'],'formed expressive origin')
                ctl['stage']='quiet';r.step('third');r.step('third');n=NeighborEncounter(r,'visitor',mii_module=mii)
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{site:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for site in ('home','workshop')},'actor_conditions':{who:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in ('giver','controller','third','nadia','local_child')}},request_id='geometry')
                need(n.contribute('enter','MOVE',destination='home')['status']=='PERFORMED','visitor enter');need(n.contribute('travel','MOVE',destination='workshop')['status']=='PERFORMED','visitor travel')
                def speech(k):need(n.contribute(k,'SAY',text='There is time for an ordinary moment.',target_actor_ref='giver')['status']=='PERFORMED','actual speech')
                speech('first');ctl['stage']='aff_receive';need(n.independent_actor_beat('giver')['attempt']=='ORIENT','received speech');afs=[f for f in actor(r)['forms'].values() if f.get('lived_affect')];need(len(afs)==1 and lived_affect_standing(actor(r),afs[0]),'affect standing');ctl['aff']=afs[0]['id']
                speech('second');ctl['stage']='aff_motif';need(n.independent_actor_beat('giver')['attempt']=='ORIENT','second received speech');a=actor(r);ms=[m for m in a['relational_motifs'] if m.get('affective_motif_origin')];need(len(ms)==1,'affective motif');ctl['aff_motif']=ms[0]['id'];need(len(a['relational_motifs'])==2,'coexisting raw motifs');row['joint_pre']=[m['id'] for m in qualified_motifs(a)]
                ctl['stage']='quiet';need(n.contribute('leave','LEAVE')['status']=='PERFORMED','visitor leaves');r.step('third');r.step('third');snap=(r.ledger.world(),r.ledger.actors());r.close();r=rt(db);need(snap==(r.ledger.world(),r.ledger.actors()),'joint cold');n=NeighborEncounter(r,'visitor',mii_module=mii)
                a=actor(r);care_raw=deepcopy(a['relational_motifs'][0]);row['pre_comparison_world']=hashlib.sha256(canonical(r.ledger.world()[1]).encode()).hexdigest();row['pre_comparison_body']=deepcopy(a['body']);row['pre_comparison_others']=hashlib.sha256(canonical([q for q in r.ledger.actors() if q.get('id')!='giver']).encode()).hexdigest() if isinstance(r.ledger.actors(),list) else hashlib.sha256(canonical({k:v for k,v in r.ledger.actors().items() if k!='giver'}).encode()).hexdigest();ctl['stage']='aff_compare';need(r.step('giver')['attempt']=='WAIT','private comparison interval');a=actor(r);need(a['relational_motifs'][0]==care_raw,'private affect revision changed care history');row['joint_after']=[{'id':m['id'],'status':m['status'],'effect':m['effects'][0]} for m in qualified_motifs(a)];need(len(row['joint_after'])==2,'joint standing');aff=next(m for m in row['joint_after'] if m['id']==ctl['aff_motif']);need(aff['effect']['polarity']==('WITHHOLD' if affect_mode=='change' else 'APPROACH'),'optional affect revaluation')
                # Source loss in either family must not invalidate the other, or mutate either raw history.
                raw=deepcopy(a);bad=deepcopy(a);ev=care_raw['origin'][0];bad['evidence_paths']=[x for x in bad['evidence_paths'] if x['event']!=ev];row['care_severed_ids']=[m['id'] for m in qualified_motifs(bad)];need(ctl['aff_motif'] in row['care_severed_ids'] and care_raw['id'] not in row['care_severed_ids'],'care severance overbroad or ignored')
                bad=deepcopy(a);am=next(m for m in a['relational_motifs'] if m['id']==ctl['aff_motif']);ev=am['origin'][0];bad['evidence_paths']=[x for x in bad['evidence_paths'] if x['event']!=ev];row['affect_severed_ids']=[m['id'] for m in qualified_motifs(bad)];need(care_raw['id'] in row['affect_severed_ids'] and ctl['aff_motif'] not in row['affect_severed_ids'],'affect severance overbroad or ignored');need(actor(r)==raw,'reader mutation')
                ctl['stage']='quiet';need(n.contribute('return','MOVE',destination='home')['status']=='PERFORMED','visitor returns');need(n.contribute('return-travel','MOVE',destination='workshop')['status']=='PERFORMED','visitor local return');speech('later');ctl['stage']='aff_exercise';act=r.step('giver');row['aff_exercise']=[act['attempt'],act['status']];need(act['attempt']==('WAIT' if affect_mode=='change' else 'SPEAK'),'actual affect-mediated contrast');row['care_after_affect']=[m for m in qualified_motifs(actor(r)) if m['id']==care_raw['id']][0]['status'];need(row['care_after_affect']==('ACTIVE' if mode=='wake' else 'DORMANT'),'care standing altered');row['final_nutrition_after_affect']=actor(r,'local_child')['body']['nutrition'];row['private_not_public']='private ordinary comparison' not in canonical(r.ledger.world()) and 'private ordinary comparison' not in canonical(actor(r,'local_child'));need(row['private_not_public'],'private leak');need(r.verify()['valid'],'joint ledger')
                ctl['stage']='quiet';need(r.step('giver',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','home return');row['returned_home']=lifecycle_state(actor(r));row['final_home_right']=can_draw_shared_food(r.ledger.world()[1],'giver','home');need(r.verify()['valid'],'ledger integrity')
            finally:r.close()
    return rows
if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
