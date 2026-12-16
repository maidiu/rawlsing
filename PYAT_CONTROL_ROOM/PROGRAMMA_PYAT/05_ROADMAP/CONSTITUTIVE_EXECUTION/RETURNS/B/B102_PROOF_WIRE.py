"""Bounded, canonical, non-executable wire format for mathematical receipts.

Deserialization is not verification. The receiving scientific checker must
reconstruct evidence and premises and replay the decoded certificate.
"""
from dataclasses import fields
from fractions import Fraction as F
from json import dumps,loads
from hashlib import sha256
from B82_CONTEXT_INQUIRY import Offer
from B83_ATTEMPT_AWARE_POLICY import ScopedOffer
from B84_ATTEMPT_POLICY_REPLAY import Certificate
from B95_PROOF_BEARING_POLICY_REPLAY import QueryProof as SignQuery,RivalProof as SignRival
from B96_FIXED_ASSESSMENT_RECEIPTS import AssessmentReceipt as SignReceipt
from B98_QUANTITATIVE_RIVALS import Claim
from B101_QUANTITATIVE_PROOF_REPLAY import QueryProof,RivalProof,AssessmentReceipt
from B110_PARTIAL_ASSESSMENT_RECEIPTS import PartialAssessmentReceipt
from B111_DIRECT_ALLOCATION_WITNESSES import AllocationWitnessReceipt
from B117_HYBRID_ASSESSMENT_RECEIPTS import HybridReceipt
from B122_INQUIRY_CHAIN_TYPES import Stage,InquiryChain

# Stable format identifiers, not import paths. No arbitrary class resolution.
_RECORDS=dict((name,t) for name,t in (
    ('offer',Offer),('scoped-offer',ScopedOffer),('policy',Certificate),
    ('sign-query',SignQuery),('sign-rival',SignRival),('sign-assessment',SignReceipt),
    ('quant-claim',Claim),('quant-query',QueryProof),('quant-rival',RivalProof),('quant-assessment',AssessmentReceipt),
    ('partial-quant-assessment',PartialAssessmentReceipt),('allocation-witness',AllocationWitnessReceipt),('hybrid-assessment',HybridReceipt),('inquiry-stage',Stage),('inquiry-chain',InquiryChain)))
_TAGS={v:k for k,v in _RECORDS.items()}
_ROOTS=(Certificate,SignReceipt,AssessmentReceipt,PartialAssessmentReceipt,AllocationWitnessReceipt,HybridReceipt,InquiryChain)
_VERSION='CEI-PROOF-1'


class Limits:
    def __init__(self,byte_cap,node_cap,depth_cap,int_bits):
        if any(type(x) is not int or x<1 for x in (byte_cap,node_cap,depth_cap,int_bits)) or depth_cap>128 or int_bits>4096:
            raise ValueError('bounded positive wire limits required')
        self.byte_cap=byte_cap; self.node_cap=node_cap; self.depth_cap=depth_cap; self.int_bits=int_bits; self.nodes=0

    def visit(self,depth):
        self.nodes+=1
        if self.nodes>self.node_cap or depth>self.depth_cap: raise ValueError('wire structural cap')

    def integer(self,n):
        if type(n) is not int or n.bit_length()>self.int_bits: raise ValueError('wire integer cap/type')
        return n


def _encode(v,limits,depth):
    limits.visit(depth); t=type(v)
    if v is None or t is str: return v
    if t is int: return limits.integer(v)
    if t is F: return ['q',limits.integer(v.numerator),limits.integer(v.denominator)]
    if t is tuple: return ['t',*(_encode(x,limits,depth+1) for x in v)]
    if t in _TAGS: return ['r',_TAGS[t],*(_encode(getattr(v,f.name),limits,depth+1) for f in fields(t))]
    raise ValueError('unsupported wire value')


def _decode(v,limits,depth):
    limits.visit(depth); t=type(v)
    if v is None or t is str: return v
    if t is int: return limits.integer(v)
    if t is not list or not v: raise ValueError('invalid wire value')
    tag=v[0]
    if tag=='q' and len(v)==3:
        a,b=map(limits.integer,v[1:]);
        if b<=0: raise ValueError('invalid rational denominator')
        q=F(a,b)
        if (q.numerator,q.denominator)!=(a,b): raise ValueError('noncanonical rational')
        return q
    if tag=='t': return tuple(_decode(x,limits,depth+1) for x in v[1:])
    if tag=='r' and len(v)>=2 and type(v[1]) is str and v[1] in _RECORDS:
        cls=_RECORDS[v[1]]
        if len(v)!=2+len(fields(cls)): raise ValueError('record arity mismatch')
        return cls(*(_decode(x,limits,depth+1) for x in v[2:]))
    raise ValueError('unknown wire tag')


def encode(receipt,*,byte_cap=16_000_000,node_cap=500_000,depth_cap=128,int_bits=4096):
    limits=Limits(byte_cap,node_cap,depth_cap,int_bits)
    if type(receipt) not in _ROOTS: raise ValueError('receipt root required')
    try: raw=dumps([_VERSION,_encode(receipt,limits,0)],ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
    except (RecursionError,UnicodeError,OverflowError) as e: raise ValueError('invalid receipt encoding') from e
    if len(raw)>byte_cap: raise ValueError('wire byte cap')
    return raw


def decode(raw,*,byte_cap=16_000_000,node_cap=500_000,depth_cap=128,int_bits=4096):
    limits=Limits(byte_cap,node_cap,depth_cap,int_bits)
    if type(raw) is not bytes or len(raw)>byte_cap: raise ValueError('wire bytes required within cap')
    def no_number(v): raise ValueError('inexact JSON number')
    try:
        obj=loads(raw.decode('utf-8'),parse_float=no_number,parse_constant=no_number)
        if type(obj) is not list or len(obj)!=2 or obj[0]!=_VERSION: raise ValueError('unknown wire version')
        value=_decode(obj[1],limits,0)
        if type(value) not in _ROOTS or encode(value,byte_cap=byte_cap,node_cap=node_cap,depth_cap=depth_cap,int_bits=int_bits)!=raw:
            raise ValueError('noncanonical receipt wire')
        return value
    except (RecursionError,UnicodeError,OverflowError) as e: raise ValueError('invalid receipt wire') from e


def digest(raw):
    if type(raw) is not bytes: raise ValueError('exact wire bytes required')
    return sha256(raw).hexdigest()
