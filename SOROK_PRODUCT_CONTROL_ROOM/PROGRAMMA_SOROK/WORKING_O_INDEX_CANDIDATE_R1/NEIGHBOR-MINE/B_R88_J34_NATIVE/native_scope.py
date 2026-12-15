"""Actual actor-selected blocked FEED and a later admitted scope change.
A scoped historical reader court, not complete care-motif admission.
"""
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
import json,sys
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.relational_metabolism import _prior_feeding_form_basis
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.types import digest
from test_h39_m2_dependent_mobility import mobility_world
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'B_R88_J33_COURT'))
from proposal import prior_feeding_basis_with_scope_cut

def require(x,label):
    if not x:raise RuntimeError(label)

def arm(change):
    phase='blocked'
    def model(t,p):
        if t=='expression':return {'task':t,'surface':'ordinary life'}
        if t=='actor_attempt':
            if phase=='blocked' and p['actor']['id']=='mother':
                rows=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care' and q['world_request']['addressed_party_ref']=='nadia'];q,=rows
                return {'task':t,'practical_option_id':q['option_id']}
            return {'task':t,'action':'WAIT'}
        if t=='development':
            if p['actor']['id']=='mother' and phase=='blocked':
                return {'task':t,'candidates':[{'kind':'ADD_FORM','form':{'id':'feeding','kind':'PRACTICE','content':'Try to feed Nadia.','cues':['attempt_not_completed'],'enables':['FEED'],'scope':{'locations':['home'],'counterpart':'nadia'}}}]}
            if p['actor']['id']=='mother' and phase=='change' and change:
                return {'task':t,'candidates':[{'kind':'CHANGE_RECRUITMENT_SCOPE','form_id':'feeding','new_scope':{'locations':['workshop'],'counterpart':'nadia'}}]}
            return {'task':t,'candidates':[]}
        raise RuntimeError(t)
    svc=ValidatingSemanticService(CallbackLLMProvider(model))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,p=mobility_world();w['holdings']['mother']['food']=0.;r.ledger.initialize(w,p)
        get=lambda:r.ledger.actor('mother')[1]
        try:
            out=r.step('mother');require(out['status']=='BLOCKED' and out['attempt']=='FEED',out)
            a=get();require('feeding' in a['forms'],'form not admitted');require(a['evidence_paths'][-1]['purpose_status']=='ACTOR_POLICY_SELECTED_PROJECT_COURSE',a['evidence_paths'][-1]);require('attempt_not_completed' in a['evidence_paths'][-1]['received_cue_tags'],'missing personal cue')
            phase='cut';r.step('mother');a=get();cut=a['evidence_paths'][-1]['event'];m={'source_forms':['other_care','other_petition']};prior=_prior_feeding_form_basis(a,m,'feeding',cut);require(prior is not None,'historical basis absent')
            before=deepcopy(a['forms']['feeding']);phase='change';r.step('mother');a=get();f=a['forms']['feeding'];now=_prior_feeding_form_basis(a,m,'feeding',cut);alt=prior_feeding_basis_with_scope_cut(a,m,'feeding',cut,_prior_feeding_form_basis,digest)
            require(historical_form_standing(a,f),'original form no longer standing');require((now==prior)==(not change),'original reader contrast');require(alt==prior,'as-of historical scope not conserved');require((f['scope']!=before['scope'])==change,'scope change did not settle');require(r.verify()['valid'],'ledger invalid');snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
            source_cut=deepcopy(a);source_cut['evidence_paths']=[v for v in source_cut['evidence_paths'] if v['event']!=before['origin'][0]];require(prior_feeding_basis_with_scope_cut(source_cut,m,'feeding',cut,_prior_feeding_form_basis,digest) is None,'source cut not refused')
            row={'change':change,'blocked':out['status'],'selection':out['selection_grade'],'prior_digest':digest(prior),'incumbent_conserves':now==prior,'proposal_conserves':alt==prior,'scope':f['scope'],'prior_scopes':f.get('prior_scopes',[]),'form_stands':True,'world':digest(snap[0][1]),'cold':True}
        finally:r.close()
        r=ConstitutiveRuntime(db,semantic=svc)
        try:require((r.ledger.world(),r.ledger.actors(),r.ledger.events())==snap and r.verify()['valid'],'cold failed')
        finally:r.close()
        return row
if __name__=='__main__':
    rows=[arm(False),arm(True)];require(rows[0]['world']==rows[1]['world'],'world mismatch');print(json.dumps(rows,sort_keys=True,separators=(',',':')))
