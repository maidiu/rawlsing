"""C14: competing historically acquired ends in household reproduction.
Derived from H32's exercised wage/food course, whose owner court is untouched.
Actual callback task accounting, not wire bytes, live tokens, or model quality.
"""
from pathlib import Path
from copy import deepcopy
import tempfile,json,sys,unittest
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,newborn,blank_world,canonical
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.food_access_struggle import can_draw_shared_food
from test_contradictory_life_campaign_r65 import proj

def req(x,m):
    if not x:raise AssertionError(m)

def run(root,mode):
    ctl={'phase':'quiet','prior':[],'seen':[],'first_choice':False}
    metrics={}
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        who=p.get('actor',{}).get('id');phase=ctl['phase']
        if task=='actor_attempt':
            if p.get('requesting_actor'):return {'task':task,'action':'REFUSE'}
            if who=='giver' and phase in ('first_feed','blocked','recue','later_feed'):
                if phase=='later_feed' and mode=='no_feed':return {'task':task,'action':'WAIT'}
                op,pid='FEED','feed_child'
            elif who=='donor' and phase in ('work','buy','first_gift','self_meal','choice'):
                if phase=='choice':
                    options=[q for q in p['practical_options'] if q['operation']=='CONTRIBUTE_FOOD_COMMONS' and q.get('project_id')=='share-next-meal']
                    own=[q for q in p['practical_options'] if q['operation']=='EAT' and q.get('project_id')=='keep-own-meal' and q.get('selected_self_meal_source') is None]
                    if ctl['first_choice']:
                        req(len(own)==1,('acquired own-meal alternative',own))
                        req(len(options)==int(mode!='abstain'),('acquired other-meal alternative',options))
                    if options and mode!='keep':
                        req(len(options)==1,options);return {'task':task,'practical_option_id':options[0]['option_id']}
                    op,pid='EAT','keep-own-meal' if own else 'meal'
                else:op,pid={'work':('WORK','livelihood'),'buy':('BUY_FOOD','livelihood'),'first_gift':('CONTRIBUTE_FOOD_COMMONS','pool'),'self_meal':('EAT','meal')}[phase]
            else:return {'task':task,'action':'WAIT'}
            qs=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid and q.get('selected_feeding_source') is None and q.get('selected_self_meal_source') is None]
            req(len(qs)==1,(who,phase,qs,p.get('practical_options')));return {'task':task,'practical_option_id':qs[0]['option_id']}
        req(task=='development',task);ex=p['experience']
        if who=='donor' and phase=='self_meal' and ex.get('status')=='PERFORMED':
            signs=[q for q in ex['perceived_cues'] if q['kind']=='performed_eat' and q.get('source_actor')=='donor']
            local=[q for q in ex['perceived_cues'] if q['kind']=='coactor_present' and q.get('source_actor')=='giver']
            req(len(signs)==1 and len(local)==1,('own actual meal and local relation',signs,local))
            return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'food-for-self','kind':'MEDIATOR','content':'Keep some of what I earn for my own continuing nourishment.','cues':['giver'],'enables':['EAT'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[signs[0]['id'],local[0]['id']],'prior_episode_refs':[],'source_form_refs':[]},'new_undertaking':{'id':'keep-own-meal','object':'my own next meal','motive':'reproduce my bodily capacity','means':['EAT'],'priority':.9}}]}
        if who!='donor' or phase!='blocked':return {'task':task,'candidates':[]}
        signs=[q for q in ex.get('perceived_cues',[]) if q.get('kind')=='performed_feed' and q.get('source_actor')=='giver' and q.get('description')=='ATTEMPT_NOT_COMPLETED']
        ctl['seen']=deepcopy(signs)
        if not signs or mode=='abstain':return {'task':task,'candidates':[]}
        q,=signs
        return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'food-for-another','kind':'RELATIONAL_INVESTMENT','content':'My work and purchased food can help make another feeding possible. I may offer the food even though my own meal matters.','cues':['feed'],'enables':['CONTRIBUTE_FOOD_COMMONS'],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[q['id'] if mode!='forge' else 'invented-sign'],'prior_episode_refs':([] if mode=='empty_prior' else ctl['prior']),'source_form_refs':[],**({} if mode=='legacy' else {'retain_named_prior_episode_witnesses':False if mode=='false_opt' else True})},'new_undertaking':{'id':'share-next-meal','object':'another meal made available','motive':'contribute independently of the pantry controller','means':['CONTRIBUTE_FOOD_COMMONS'],'priority':.9}}]}
    def measured(task,packet):
        out=policy(task,packet)
        key=task+'/'+ctl['phase']
        row=metrics.setdefault(key,{'calls':0,'packet_bytes':0,'largest_packet_bytes':0,'proposed_candidates':0})
        size=len(canonical(packet).encode('utf-8'))
        row['calls']+=1;row['packet_bytes']+=size;row['largest_packet_bytes']=max(row['largest_packet_bytes'],size)
        row['proposed_candidates']+=len(out.get('candidates',[]))
        return out
    svc=ValidatingSemanticService(CallbackLLMProvider(measured));db=root/(mode+'.db')
    def open_rt():return ConstitutiveRuntime(str(db),semantic=svc)
    r=open_rt();w=lambda:r.ledger.world()[1];a=lambda who:r.ledger.actor(who)[1]
    def act(who,op,status='PERFORMED',**kw):
        ctl['phase']='quiet';out=r.step(who,requested_action=op,**kw);req(out['status']==status,(who,op,out));return out
    def selected(who,phase,op,status='PERFORMED'):
        ctl['phase']=phase;out=r.step(who);req((out['attempt'],out['status'])==(op,status),(phase,out));return out
    def stock():return w()['sites']['home']['mutual_aid_food']
    def held():return w()['holdings']['donor']['food']
    def earn_buy():
        act('donor','MOVE',object_ref='workshop');act('donor','REST');cash=w()['accounts']['donor'];goods=w()['sites']['workshop']['stock'];selected('donor','work','WORK');req(w()['accounts']['donor']==cash+1 and w()['sites']['workshop']['stock']==goods+2,'paid labour');selected('donor','buy','BUY_FOOD');req(w()['accounts']['donor']==cash and held()==1,'actual purchase');act('donor','MOVE',object_ref='home');act('donor','REST')
    try:
        g=adult('giver','Giver');g['projects']=[proj('feed_child',['FEED'],'nadia')];d=adult('donor','Donor');d['projects']=[proj('livelihood',['WORK','BUY_FOOD']),proj('meal',['EAT']),proj('pool',['CONTRIBUTE_FOOD_COMMONS'])];c=adult('controller','Controller');n=newborn('nadia','Nadia');n['body']['nutrition']=.70
        for actor in (g,d,c):actor['body'].update(rest=1.,nutrition=.9)
        world=blank_world();world['accounts'].update({'donor':0.,'giver':0.,'controller':20.,'workshop_steward':1.});world['institutions']['workshop_steward']['wage']=1.;world['holdings']={'controller':{'food':2.},'giver':{'food':0.},'donor':{'food':0.}};world['sites']['workshop']['food']=6.
        r.ledger.initialize(world,[g,d,c,n]);src=r.register_sourcefree_pantry_concession({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','site':'home','possible_controller':'controller','eligible_petitioners':['controller','giver'],'quorum':2,'source_ref':'h19:fictional-concession'})
        act('controller','INSPECT',object_ref=src['notice_ref']);act('controller','INSTALL_PANTRY_GATE');pantry=w()['sites']['home']['food']
        earn_buy();selected('donor','self_meal','EAT');req(held()==0,'first actual own meal');req(historical_form_standing(a('donor'),a('donor')['forms']['food-for-self']),'own meal acquired standing')
        earn_buy();act('controller','REST');act('controller','MAINTAIN_PANTRY_GATE');selected('donor','first_gift','CONTRIBUTE_FOOD_COMMONS');req(stock()==1 and held()==0,'first gift');selected('giver','first_feed','FEED');req(stock()==0,'first commons feeding')
        ctl['prior']=[e['id'] for e in a('donor')['lived_genesis_episodes'] if e.get('actor_felt_attempt') in ('WORK','BUY_FOOD','CONTRIBUTE_FOOD_COMMONS') and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'][-3:];req(len(ctl['prior'])==3,ctl['prior'])
        act('controller','REST');act('controller','MAINTAIN_PANTRY_GATE')
        if mode=='absent':act('donor','MOVE',object_ref='workshop')
        else:act('donor','REST')
        req(not can_draw_shared_food(w(),'giver','home'),'gate effective');before=(r.ledger.world(),r.ledger.actors(),r.verify()['events']);ctl['phase']='blocked'
        if mode in ('forge','empty_prior','false_opt'):
            try:selected('giver','blocked','FEED','BLOCKED')
            except InvalidDevelopment as e:
                req(('UNRECEIVED_SIGN' if mode=='forge' else 'EXPLICIT_PRIOR_DEPENDENCY_REQUIRES_NAMED_EPISODES') in str(e),str(e));req(before==(r.ledger.world(),r.ledger.actors(),r.verify()['events']),'atomic');return {'mode':mode,'atomic':True,'refused':str(e)}
            raise AssertionError('forged sign admitted')
        selected('giver','blocked','FEED','BLOCKED');formed='food-for-another' in a('donor')['forms'];req(formed==(mode not in ('absent','abstain')),(mode,ctl['seen']));req(bool(ctl['seen'])==(mode!='absent'),ctl['seen'])
        if mode=='absent':act('donor','MOVE',object_ref='home')
        earn_buy();act('giver','REST');act('controller','REST');act('controller','MAINTAIN_PANTRY_GATE');act('controller','MAINTAIN_PANTRY_GATE')
        snap=(r.ledger.world(),r.ledger.actors());r.close();r=open_rt();req(snap==(r.ledger.world(),r.ledger.actors()),'cold')
        selected('giver','recue','FEED','BLOCKED')
        if formed:
            # Detached read-side controls do not edit or claim corruption of the committed ledger.
            donor=a('donor');f=donor['forms']['food-for-another'];require_bound=mode!='legacy'
            req(historical_form_standing(donor,f),'intact standing')
            def offered(actor):
                sit=compose(materialize(actor,w()),actor_access(actor,w()))
                return any(q.get('project_id')=='share-next-meal' for op in sit.candidate_actions for q in op.get('practical_alternatives',[]))
            req(offered(donor),'intact actual consumer')
            for ep in f['historical_formation']['prior_episodes']:
                for field,key in (('lived_genesis_episodes','event_ref'),('evidence_paths','event'),('participation_history','event_ref')):
                    detached=deepcopy(donor);detached[field]=[x for x in detached[field] if x.get(key)!=ep['event']]
                    req(historical_form_standing(detached,detached['forms']['food-for-another']) is not require_bound,('standing after severance',mode,field,ep))
                    req(offered(detached) is not require_bound,('actual offer after severance',mode,field,ep))
            if require_bound:
                for field in ('retained_prior_episode_dependency','explicit_prior_episode_witnesses'):
                    detached=deepcopy(donor);pr=next(x for x in detached['projects'] if x['id']=='share-next-meal');pr['historical_undertaking_basis'].pop(field)
                    req(not offered(detached),('project witness congruence',field))
                detached=deepcopy(donor);detached['forms']['food-for-another']['historical_formation'].pop('explicit_prior_episode_witnesses')
                req(not historical_form_standing(detached,detached['forms']['food-for-another']) and not offered(detached),'missing opted witness')
        share=formed and mode!='keep';ctl['first_choice']=True
        ctl['phase']='choice';n0=a('donor')['body']['nutrition'];r0=a('donor')['body']['rest'];clock0=w()['clock'];baseline={'clock':clock0,'donor_body':deepcopy(a('donor')['body']),'recipient_body':deepcopy(a('nadia')['body']),'donor_food':held(),'cash':w()['accounts']['donor'],'commons':stock(),'pantry':w()['sites']['home']['food'],'workshop_stock':w()['sites']['workshop']['stock'],'workshop_food':w()['sites']['workshop']['food']};out=r.step('donor');req((out['attempt'],out['status'])==('CONTRIBUTE_FOOD_COMMONS' if share else 'EAT','PERFORMED'),out);ctl['first_choice']=False;req(held()==0 and stock()==int(share),'choice stock');delta_donor=round(a('donor')['body']['nutrition']-n0,6);rest_donor=round(a('donor')['body']['rest']-r0,6);req(w()['clock']==clock0+1,'same one turn');req(w()['sites']['home']['food']==pantry and not can_draw_shared_food(w(),'giver','home'),'original pantry unchanged and gate effective')
        req(delta_donor>0 if not share else delta_donor<=0,(mode,delta_donor));n0=a('nadia')['body']['nutrition'];feeding_count=len(w()['material_feeding_events']);ctl['phase']='later_feed';out2=r.step('giver');fed=share and mode!='no_feed';req((out2['attempt'],out2['status'])==('WAIT' if mode=='no_feed' else 'FEED','PERFORMED' if fed or mode=='no_feed' else 'BLOCKED'),out2);delta_child=round(a('nadia')['body']['nutrition']-n0,6);req(len(w()['material_feeding_events'])==feeding_count+int(fed),'actual feeding');req(stock()==int(share and not fed),'stock after');req(w()['sites']['home']['food']==pantry and not can_draw_shared_food(w(),'giver','home'),'pantry unchanged and gate effective after');req('food-for-another' not in a('giver')['forms'] and 'food-for-another' not in a('nadia')['forms'],'no transferred psyche');req(r.verify()['valid'],'ledger');
        if formed:
            f=a('donor')['forms']['food-for-another'];req(historical_form_standing(a('donor'),f),'continued standing');req({x['ref'] for x in f['historical_formation']['prior_episodes']}==set(ctl['prior']),'three exact historical witnesses')
        feeding_source=w()['material_feeding_events'][-1]['food_source'] if fed else None
        if fed:req(feeding_source=='MUTUAL_AID_FOOD','independent provisioning source')
        third=None
        if mode in ('contribute','unpaid'):
            # Same continuing acquired purpose. Another actor's independently
            # performed WORK consumes the finite payroll in one arm. Actual
            # unpaid work still creates goods and costs rest/time, not cash.
            act('controller','REST');act('controller','MAINTAIN_PANTRY_GATE');act('controller','MAINTAIN_PANTRY_GATE');act('controller','MAINTAIN_PANTRY_GATE')
            act('controller','MOVE',object_ref='workshop');act('controller','REST')
            req(w()['accounts']['workshop_steward']==1.,w()['accounts'])
            act('controller','WORK' if mode=='unpaid' else 'WAIT')
            act('donor','MOVE',object_ref='workshop');act('donor','REST')
            t0=w()['clock'];stock0=w()['sites']['workshop']['stock'];rest0=a('donor')['body']['rest']
            selected('donor','work','WORK');claim=deepcopy(w()['material_claims'][-1]);paid=mode!='unpaid'
            req(claim['worker']=='donor' and claim['goods_produced']==2 and claim['wage']==int(paid) and claim['wage_unpaid']==int(not paid),claim)
            req(w()['sites']['workshop']['stock']==stock0+2 and a('donor')['body']['rest']<rest0,'actual labor cost and production')
            selected('donor','buy','BUY_FOOD','PERFORMED' if paid else 'BLOCKED')
            req(w()['clock']==t0+2 and held()==int(paid),'two actual finite action turns; food only by paid purchase')
            act('donor','MOVE',object_ref='home');act('donor','REST');act('giver','REST')
            act('controller','MOVE',object_ref='home');act('controller','MAINTAIN_PANTRY_GATE')
            req(not can_draw_shared_food(w(),'giver','home'),'prior restriction still effective')
            selected('giver','recue','FEED','BLOCKED');ctl['phase']='choice'
            req(historical_form_standing(a('donor'),a('donor')['forms']['food-for-another']),'wage failure does not erase acquisition')
            snap=(r.ledger.world(),r.ledger.actors());r.close();r=open_rt();req(snap==(r.ledger.world(),r.ledger.actors()),'cold third cycle')
            third_choice=r.step('donor');req(third_choice['status']==('PERFORMED' if paid else 'BLOCKED') or (not paid and third_choice['attempt']=='WAIT'),third_choice)
            if paid:req(third_choice['attempt']=='CONTRIBUTE_FOOD_COMMONS','acquired purpose actually exercises again')
            req(stock()==int(paid),'actual new commons only with food')
            n_before=a('nadia')['body']['nutrition'];ctl['phase']='later_feed';third_feed=r.step('giver')
            req(third_feed['status']==('PERFORMED' if paid else 'BLOCKED'),third_feed)
            req(w()['sites']['home']['food']==pantry and not can_draw_shared_food(w(),'giver','home'),'unchanged pantry')
            third={'paid':claim['wage'],'unpaid':claim['wage_unpaid'],'goods':claim['goods_produced'],'two_actual_turns':True,'later_choice':third_choice['attempt'],'later_status':third_choice['status'],'feeding':third_feed['status'],'child_delta':round(a('nadia')['body']['nutrition']-n_before,6),'historical_standing':True}
            req(r.verify()['valid'],'third cycle ledger')
        req(historical_form_standing(a('donor'),a('donor')['forms']['food-for-self']),'own end still stands')
        if formed:req(historical_form_standing(a('donor'),a('donor')['forms']['food-for-another']),'other end still stands')
        # Explicit no-process interval: body/time continuation, not invented
        # ordinary-life events or a claim of fully modeled social activity.
        ctl['phase']='absence';clock=w()['clock'];calls=sum(x['calls'] for x in metrics.values())
        r.background(30,[]);req(w()['clock']==clock+30,'material time advances')
        r.situated('donor');req(sum(x['calls'] for x in metrics.values())==calls,'no semantic callback for interval or deterministic read')
        req(historical_form_standing(a('donor'),a('donor')['forms']['food-for-self']),'own standing after interval')
        if formed:req(historical_form_standing(a('donor'),a('donor')['forms']['food-for-another']),'other standing after interval')
        snap=(r.ledger.world(),r.ledger.actors());r.close();r=open_rt()
        req(snap==(r.ledger.world(),r.ledger.actors()) and r.verify()['valid'],'cold post-absence')
        return {'metrics':metrics,'absence_days':30,'absence_semantic_calls':0,'third':third,'mode':mode,'formed':formed,'choice':out['attempt'],'donor_nutrition_delta':delta_donor,'donor_rest_delta':rest_donor,'child_nutrition_delta':delta_child,'later_attempt':out2['attempt'],'later_status':out2['status'],'actual_feeding':fed,'feeding_source':feeding_source,'baseline':baseline,'commons_after':stock(),'pantry_unchanged':True,'two_paid_work_purchase_cycles':True,'cold_reopen':True}
    finally:r.close()
class ContradictoryHouseholdEconomy(unittest.TestCase):
    def test_two_acquired_ends_and_task_accounting(self):
        with tempfile.TemporaryDirectory() as d:
            out=[run(Path(d),m) for m in ('contribute','unpaid','keep','abstain','no_feed')]
        req(out[0]['baseline']==out[1]['baseline']==out[2]['baseline']==out[3]['baseline']==out[4]['baseline'],'matched prior body/material state')
        req(out[0]['third']['child_delta']>out[1]['third']['child_delta'],'material reproduction difference')
        req(out[0]['choice']=='CONTRIBUTE_FOOD_COMMONS' and out[2]['choice']=='EAT' and out[2]['formed'],'distinct recruited acquired ends')
        req(out[0]['child_nutrition_delta']>out[2]['child_nutrition_delta'],'material consequence not a motive label')
        req(out[2]['donor_nutrition_delta']>out[0]['donor_nutrition_delta'],'own body cost')
        print('C14 actual',json.dumps([{k:x[k] for k in ('mode','choice','formed','child_nutrition_delta','donor_nutrition_delta','third','absence_days','absence_semantic_calls','metrics')} for x in out],sort_keys=True),flush=True)

if __name__=='__main__':unittest.main()
