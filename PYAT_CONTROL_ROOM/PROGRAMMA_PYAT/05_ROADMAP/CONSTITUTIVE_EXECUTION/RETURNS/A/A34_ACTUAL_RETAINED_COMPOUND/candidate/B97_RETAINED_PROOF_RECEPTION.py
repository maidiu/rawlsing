"""Receipt-bound validation of frozen rivals against retained complete cases.

The numerical proof binds all projected evidence, not merely the affine problem.
Incumbent Study reads and explicit correspondences are rechecked on replay.
A frozen grammar is a supplied premise; neither its training evidence nor the
semantic warrant or population representativeness is authenticated here.
"""
from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,Request,align
from B86_FROZEN_CONTEXT_LAWS import _frames
from B89_REFINEMENT_RIVALS import Grammar,compile
from B91_REFINEMENT_POLICY_REPLAY import _material
from B92_FIXED_DENOMINATOR_FEASIBILITY import prepare,classify
from B96_FIXED_ASSESSMENT_RECEIPTS import AssessmentReceipt,extract,verify
from B93_REFINEMENT_ASSESSMENT import limits


@dataclass(frozen=True)
class ValidationReceipt:
    evidence_digest: str
    assessment: AssessmentReceipt


@dataclass(frozen=True)
class RetainedReceipt:
    source_pin: tuple
    target_pin: tuple
    source_panel: tuple
    target_panel: tuple
    correspondence: Correspondence
    validation: ValidationReceipt


def _prepare(grammar,names,left,right,axes,proof_options):
    if type(grammar) is not Grammar or compile(grammar.parent,grammar.refinements,scope_cap=grammar.scope_cap,rival_budget=grammar.rival_budget).get('grammar')!=grammar:
        raise ValueError('exact frozen rival grammar required')
    names=_frames(names); used=set(grammar.parent.frames)
    for r in grammar.refinements: used.update(r.revision_frames)
    if set(names)&used: raise ValueError('separate validation pair required')
    _,opts=limits('FIXED',proof_options=proof_options)
    parent=grammar.parent; roles=grammar.contexts+(parent.exposure,parent.outcome); d=dict(grammar.domains)
    aligned=tuple(align(rows,axes,roles,d) for rows in (left,right))
    n=tuple(count for _,count in aligned)
    # Aggregate count order is nonsemantic, but row values and counts are not.
    packed=tuple(tuple(sorted((dumps(row,ensure_ascii=False,separators=(',',':')),c) for row,c in rows)) for rows,_ in aligned)
    digest=sha256(dumps(('B97',_material(grammar),names,roles,packed,n),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    p,meta=prepare(aligned[0][0],aligned[1][0],roles,grammar.contexts,parent.exposure,parent.outcome,d,parent.exposed,parent.positive,
        grammar.scopes,grammar.rivals,left_n=n[0],right_n=n[1],scope_cap=grammar.scope_cap,rival_cap=grammar.rival_budget,
        **{k:v for k,v in opts.items() if k in ('variable_cap','compile_cap')})
    return p,meta,digest,n,{k:v for k,v in opts.items() if k not in ('variable_cap','compile_cap')}


def certify_counts(grammar,names,left,right,axes,*,proof_options=None):
    p,meta,digest,n,opts=_prepare(grammar,names,left,right,axes,proof_options)
    if p is None: return dict(status='HELD',reason=meta['reason'],observed_n=n)
    q=classify(p,**opts)
    if q['status']!='ASSESSED': return dict(status='HELD',assessment=q,observed_n=n)
    c=extract(p,q); labels=verify(p,c,**opts)
    if labels is None: raise ValueError('generated validation proof did not replay')
    return dict(status='VERIFIED',observed_n=n,labels=labels,receipt=ValidationReceipt(digest,c),
        grade='COMPLETE_CASE_FROZEN_RIVAL_VALIDATION_NOT_TRAINING_AUTHORITY')


def replay_counts(receipt,grammar,names,left,right,axes,*,proof_options=None):
    if type(receipt) is not ValidationReceipt: return None
    p,_,digest,_,opts=_prepare(grammar,names,left,right,axes,proof_options)
    if p is None or digest!=receipt.evidence_digest: return None
    return verify(p,receipt.assessment,**opts)


def read_pair(source,panel,source_pin,request,grammar,*,extra_domains=None):
    """Shared incumbent reader and exact typed projection; no new evidence owner."""
    from mastra.inquiry import Study
    from mastra.families import Held
    if type(source) is not Study or type(request) is not Request or type(request.study) is not Study:
        raise ValueError('incumbent Study pair required')
    if request.study is source or request.study.basis_ref==source.basis_ref: raise Held('distinct retained bases required')
    panel=tuple(panel); tp=tuple(request.panel)
    l=source._scientific_panel(panel); r=request.study._scientific_panel(tp); x=request.correspondence
    if l[0]!=source_pin or type(x) is not Correspondence or x.source_pin!=l[0] or x.target_pin!=r[0]: raise Held('changed correspondence grounds')
    if type(grammar) is not Grammar: raise ValueError('frozen grammar required')
    parent=grammar.parent; roles=grammar.contexts+(parent.exposure,parent.outcome); d=dict(grammar.domains)
    extra=dict(extra_domains or {})
    if set(extra)&set(roles) or any(type(k) is not str or not k for k in extra): raise ValueError('distinct extra projection roles required')
    roles+=tuple(extra); d.update(extra)
    a,n=align(l[1],panel,roles,d); b,m=align(r[1],tp,roles,d,x)
    names=(l[0][0].content_hash,r[0][0].content_hash)
    return panel,tp,l,r,x,roles,a,b,names,(n,m)


def recheck_pair(source,request,panel,tp,l,r):
    from mastra.families import Held
    if source._scientific_panel(panel)!=l or request.study._scientific_panel(tp)!=r: raise Held('changed retained proof evidence')


def receive(source,panel,source_pin,request,grammar,*,receipt=None,proof_options=None):
    """Generate or replay through the same incumbent retained reader."""
    from mastra.families import Held
    panel,tp,l,r,x,roles,a,b,names,(n,m)=read_pair(source,panel,source_pin,request,grammar)
    if receipt is None:
        result=certify_counts(grammar,names,a,b,roles,proof_options=proof_options)
        if result['status']=='VERIFIED': result=dict(result,receipt=RetainedReceipt(l[0],r[0],panel,tp,x,result['receipt']))
    else:
        if type(receipt) is not RetainedReceipt or (receipt.source_pin,receipt.target_pin,receipt.source_panel,receipt.target_panel,receipt.correspondence)!=(l[0],r[0],panel,tp,x):
            raise Held('changed retained proof grounds')
        labels=replay_counts(receipt.validation,grammar,names,a,b,roles,proof_options=proof_options)
        if labels is None: raise Held('retained scientific proof not verified')
        result=dict(status='VERIFIED',observed_n=(n,m),labels=labels,receipt=receipt)
    recheck_pair(source,request,panel,tp,l,r)
    return dict(result,grade='INCUMBENT_RETAINED_PROOF_REPLAY_NOT_TOTAL_ELIGIBILITY_OR_TRAINING_AUTHORITY')
