"""B-G16: actual heterogeneous feeding re-situation; no transfer of title."""
import tempfile,shutil,json
from pathlib import Path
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
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        aid=p['actor']['id'];s=ctl['stage'];mode=ctl['mode']
        if task=='actor_attempt':
            if p.get('requesting_actor') is not None:return {'task':task,'action':'REFUSE'}
            if aid=='controller' and s in ('power','fresh_power','second_power'):return selection(task,options(p,'IMPOSE','impose_third')[0])
            if aid=='third' and s=='second':
                if mode=='alone':return {'task':task,'action':'WAIT'}
                return selection(task,options(p,'SIGN_FOOD_PETITION','petition')[0])
            if aid=='controller' and s in ('home_buy','home_deliver','home_nadia'):
                if ctl['allocation']=='home_no_shop' and s in ('home_buy','home_deliver'):return {'task':task,'action':'WAIT'}
                op,pid={'home_buy':('BUY_HOUSEHOLD_FOOD','home_shop'),'home_deliver':('DELIVER_HOUSEHOLD_FOOD','home_shop'),'home_nadia':('FEED','home_feed')}[s];opts=options(p,op,pid)
                if opts:return selection(task,opts[0])
                return {'task':task,'action':'WAIT'}
            if aid=='giver':
                if s=='home_contribute':
                    qs=options(p,'CONTRIBUTE_HOUSEHOLD_CASH','home_support');need(len(qs)==1,'home contribution option')
                    return {'task':task,'action':'WAIT'} if ctl['allocation']=='personal' else selection(task,qs[0])
                if s=='local_buy':
                    qs=options(p,'BUY_FOOD','local_buy');need(bool(qs),'own purchase option');return selection(task,qs[0])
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
            g=adult('giver','Giver');g['projects']=[proj('care_controller',['CARE'],'controller'),proj('feed_child',['FEED'],'nadia'),proj('feed_local',['FEED'],'local_child'),proj('local_buy',['BUY_FOOD']),{'id':'home_support','object':'support household','means':['CONTRIBUTE_HOUSEHOLD_CASH'],'household_ref':'home-household','status':'active'}]
            c=adult('controller','Controller');c['body']['rest']=1.;c['projects']=[proj('impose_third',['IMPOSE'],'third'),{'id':'home_shop','object':'household food','means':['BUY_HOUSEHOLD_FOOD','DELIVER_HOUSEHOLD_FOOD'],'household_ref':'home-household','status':'active'},proj('home_feed',['FEED'],'nadia')]
            t=adult('third','Third');t['projects']=[proj('petition',['SIGN_FOOD_PETITION'])]
            n=newborn('nadia','Nadia');n['body']['nutrition']=.4
            w=blank_world();w['accounts'].update({'controller':20.,'giver':4.,'home-purse':0.});w['holdings']={'controller':{'food':2.},'giver':{'food':0.}};w['sites']['home']['food']=0.;w['household_reproduction_charters']={'home-household':{'id':'home-household','policy':'SOURCEFREE_FINITE_HOUSEHOLD_PURSE_R1','source_ref':'authored-home-association','site':'home','purse':'home-purse','members':['giver','controller','third','nadia'],'contributors':['giver'],'shoppers':['controller'],'markets':['workshop'],'cash_unit':1.,'standing_interval':3,'standing_count':4}}
            local=newborn('local_child','Local child',location='workshop');local['body']['nutrition']=.3;w['sites']['workshop']['food']=5.
            r.ledger.initialize(w,[g,c,t,n,local]);src=r.register_sourcefree_pantry_concession({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','site':'home','possible_controller':'controller','eligible_petitioners':['giver','third'],'quorum':2,'source_ref':'bg12:fictional-concession'})
            for _ in range(2):need(r.step('giver')['status']=='PERFORMED','care');r.step('giver',requested_action='REST')
            ctl['stage']='quiet';r.step('controller',requested_action='INSPECT',object_ref=src['notice_ref']);need(r.step('controller',requested_action='INSTALL_PANTRY_GATE')['status']=='PERFORMED','gate')
            ctl['stage']='blocked';need(r.step('giver')['status']=='BLOCKED','blocked')
            ctl['stage']='inspect';notice=board(r)['public_notice_ref'];need(r.step('giver',requested_action='INSPECT',object_ref=notice)['status']=='PERFORMED','giver inspect');need('procedure' in actor(r)['forms'],'procedure not acquired');ctl['stage']='quiet';need(r.step('third',requested_action='INSPECT',object_ref=notice)['status']=='PERFORMED','third inspect')
            r.step('giver',requested_action='REST');r.step('controller',requested_action='REST');need(r.step('controller',requested_action='MAINTAIN_PANTRY_GATE')['status']=='PERFORMED','maintain');need(r.verify()['valid'],'base')
        finally:r.close()
        for allocation in ('personal','home','home_no_shop'):
            mode='wake'
            db=root/(allocation+'.db');shutil.copyfile(base,db);r=rt(db);ctl.update(mode=mode,allocation=allocation,stage='power',offers=[],choose_care_after_reopen=False);row={};rows[allocation]=row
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
                ctl['stage']='quiet';need(r.step('giver',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','contribution home movement')
                ctl['stage']='home_nadia';x=r.step('controller');row['last_home_stock_consumed']=[x['attempt'],x['status']];need(row['last_home_stock_consumed']==['FEED','PERFORMED'],'last home stock actual feed');w=r.ledger.world()[1];row['pre_allocation']={'cash':w['accounts']['giver'],'purse':w['accounts']['home-purse'],'home_food':w['sites']['home']['food'],'world':w,'giver_body':actor(r)['body'],'controller':actor(r,'controller'),'nadia':actor(r,'nadia'),'local_child':actor(r,'local_child')};need(row['pre_allocation']['cash']==1 and row['pre_allocation']['home_food']==0,'finite last cash and empty home stock')
                ctl['stage']='home_contribute';x=r.step('giver');row['contribution']=[x['attempt'],x['status']];w=r.ledger.world()[1];row['cash_after_contribution']=w['accounts']['giver'];row['purse_after_contribution']=w['accounts']['home-purse'];need(row['contribution']==(['WAIT','PERFORMED'] if allocation=='personal' else ['CONTRIBUTE_HOUSEHOLD_CASH','PERFORMED']),'actual contribution choice')
                ctl['stage']='quiet';need(r.step('controller',requested_action='MOVE',object_ref='workshop')['status']=='PERFORMED','shopper movement');ctl['stage']='home_buy';x=r.step('controller');row['shop']=[x['attempt'],x['status']];w=r.ledger.world()[1];row['home_food_after_purchase']=w['sites']['home']['food'];row['purse_after_shop']=w['accounts']['home-purse'];row['shopper_held']=w['holdings']['controller']['food'];need(row['home_food_after_purchase']==0 and row['shopper_held']==0,'cargo may not become home or personal food')
                ctl['stage']='quiet';need(r.step('controller',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','shopper return');ctl['stage']='home_deliver';x=r.step('controller');row['delivery']=[x['attempt'],x['status']];row['home_food_delivered']=r.ledger.world()[1]['sites']['home']['food'];ctl['stage']='home_nadia';x=r.step('controller');row['home_feeding']=[x['attempt'],x['status']];row['home_nutrition_after_allocation']=actor(r,'nadia')['body']['nutrition'];row['home_food_after_feeding']=r.ledger.world()[1]['sites']['home']['food']
                ctl['stage']='quiet';need(r.step('giver',requested_action='MOVE',object_ref='workshop')['status']=='PERFORMED','local return');row['local_motive_before_purchase']=lifecycle_state(actor(r));ctl['stage']='local_buy';x=r.step('giver');row['personal_purchase']=[x['attempt'],x['status']];row['local_held_after_purchase']=r.ledger.world()[1]['holdings']['giver']['food'];row['local_motive_after_purchase']=lifecycle_state(actor(r));row['household_history']=deepcopy(r.ledger.world()[1].get('household_support_history',[]));row['cash_total_conserved']=sum(r.ledger.world()[1]['accounts'].values())==sum(w['accounts'].values());need(row['cash_total_conserved'],'cash conservation')
                ctl['stage']='local_final';later=r.step('giver');row['after_later']=[later['attempt'],later['status']];row['later_nutrition']=actor(r,'local_child')['body']['nutrition'];row['later_held']=r.ledger.world()[1]['holdings']['giver']['food'];row['later_state']=lifecycle_state(actor(r))
                ctl['stage']='quiet';need(r.step('giver',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','home return');row['returned_home']=lifecycle_state(actor(r));row['final_home_right']=can_draw_shared_food(r.ledger.world()[1],'giver','home');need(r.verify()['valid'],'ledger integrity')
            finally:r.close()
    return rows
if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
