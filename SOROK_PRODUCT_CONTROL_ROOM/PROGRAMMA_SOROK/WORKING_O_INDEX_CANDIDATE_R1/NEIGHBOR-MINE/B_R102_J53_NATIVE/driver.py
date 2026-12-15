"""Independent C29 native: long unrelated later history vs earlier acquisition and fresh offer."""
from copy import deepcopy
import json
from um_sorok_organism import slow_recurrence as sr
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.types import digest
from test_m1_ruh_repeated_mediation import RepeatedConfiguration
from test_hb_lxxx_recursive_symbolic_life import RecursiveContinuation

def require(ok,why):
    if not ok:raise RuntimeError(why)

class Retention(RecursiveContinuation):
    def __init__(self,case):
        super().__init__(case,'admit');self.late_offers=[]
    def propose(self,task,p,phase):
        if self.stage=='late':
            if task=='actor_attempt':return {'task':task,'action':'REST'}
            if task=='development':
                self.late_offers=deepcopy(p.get('historically_possible_symbolic_participations',[]))
                return {'task':task,'candidates':[]}
        if self.stage=='recontact' and task=='development':return {'task':task,'candidates':[]}
        return super().propose(task,p,phase)
    def run(self,r,phase):
        super().run(r,phase)
        a=r.ledger.actor('a')[1];w=r.ledger.world()[1];f=deepcopy(a['forms']['symbolic-rest-two']);b=f['historical_formation']['symbolic_participation_basis']
        require(historical_form_standing(a,f),'initial old acquisition stands')
        require(sr.symbolic_participation_sources(a,b['event_ref'],b['experience_ref'],expected=b)==[b],'exact initial historical exercise')
        self.stage='washout';phase['speech']=False
        for i in range(65):
            q=r.step('a',requested_action='WAIT');require((q['attempt'],q['status'])==('WAIT','PERFORMED'),('actual unrelated step',i,q))
        a=r.ledger.actor('a')[1];w=r.ledger.world()[1]
        require(a['forms']['symbolic-rest-two']==f,'old form unchanged')
        require(historical_form_standing(a,a['forms']['symbolic-rest-two']),'old acquisition stands after later unrelated life')
        require(sr.symbolic_participation_sources(a,b['event_ref'],b['experience_ref'],expected=b)==[b],'as-of source survives')
        paths=a['evidence_paths'];old=next(i for i,p in enumerate(paths) if p['event']==b['source_event_ref']);require(len(paths)-old>64,'old outside fresh offer sample')
        self.stage='late';q=r.step('a');require((q['attempt'],q['status'])==('REST','PERFORMED'),'later actual receiving rest')
        require(not [q for q in self.late_offers if q['mediator_ref']=='articulation-two' and q['target_ref']=='symbolic-meal'],'no stale exercise offered as new formation')
        aa=r.ledger.actor('a')[1];ww=r.ledger.world()[1];require(historical_form_standing(aa,aa['forms']['symbolic-rest-two']),'old form standing not contingent on new offer')
        require('symbolic-rest-two' in {q['id'] for q in compose(materialize(aa,ww),actor_access(aa,ww)).recruited},'old power actually recruited again')
        print(json.dumps({'prior_retained':True,'old_source_cut_distance':len(paths)-old,'later_unrelated_steps':65,'fresh_old_source_omitted':True,'old_form_recruited':True,'actor':digest(aa),'world':digest(ww)},sort_keys=True,separators=(',',':')),flush=True)
        self.stage='recontact';phase.update(speech=True,words='Feeding ourselves can open room for attention.')
        require(r.step('b')['status']=='PERFORMED','actual renewed address')
        self.stage='elect';phase['speech']=False
        q=r.step('a');require((q['attempt'],q['status'])==('EAT','PERFORMED'),'newly elected symbolic use')
        source=r.ledger.actor('a')[1]['evidence_paths'][-1]['event']
        self.stage='late';q=r.step('a');require((q['attempt'],q['status'])==('REST','PERFORMED'),'new receiving rest')
        new=[q for q in self.late_offers if q['mediator_ref']=='articulation-two' and q['target_ref']=='symbolic-meal']
        require(len(new)==1 and new[0]['source_event_ref']==source,'fresh exact use restores offer')
        a=r.ledger.actor('a')[1];w=r.ledger.world()[1];require(historical_form_standing(a,a['forms']['symbolic-rest-two']),'old form still stands')
        require(r.verify()['valid'],'valid actual ledger')
        print(json.dumps({'renewed_use_restores_offer':True,'new_source_distinct':source!=b['source_event_ref'],'earlier_form_preserved':True,'actor':digest(a),'world':digest(w)},sort_keys=True,separators=(',',':')),flush=True)

case=RepeatedConfiguration();case.arm('APPROACH','admit',symbolic_mode='admit',participation_mode='admit',continuation=Retention(case))
