"""Bind quantitative calibration and validation to four distinct count frames.

Calibration is deterministically reconstructed, not independently warranted.
Validation uses the existing proof wire, never refits the bands. Retained
frames must be reopened through incumbent Study; no new evidence ownership.
"""
from dataclasses import dataclass
from B85_RETAINED_CONTEXT_TRANSFER import align,Request
from B94_RETAINED_REFINEMENT_CYCLE import CompleteFrame
from B97_RETAINED_PROOF_RECEPTION import read_pair,recheck_pair
from B99_FROZEN_QUANTITATIVE_BANDS import calibrate,FrozenBands
from B103_RETAINED_QUANTITATIVE_PROOFS import certify_counts,replay_counts,Validation


@dataclass(frozen=True)
class CycleReceipt:
    frozen: FrozenBands
    calibration_census: tuple
    calibration_held: tuple
    validation: Validation


@dataclass(frozen=True)
class OwnerReceipt:
    grounds: tuple
    cycle: CycleReceipt


def cycle(grammar,frames,calibration_axes,validation_axes,block,block_domain,grid,*,receipt=None,
          calibration_options=None,validation_options=None):
    if (type(frames) is not tuple or len(frames)!=4 or any(type(f) is not CompleteFrame or type(f.name) is not str or not f.name for f in frames)
        or len({f.name for f in frames})!=4): raise ValueError('four distinct declared frames required')
    roles=grammar.contexts+(grammar.parent.exposure,grammar.parent.outcome); d=dict(grammar.domains)
    if type(block) is not str or block in roles: raise ValueError('distinct calibration block required')
    cd=dict(d); cd[block]=block_domain; cr=roles+(block,)
    copt=dict(calibration_options or {}); vopt=dict(validation_options or {})
    if set(copt)-{'candidate_cap','block_cap','work_cap','prepare_options'} or set(vopt)-{'prepare_options','proof_options','wire_options'}: raise ValueError('explicit phase options required')
    values=[]
    for i,f in enumerate(frames):
        r,n=align(f.rows,calibration_axes if i<2 else validation_axes,cr if i<2 else roles,cd if i<2 else d)
        if type(f.observed_n) is not int or f.observed_n!=n: raise ValueError('complete-case denominator changed')
        values.append((r,n))
    a,n=values[0]; b,m=values[1]; names=tuple(f.name for f in frames[:2])
    t=calibrate(grammar,names,a,b,cr,block,block_domain,grid,left_n=n,right_n=m,**copt)
    base=dict(calibration=t,observed_n=tuple(n for _,n in values),phase_frames=(names,tuple(f.name for f in frames[2:])))
    f=t['frozen']
    if receipt is not None and (type(receipt) is not CycleReceipt or f is None or (f,t['census'],t['held'])!=(receipt.frozen,receipt.calibration_census,receipt.calibration_held)):
        return dict(base,status='REFUSED_CHANGED_CALIBRATION',validation=None)
    if f is None: return dict(base,status=t['status'],validation=None)
    names=base['phase_frames'][1]; a,b=values[2][0],values[3][0]
    if receipt is None:
        v=certify_counts(f,names,a,b,roles,**vopt)
        if v['status']!='VERIFIED': return dict(base,status='HELD_VALIDATION',validation=v)
        receipt=CycleReceipt(f,t['census'],t['held'],v['receipt'])
        labels=v['labels']
    else:
        labels=replay_counts(receipt.validation,f,names,a,b,roles,**vopt)
        if labels is None: return dict(base,status='REFUSED_CHANGED_VALIDATION',validation=None)
    return dict(base,status='VERIFIED',validation=labels,receipt=receipt,
                grade='CALIBRATION_RECONSTRUCTED_VALIDATION_PROOF_REPLAYED_NOT_INDEPENDENT_SAMPLING')


def receive(cal_source,cal_panel,cal_pin,cal_target,val_source,val_panel,val_pin,val_target,
            grammar,block,block_domain,grid,*,receipt=None,**options):
    from mastra.inquiry import Study
    from mastra.families import Held
    if type(cal_source) is not Study or type(val_source) is not Study or type(cal_target) is not Request or type(val_target) is not Request or type(cal_target.study) is not Study or type(val_target.study) is not Study:
        raise ValueError('four incumbent retained frames required')
    studies=(cal_source,cal_target.study,val_source,val_target.study)
    if len({s.basis_ref for s in studies})!=4: raise Held('distinct retained bases across phases required')
    c=read_pair(cal_source,cal_panel,cal_pin,cal_target,grammar,extra_domains={block:block_domain})
    v=read_pair(val_source,val_panel,val_pin,val_target,grammar)
    def unpack(r):
        panel,tp,l,h,x,roles,a,b,names,n=r
        return ((l[0],h[0],panel,tp,x),tuple(CompleteFrame(name,rows,total) for name,rows,total in zip(names,(a,b),n)))
    cg,cf=unpack(c); vg,vf=unpack(v); grounds=(cg,vg)
    if receipt is not None and (type(receipt) is not OwnerReceipt or receipt.grounds!=grounds): raise Held('changed calibration/validation owner grounds')
    result=cycle(grammar,cf+vf,c[5],v[5],block,block_domain,grid,receipt=None if receipt is None else receipt.cycle,**options)
    recheck_pair(cal_source,cal_target,*c[:4]); recheck_pair(val_source,val_target,*v[:4])
    if result['status'].startswith('REFUSED'): raise Held(result['status'])
    if result['status']=='VERIFIED': result=dict(result,receipt=OwnerReceipt(grounds,result['receipt']))
    return dict(result,grade='INCUMBENT_RETAINED_CALIBRATION_AND_VALIDATION_NOT_TRAINING_OR_POPULATION_AUTHORITY')
