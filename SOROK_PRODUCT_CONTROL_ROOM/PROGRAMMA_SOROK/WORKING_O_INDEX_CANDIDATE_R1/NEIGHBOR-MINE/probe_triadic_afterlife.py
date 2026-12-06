"""Sourcefree matched R87 runtime observation of acquired other-model afterlife.
No organism edit. Hypothesis is actor-local, controlled semantic proposal;
not a claim about clinical psychology or a live provider's behavior.
"""
import sys,tempfile,json
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
B=Path(__file__).resolve().parent
P=B/'actual_source/SEAM/ORACLE/UM_SOROK_ORGANISM_R3'
sys.path.insert(0,str(P))
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

def require(x,r):
    if not x:raise AssertionError(r)

def arm(db,hypothesis):
    phase={'name':'witness'}; packets=[]
    def cb(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='development':
            if p['actor']['id']=='witness' and phase['name']=='witness':
                rows=p.get('historically_possible_witnessed_third_party_relations',[])
                if rows:
                    q=rows[0]
                    return {'task':task,'candidates':[{'kind':'CHANGE_OTHER_MODEL','other_ref':q['source_actor_ref'],'about_relation_with_ref':q['target_actor_ref'],'witnessed_cue_ref':q['witnessed_cue_ref'],'hypothesis':hypothesis}]}
            return {'task':task,'candidates':[]}
        if task=='actor_attempt':
            if p['actor']['id']=='witness' and phase['name']=='later':packets.append(deepcopy(p))
            return {'task':task,'action':'WAIT'}
        raise AssertionError(task)
    svc=ValidatingSemanticService(CallbackLLMProvider(cb))
    rt=ConstitutiveRuntime(str(db),semantic=svc)
    try:
        w=blank_world();people=[adult(a,a.title()) for a in ('father','mother','witness')]
        rt.ledger.initialize(w,people)
        event=rt.step('father',requested_action='IMPOSE',target='mother')
        require(event['status']=='PERFORMED','actual imposition')
        acquired=rt.ledger.actor('witness')[1]['other_models']['father'][-1]
        require(acquired['hypothesis']==hypothesis and acquired['about_relation_with_ref']=='mother','exact admitted hypothesis')
        before=deepcopy(rt.ledger.world()[1]); require(rt.verify()['valid'],'witness chain')
    finally:rt.close()
    rt=ConstitutiveRuntime(str(db),semantic=svc)
    try:
        require(rt.ledger.actor('witness')[1]['other_models']['father'][-1]==acquired,'cold conservation')
        phase['name']='later'; situated=rt.situated('witness');result=rt.step('witness')
        require(packets and result['attempt']=='WAIT' and rt.verify()['valid'],'later actual policy selection')
        packet=packets[0];require(hypothesis not in json.dumps(packet),'hypothesis directly exposed in next actor_attempt')
        return {'hypothesis':hypothesis,'cold_retained':True,'later_attempt':result['attempt'],'later_status':result['status'],'packet':packet,'situated':situated,'world_before_later':before,'verified_chain':True}
    finally:rt.close()

def main():
    with tempfile.TemporaryDirectory() as d:
        a=arm(Path(d)/'a.sqlite','TRIADIC_HYPOTHESIS_A: I distrust this relation')
        b=arm(Path(d)/'b.sqlite','TRIADIC_HYPOTHESIS_B: I still identify with him')
    require(a['packet']==b['packet'],'matched later packets differ')
    require(a['situated']==b['situated'],'matched later situated differ')
    require(a['world_before_later']==b['world_before_later'],'matched objective world differs')
    h=lambda x:sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    print(json.dumps({'cut':'9928a747bbedd0b9af9ac1b5c52a24b396b4aaac','arms':[{k:x[k] for k in ('hypothesis','cold_retained','later_attempt','later_status','verified_chain')} for x in (a,b)],'identical_world_before_later':True,'identical_next_situated':True,'identical_next_actor_attempt_packet':True,'packet_sha256':h(a['packet']),'situated_sha256':h(a['situated']),'finding':'At this matched witnessed-imposition route, independently admitted different actor-local other-model hypotheses survive cold reopen but do not differentiate the next situated projection or actor_attempt packet. No assertion of globally absent readers: subsequent witnessed-revaluation path reads previous hypotheses; materialize preserves them. This is a scoped lack of operative recruitment differentiation, not general proof of unimplemented psychology.'},indent=2))
if __name__=='__main__':main()
