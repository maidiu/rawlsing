"""Actual recurrent and second-generation symbolic life; copy-local source-cut court."""
from copy import deepcopy
import json,sys,unittest
from um_sorok_organism import slow_recurrence as sr
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.types import digest
from test_m1_ruh_repeated_mediation import RepeatedConfiguration
from test_hb_lxxx_recursive_symbolic_life import RecursiveContinuation

def require(ok,why):
    if not ok:raise RuntimeError(why)

class Selected(RecursiveContinuation):
    def __init__(self,case):
        super().__init__(case,'admit');self.issued=None
    def propose(self,task,p,phase):
        if self.stage!='address' or task!='development' or p['experience'].get('status')!='OBSERVED':
            return super().propose(task,p,phase)
        e=p['experience'];offers=p['historically_possible_symbolic_recognitions'];q,=[q for q in offers if {'symbolic-meal','recurrent-tension'}<={v['form_ref'] for v in q['targets']}]
        t,=[v for v in q['targets'] if v['form_ref']=='recurrent-tension'];self.issued=(deepcopy(e),deepcopy(q))
        return {'task':task,'candidates':[{'kind':'ADD_FORM',
            'form':{'id':'selected-articulation','kind':'MEDIATOR','content':'Quiet belongs to ordinary life.',
                    'cues':['speech'],'scope':{'locations':['home']},'enables':[],'access':'articulated'},
            'source_links':[{'source_form_ref':'recurrent-tension','relation':'RECRUITS','direction':'FROM_NEW_FORM'}],
            'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                'prior_episode_refs':[t['origin_episode_ref']],'source_form_refs':['recurrent-tension'],
                'retain_current_receipt_witness':True,'symbolic_recognition_basis_ref':q['id']}}]}
    def run(self,r,phase):
        phase.update(speech=False,participation=None);self.stage='washout'
        for _ in range(8):r.step('a',requested_action='WAIT')
        self.stage='address';phase.update(speech=True,words='Quiet has a place in ordinary life.')
        require(r.step('b')['status']=='PERFORMED','actual address');a=r.ledger.actor('a')[1]
        e,b=self.issued;ev=b['event_ref'];form=a['forms']['selected-articulation'];refs=['recurrent-tension']
        require(form['historical_formation']['symbolic_recognition_basis']==b,'exact issued basis')
        require(historical_form_standing(a,form),'actual form standing')
        require(b in sr.possible_symbolic_recognitions(a,e,ev),'incumbent original roster')
        cut=deepcopy(a);del cut['forms']['symbolic-meal'];require(historical_form_standing(cut,cut['forms']['selected-articulation']),'unchosen source must not be ancestor')
        require(b not in sr.possible_symbolic_recognitions(cut,e,ev),'bounded roster drift not exposed')
        fresh=sr.symbolic_recognition_sources(cut,ev,e['ref'],b['received_words'],b['current_sign_ref'],only_targets=set(refs))
        require(len(fresh)==1 and fresh[0]['targets']==[v for v in b['targets'] if v['form_ref'] in refs],'selected actual witness remains')
        selected_cut=deepcopy(a);selected_cut['forms']['recurrent-tension']['content']='unqualified substituted meaning'
        receipt_cut=deepcopy(a);receipt_cut['evidence_paths']=[p for p in receipt_cut['evidence_paths'] if p.get('event')!=ev]
        require(not historical_form_standing(selected_cut,selected_cut['forms']['selected-articulation']),'changed chosen meaning')
        require(not historical_form_standing(receipt_cut,receipt_cut['forms']['selected-articulation']),'missing addressed receipt')
        fixed=hasattr(sr,'requalify_issued_symbolic_recognition')
        if fixed:
            q=sr.requalify_issued_symbolic_recognition
            require(q(a,e,ev,[b],b['id'],refs)==b,'unchanged selected witness')
            require(q(cut,e,ev,[b],b['id'],refs)==b,'unchosen removal must not reblock')
            for actor,issued,ref,chosen in [(selected_cut,[b],b['id'],refs),(receipt_cut,[b],b['id'],refs),(a,[],b['id'],refs),(a,[b,b],b['id'],refs),(a,[b],'invented',refs),(a,[b],b['id'],['invented']),(a,[b],b['id'],refs+refs)]:
                require(q(actor,e,ev,issued,ref,chosen) is None,'hostile issued requalification')
        require(r.ledger.actor('a')[1]==a and r.verify()['valid'],'copy cuts changed actual ledger')
        print(json.dumps({'fixed':fixed,'actual_world':digest(r.ledger.world()[1]),'actual_actor':digest(a),
             'actual_form':digest(form),'issued_targets':[v['form_ref'] for v in b['targets']],
             'selected_ref':refs[0],'unchosen_roster_changes':True,'selected_standing_survives':True,
             'selected_and_receipt_cuts_refused':True,'exact_selected_admission_reader':fixed},sort_keys=True,separators=(',',':')))

case=RepeatedConfiguration();c=Selected(case)
case.arm('APPROACH','admit',symbolic_mode='admit',participation_mode='admit',continuation=c)
