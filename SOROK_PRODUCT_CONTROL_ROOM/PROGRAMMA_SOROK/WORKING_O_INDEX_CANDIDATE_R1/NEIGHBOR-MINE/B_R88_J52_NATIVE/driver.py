"""Native multiple prior symbolic exercises; exact selected participation source."""
from copy import deepcopy
import json
from um_sorok_organism import slow_recurrence as sr
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.types import digest
from test_m1_ruh_repeated_mediation import RepeatedConfiguration
from test_hb_lxxx_recursive_symbolic_life import RecursiveContinuation

def require(ok,why):
    if not ok:raise RuntimeError(why)

class Multiple(RecursiveContinuation):
    def __init__(self,case):
        super().__init__(case,'admit');self.issued=None;self.exercises=[]
    def propose(self,task,p,phase):
        if self.stage!='receive' or task!='development':return super().propose(task,p,phase)
        e=p['experience'];choices=[q for q in p.get('historically_possible_symbolic_participations',[])
                                   if q['mediator_ref']=='articulation-two' and q['target_ref']=='symbolic-meal']
        require(len(choices)==4,('bounded actual participation roster',choices))
        q=choices[-1];self.issued=(deepcopy(e),deepcopy(choices),deepcopy(q))
        return {'task':task,'candidates':[{'kind':'ADD_FORM',
            'form':{'id':'symbolic-rest-two','kind':'TENSION','content':'Rest belongs within ordinary sustenance.',
                    'cues':['performed_rest'],'scope':{'locations':['home']},'enables':['REST'],
                    'tendencies':[{'action':'REST','polarity':'APPROACH'}]},
            'formation_basis':{'experience_ref':e['ref'],'cue_refs':q['current_sign_refs'],
                'prior_episode_refs':[q['source_episode_ref']],
                'source_form_refs':[q['mediator_ref'],q['target_ref']],
                'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True,
                'symbolic_participation_basis_ref':q['id']}}]}
    def run(self,r,phase):
        phase.update(speech=False,participation=None);self.stage='washout'
        for _ in range(8):r.step('a',requested_action='WAIT')
        self.stage='address';phase.update(speech=True,words='Feeding ourselves can open room for attention.')
        require(r.step('b')['status']=='PERFORMED','actual address')
        for i in range(5):
            self.stage='elect';phase['speech']=False
            q=r.step('a');require((q['attempt'],q['status'])==('EAT','PERFORMED'),('actual elected meal',i,q))
            a=r.ledger.actor('a')[1];p=a['evidence_paths'][-1];require(p['symbolic_course_edges_analytic_only'],'actual co-exercise')
            self.exercises.append(p['event'])
            if i<4:
                self.stage='washout';phase['speech']=True;require(r.step('b')['status']=='PERFORMED','actual recontact')
        self.stage='receive';phase['speech']=False
        q=r.step('a');require((q['attempt'],q['status'])==('REST','PERFORMED'),'actual receiving rest')
        a=r.ledger.actor('a')[1];e,issued,b=self.issued;ev=b['event_ref'];f=a['forms']['symbolic-rest-two']
        require(f['historical_formation']['symbolic_participation_basis']==b,'exact issue retained')
        require(b['source_event_ref']==self.exercises[1] and self.exercises[0] not in {x['source_event_ref'] for x in issued},'bounded roster excludes oldest actual use')
        require(historical_form_standing(a,f),'actual standing')
        reader=sr.requalify_issued_symbolic_participation
        require(reader(a,e,ev,issued,b['id'])==b,'exact selected source qualifies')
        cut=deepcopy(a);path=next(p for p in cut['evidence_paths'] if p['event']==issued[0]['source_event_ref']);path.pop('symbolic_course_edges_analytic_only')
        require(historical_form_standing(cut,cut['forms']['symbolic-rest-two']),'unchosen co-exercise not ancestor')
        fresh=sr.possible_symbolic_participations(cut,e,ev)
        require(fresh!=issued and b in fresh,'unchosen cut changes roster, not chosen source')
        require(reader(cut,e,ev,issued,b['id'])==b,'selected source independently qualifies')
        selected=deepcopy(a);next(p for p in selected['evidence_paths'] if p['event']==b['source_event_ref']).pop('symbolic_course_edges_analytic_only')
        receiving=deepcopy(a);receiving['participation_history']=[p for p in receiving['participation_history'] if p.get('event_ref')!=ev]
        require(not historical_form_standing(selected,selected['forms']['symbolic-rest-two']),'selected source cut')
        require(not historical_form_standing(receiving,receiving['forms']['symbolic-rest-two']),'receiving participation cut')
        for who,ex,offers,ref in [(selected,e,issued,b['id']),(receiving,e,issued,b['id']),(a,e,[],b['id']),(a,e,issued+[b],b['id']),(a,e,issued,'invented'),(a,{**e,'participated':False},issued,b['id'])]:
            require(reader(who,ex,ev,offers,ref) is None,'hostile exact participation')
        require(r.ledger.actor('a')[1]==a and r.verify()['valid'],'copy cut altered actual ledger')
        print(json.dumps({'actual_actor':digest(a),'actual_world':digest(r.ledger.world()[1]),'actual_form':digest(f),
                         'actual_exercises':len(self.exercises),'issued_roster':len(issued),'chosen_ordinal':2,
                         'oldest_unoffered':True,'unchosen_cut_changed_roster':True,'chosen_stands':True,
                         'selected_and_receiving_cuts_refused':True,'invalid_issuance_refused':True},sort_keys=True,separators=(',',':')))

case=RepeatedConfiguration();case.arm('APPROACH','admit',symbolic_mode='admit',participation_mode='admit',continuation=Multiple(case))
