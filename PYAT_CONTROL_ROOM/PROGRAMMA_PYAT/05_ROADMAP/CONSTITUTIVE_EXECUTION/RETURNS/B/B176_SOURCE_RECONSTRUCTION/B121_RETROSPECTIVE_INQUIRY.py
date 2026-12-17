"""Retrospective measurement experiment on explicitly withheld complete counts.

The planner receives masked counts only. A separate compressed oracle retains
known full-cell membership and reveals deterministic subsets after the offer.
This is a retrospective test, not empirical missingness or respondent sampling.
"""
from collections import defaultdict
from fractions import Fraction as F
from B82_CONTEXT_INQUIRY import _counts
from B100_QUANTITATIVE_INQUIRY import _premises
from B106_PARTIAL_QUANTITATIVE_POLICY import policy,certify
from B118_CERTIFIED_POLICY_CONTINUATION import continue_policy
from B105_PARTIAL_QUANTITATIVE_LAWS import _key
from B98_QUANTITATIVE_RIVALS import _satisfied
from B97_RETAINED_PROOF_RECEPTION import read_pair,recheck_pair
from B99_FROZEN_QUANTITATIVE_BANDS import FrozenBands


def mask(full,roles,withheld,cell_cap):
    if type(withheld) is not tuple or any(any(x is None for x in row) for row in full):raise ValueError('explicit complete-case withholding required')
    if type(cell_cap) is not int or cell_cap<1:raise ValueError('positive oracle cell cap required')
    left=dict(full);out=defaultdict(int);seen=set()
    for item in withheld:
        if type(item) is not tuple or len(item)!=3:raise ValueError('exact withheld cell, fields and count required')
        row,fields,n=item
        if (type(row) is not tuple or any(type(v) not in (str,int) for v in row) or row not in left
            or type(fields) is not tuple or not fields or tuple(a for a in roles if a in fields)!=fields
            or type(n) is not int or not 1<=n<=left[row] or (row,fields) in seen):raise ValueError('invalid or overlapping withholding')
        seen.add((row,fields));left[row]-=n;visible=tuple(None if a in fields else v for a,v in zip(roles,row));out[row,visible,()]+=n
    for row,n in left.items():
        if n:out[row,row,()]+=n
    if len(out)>cell_cap:raise ValueError('oracle cell cap')
    return dict(out)


def visible(ledger):
    out=defaultdict(int)
    for (_,row,tag),n in ledger.items():out[row,tag]+=n
    return dict(out)


def full_counts(ledger):
    out=defaultdict(int)
    for (row,_,_),n in ledger.items():out[row]+=n
    return dict(out)


def reveal(ledger,scoped,states,roles,successes,cell_cap):
    """Deterministic lexical full-cell selection, no case expansion or random law."""
    o,spent=scoped.offer,scoped.spent
    if type(successes) is not int or not 0<=successes<=o.attempts:raise ValueError('invalid modeled success count')
    keys=tuple(sorted((k for k in ledger if k[1:]==(o.pattern,spent)),key=_key))
    if sum(ledger[k] for k in keys)<o.attempts or set(spent)&set(o.fields):raise ValueError('oracle attempt rights unavailable')
    out=dict(ledger);ans=[0]*(1+len(states));rem=o.attempts;success=successes
    tag=tuple(a for a in roles if a in spent or a in o.fields)
    for key in keys:
        n=min(rem,out[key]);rem-=n;out[key]-=n
        if not out[key]:del out[key]
        full,row,_=key;good=min(n,success);success-=good;bad=n-good
        if good:
            target=tuple(x if a in o.fields else v for a,x,v in zip(roles,full,row))
            if target not in states:raise ValueError('oracle truth outside answer domain')
            k=(full,target,tag);out[k]=out.get(k,0)+good;ans[states.index(target)+1]+=good
        if bad:
            k=(full,row,tag);out[k]=out.get(k,0)+bad;ans[0]+=bad
        if not rem:break
    if rem or success or full_counts(out)!=full_counts(ledger):raise AssertionError('oracle count conservation failed')
    if len(out)>cell_cap:raise ValueError('oracle cell cap')
    return out,tuple(ans)


