"""Quantitative proof replay over exact incumbent retained comparison frames.

The frozen calibration is a supplied premise. Complete-case counts are not total
eligible populations. Mathematical wire bytes never grant source authority.
"""
from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,align
from B97_RETAINED_PROOF_RECEPTION import read_pair,recheck_pair
from B91_REFINEMENT_POLICY_REPLAY import _material
from B100_QUANTITATIVE_INQUIRY import _premises
from B99_FROZEN_QUANTITATIVE_BANDS import _problem,FrozenBands
from B98_QUANTITATIVE_RIVALS import classify
from B101_QUANTITATIVE_PROOF_REPLAY import receipt as extract,verify_receipt
from B102_PROOF_WIRE import encode,decode


@dataclass(frozen=True)
class Validation:
    evidence_digest: str
    wire: bytes


@dataclass(frozen=True)
class RetainedValidation:
    source_pin: tuple
    target_pin: tuple
    source_panel: tuple
    target_panel: tuple
    correspondence: Correspondence
    validation: Validation


def _prepare(frozen,names,left,right,axes,prepare_options,proof_options):
    g,names,prep,proof,rs=_premises(frozen,names,prepare_options,proof_options)
    roles=g.contexts+(g.parent.exposure,g.parent.outcome); d=dict(g.domains)
    aligned=tuple(align(rows,axes,roles,d) for rows in (left,right)); n=tuple(v for _,v in aligned)
    packed=tuple(tuple(sorted((dumps(row,ensure_ascii=False,separators=(',',':')),c) for row,c in rows)) for rows,_ in aligned)
    digest=sha256(dumps(_material(('B103',frozen,names,roles,packed,n)),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    p,m=_problem(g,aligned[0][0],aligned[1][0],roles,n,prep)
    return p,m,digest,n,rs,proof


def certify_counts(frozen,names,left,right,axes,*,prepare_options=None,proof_options=None,wire_options=None):
    p,m,digest,n,rs,proof=_prepare(frozen,names,left,right,axes,prepare_options,proof_options)
    if p is None: return dict(status='HELD',reason=m['reason'],observed_n=n)
    q=classify(p,rs,**proof)
    if q['status']!='ASSESSED': return dict(status='HELD',assessment=q,observed_n=n)
    c=extract(p,rs,q); labels=verify_receipt(p,rs,c,**proof)
    if labels is None: raise ValueError('generated quantitative proof did not replay')
    try: wire=encode(c,**dict(wire_options or {}))
    except ValueError as e: return dict(status='HELD',reason='WIRE_LIMIT_OR_FORMAT',detail=str(e),observed_n=n)
    return dict(status='VERIFIED',observed_n=n,labels=labels,receipt=Validation(digest,wire))


def replay_counts(receipt,frozen,names,left,right,axes,*,prepare_options=None,proof_options=None,wire_options=None):
    if type(receipt) is not Validation: return None
    p,_,digest,_,rs,proof=_prepare(frozen,names,left,right,axes,prepare_options,proof_options)
    if p is None or receipt.evidence_digest!=digest: return None
    try: c=decode(receipt.wire,**dict(wire_options or {}))
    except (ValueError,TypeError): return None
    return verify_receipt(p,rs,c,**proof)


def receive(source,panel,source_pin,request,frozen,*,receipt=None,**options):
    from mastra.families import Held
    if type(frozen) is not FrozenBands: raise ValueError('frozen quantitative bands required')
    panel,tp,l,r,x,roles,a,b,names,n=read_pair(source,panel,source_pin,request,frozen.grammar)
    if receipt is None:
        result=certify_counts(frozen,names,a,b,roles,**options)
        if result['status']=='VERIFIED': result=dict(result,receipt=RetainedValidation(l[0],r[0],panel,tp,x,result['receipt']))
    else:
        if type(receipt) is not RetainedValidation or (receipt.source_pin,receipt.target_pin,receipt.source_panel,receipt.target_panel,receipt.correspondence)!=(l[0],r[0],panel,tp,x): raise Held('changed quantitative proof grounds')
        labels=replay_counts(receipt.validation,frozen,names,a,b,roles,**options)
        if labels is None: raise Held('retained quantitative proof not verified')
        result=dict(status='VERIFIED',observed_n=n,labels=labels,receipt=receipt)
    recheck_pair(source,request,panel,tp,l,r)
    return dict(result,grade='INCUMBENT_RETAINED_QUANTITATIVE_REPLAY_NOT_TRAINING_OR_POPULATION_AUTHORITY')
