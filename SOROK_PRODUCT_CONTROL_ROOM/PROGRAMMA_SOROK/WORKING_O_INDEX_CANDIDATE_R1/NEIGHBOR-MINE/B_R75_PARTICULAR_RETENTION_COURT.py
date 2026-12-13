# Exact reader excerpts from HB LVI-LVII, controlled qualification shims.
# Not a joined native run; no claim that 256 unrelated rows are reached naturally.
from copy import deepcopy as copy
KEY='particular_address_context'
def _text(x):
    return type(x) is str and bool(x)
def latest_appraisal(owner, exp):
    return exp.get('qualified_appraisal')
def particular_affect_stands(owner, exp, aff):
    return aff.get('qualified') is True

def annotate_options(owner, alternatives):
    """Attach only to exact currently issued matching alternatives; no score edit."""
    by_course={}
    for exp in owner.get('expectations',[])[-256:]:
        if KEY not in exp or exp.get('state') in (None,'STILL_PENDING'):continue
        row=latest_appraisal(owner,exp)
        if row is None:continue
        ctx=exp[KEY]
        by_course.setdefault((ctx['project_ref'],ctx['recipient_ref']),[]).append({
            'expectation_ref':exp['id'],'state':exp['state'],'context':copy(ctx),
            'appraisal_event_ref':row['event'],'received_sign_ref':row['perceived_cue_ref'],
            **({'indirect_evidence_not_a_direct_reply':True,
                'evidence_kind':row['particular_address_appraisal_basis']['sign']['evidence_kind']}
               if row['particular_address_appraisal_basis'].get('indirect_evidence_not_a_direct_reply') else {}),
            'not_prediction_of_current_other_or_conscious_report':True})
    for alt in alternatives:
        alt.pop('particular_address_appraisals',None)
        req=alt.get('world_request') or {};recipient=req.get('addressed_party_ref')
        if (not _text(recipient) or req!={'operation':'SPEAK','addressed_party_ref':recipient,'material_object_ref':None}
                or alt.get('binding_status')=='UNBOUND_PARTY_NOT_PRESENT'):continue
        rows=by_course.get((alt.get('project_id'),recipient),[])
        if rows:alt['particular_address_appraisals']=copy(rows[-12:])

def annotate_affects(owner, alternatives, location):
    """Specific acquired affect is an optional current, never a score or right.

    Keep this typed reader separate from the generic project's affect roster
    until higher-order/expressive consumers also qualify its recipient scope.
    The existing actor attempt receives the actual matching alternative.
    """
    by_course={}
    for exp in owner.get('expectations',[])[-256:]:
        if KEY not in exp:continue
        ctx=exp[KEY]
        for aff in exp.get('affective_organizations',[]):
            if aff.get('basis',{}).get('location')!=location or not particular_affect_stands(owner,exp,aff):continue
            by_course.setdefault((ctx['project_ref'],ctx['recipient_ref']),[]).append(aff)
    for alt in alternatives:
        alt.pop('particular_address_affective_organizations',None)
        req=alt.get('world_request') or {};recipient=req.get('addressed_party_ref')
        if (not _text(recipient) or req!={'operation':'SPEAK','addressed_party_ref':recipient,'material_object_ref':None}
                or alt.get('binding_status')=='UNBOUND_PARTY_NOT_PRESENT'):continue
        rows=by_course.get((alt.get('project_id'),recipient),[])
        if rows:alt['particular_address_affective_organizations']=copy(rows[-8:])

E={'id':'old','state':'ACTOR_INTERPRETS_SUPPORTED',KEY:{'project_ref':'p','recipient_ref':'B'},'qualified_appraisal':{'event':'e','perceived_cue_ref':'cue','particular_address_appraisal_basis':{}},'affective_organizations':[{'id':'aff','qualified':True,'basis':{'location':'home'}}]}
A={'project_id':'p','world_request':{'operation':'SPEAK','addressed_party_ref':'B','material_object_ref':None},'score':0.5}
def run(label,n,expected,other='B',location='home',qualified=True,unbound=False,move_old_to_end=False):
    e=copy(E)
    if not qualified:e['qualified_appraisal']=None;e['affective_organizations'][0]['qualified']=False
    filler=[{'id':f'irrelevant{i}','state':'STILL_PENDING'} for i in range(n)]
    actor={'expectations':filler+[e] if move_old_to_end else [e]+filler}
    alt=copy(A);alt['world_request']['addressed_party_ref']=other
    if unbound:alt['binding_status']='UNBOUND_PARTY_NOT_PRESENT'
    before=copy(actor)
    annotate_options(actor,[alt]);annotate_affects(actor,[alt],location)
    actual=('particular_address_appraisals' in alt,'particular_address_affective_organizations' in alt)
    if actual!=expected or actor!=before or alt['score']!=0.5:raise RuntimeError((label,actual,expected))
    print(label,actual)
run('baseline',0,(True,True))
run('255 unrelated pending',255,(True,True))
run('256 unrelated pending',256,(False,False))
run('different Other',0,(False,False),other='C')
run('different site',0,(True,False),location='shop')
run('unqualified source',0,(False,False),qualified=False)
run('unbound Other',0,(False,False),unbound=True)
run('same sources reordered',256,(True,True),move_old_to_end=True)