def truth(g,rs,data,roles):
    """Independent direct full-count rate differences, not feasibility search."""
    xi=roles.index(g.parent.exposure);yi=roles.index(g.parent.outcome);terms=[]
    for scope in g.scopes:
        cond=tuple((roles.index(a),v) for a,v in scope.condition);diffs=[]
        for frame in data:
            n=[0,0];y=[0,0]
            for row,c in frame.items():
                if not all(row[i]==v for i,v in cond):continue
                a=int(row[xi] in g.parent.exposed);n[a]+=c;y[a]+=c*(row[yi] in g.parent.positive)
            diffs.append(F(y[1],n[1])-F(y[0],n[0]) if all(n) else None)
        terms.append(None if None in diffs else diffs[1]-diffs[0])
    def claim(c):
        v=None if any(terms[i] is None for i,w in c.weights) else sum((w*terms[i] for i,w in c.weights),F())
        return _satisfied(c,v)
    return tuple((r.name,'NECESSARY' if all(claim(c) for c in r.claims) else 'IMPOSSIBLE') for r in rs)


def experiment(frozen,names,left,right,axes,*,left_n,right_n,withholding,success_counts=None,cell_cap=100000,offer_budget=16,**options):
    if type(withholding) is not tuple or len(withholding)!=2:raise ValueError('two explicit withholding frames required')
    if success_counts is not None and (type(success_counts) is not tuple or any(type(n) is not int or n<0 for n in success_counts)):raise ValueError('exact simulated response schedule required')
    if 'completion_mode' in options:raise ValueError('retrospective court uses HYBRID mode')
    g,names,_,_,rs=_premises(frozen,names,options.get('prepare_options'),options.get('proof_options'));roles=g.contexts+(g.parent.exposure,g.parent.outcome);d=dict(g.domains)
    data=(_counts(left,axes,roles,d,left_n),_counts(right,axes,roles,d,right_n))
    ledger=tuple(mask(f,roles,w,cell_cap) for f,w in zip(data,withholding))
    masked=tuple(tuple((r,n) for (r,tag),n in visible(f).items()) for f in ledger)
    args=(frozen,names,*masked,roles);opts=dict(options,left_n=left_n,right_n=right_n,completion_mode='HYBRID')
    plan=policy(*args,**opts,offer_budget=offer_budget)
    base=dict(masked=masked,truth=truth(g,rs,data,roles),selection='DETERMINISTIC_LEXICAL_FULL_CELL_SUBSETS',grade='RETROSPECTIVE_WITHHOLDING_NOT_ACTUAL_MISSINGNESS_OR_ACQUISITION')
    if not plan['root']['guaranteed']:return dict(base,status='UNPROVED_POLICY',plan=plan,history=())
    c=certify(plan,*args,**opts)['certificate'];history=();state=continue_policy(c,history,*args,**opts)
    while state['status']=='NEXT_MEASUREMENT':
        s=state['next_offer'];o=s.offer
        if success_counts is not None and len(history)>=len(success_counts):raise ValueError('response schedule ended before inquiry')
        count=o.attempts if success_counts is None else success_counts[len(history)]
        v,answer=reveal(ledger[o.side],s,state['answer_states'],roles,count,cell_cap)
        ledger=tuple(v if i==o.side else f for i,f in enumerate(ledger));history+=((s,answer),)
        state=continue_policy(c,history,*args,**opts)
        if tuple(visible(f) for f in ledger)!=tuple(dict(f) for f in state['attempt_groups']):raise AssertionError('oracle and certified transition diverged')
    if success_counts is not None and len(history)!=len(success_counts):raise ValueError('unused simulated response schedule')
    if state['status']=='SETTLED' and state['labels']!=base['truth']:raise AssertionError('certified conclusion differs from known complete truth')
    return dict(base,status=state['status'],certificate=c,history=history,state=state,unrevealed=tuple(sum(n for (_,row,_),n in f.items() if None in row) for f in ledger))


def receive(source,panel,source_pin,request,frozen,*,withholding,**options):
    if type(frozen) is not FrozenBands:raise ValueError('frozen bands required')
    panel,tp,l,r,x,roles,a,b,names,n=read_pair(source,panel,source_pin,request,frozen.grammar)
    q=experiment(frozen,names,a,b,roles,left_n=n[0],right_n=n[1],withholding=withholding,**options)
    recheck_pair(source,request,panel,tp,l,r)
    return dict(q,retained_grounds=(l[0],r[0],panel,tp,x),observed_n=n,grade='INCUMBENT_RETAINED_RETROSPECTIVE_WITHHOLDING_NOT_ACTUAL_MISSINGNESS')
