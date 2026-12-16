"""B74: originate rival bundles from frozen empirical discoveries.

Compose training-only nomination and target-side feasibility/inquiry. Bundles
are explicit predictive claims, not causal accounts or source authority.
"""
from collections import defaultdict
from itertools import combinations
from B66_FROZEN_TRANSFER import freeze,Frozen
from B71_JOINT_INQUIRY import Rival
from B73_ADAPTIVE_JOINT_POLICY import policy


def rivals(frozen,*,budget=64,hypothesis_cap=128):
    if type(frozen) is not Frozen or type(budget) is not int or budget<1 or type(hypothesis_cap) is not int or not 1<=hypothesis_cap<=128:
        raise ValueError('explicit bounded rival grammar required')
    hs=frozen.hypotheses
    if len(hs)>hypothesis_cap: return dict(status='HELD',reason='HYPOTHESIS_CAP',rivals=())
    if not hs: return dict(status='NO_DISCOVERY',rivals=())
    by_condition=defaultdict(list); by_event=defaultdict(list)
    for i,h in enumerate(hs): by_condition[h.condition].append(i); by_event[h.event].append(i)
    groups=[('global',tuple(range(len(hs))))]+[(f'context{k}',tuple(v)) for k,v in enumerate(by_condition.values())]
    def bundles():
        for scope,indices in groups:
            for label,d,w in [('replication','REPLICATE',None),('reversal','REVERSE',None),('no_residual','ZERO',None),('full_advantage',None,'FULL'),('proper_advantage',None,'PROPER')]:
                yield (f'{scope}:{label}',tuple((i,d,w) for i in indices),'COHERENT_SCOPE')
    def contrasts():
        for event,indices in by_event.items():
            for i,j in combinations(indices,2):
                if hs[i].condition!=hs[j].condition:
                    yield (f'fracture:{i}:{j}',((i,'REPLICATE',None),(j,'REVERSE',None)),'CROSS_CONTEXT_EVENT')
                    yield (f'fracture:{j}:{i}',((i,'REVERSE',None),(j,'REPLICATE',None)),'CROSS_CONTEXT_EVENT')
    def local():
        for i in range(len(hs)):
            for label,d,w in [('replicate','REPLICATE',None),('reverse','REVERSE',None),('undefined','UNDEFINED',None),('full',None,'FULL'),('proper',None,'PROPER')]:
                yield (f'event{i}:{label}',((i,d,w),),'LOCAL_EVENT')
    streams=[iter(bundles()),iter(contrasts()),iter(local())]; seen={}; visited=0
    # Cap counts visited proposals, including equivalent aliases; this bounds
    # grammar exploration even when many scopes yield identical claims.
    while streams and visited<budget:
        for s in tuple(streams):
            item=next(s,None)
            if item is None: streams.remove(s); continue
            name,claims,kind=item; visited+=1; key=tuple(sorted(claims,key=lambda v:v[0]))
            if key not in seen: seen[key]=[Rival(name,key),[]]
            seen[key][1].append((name,kind))
            if visited==budget: break
    total=5*len(groups)+5*len(hs)+2*sum(1 for inds in by_event.values() for i,j in combinations(inds,2) if hs[i].condition!=hs[j].condition)
    # Global bundles must be retained even under small budget if visited;
    # exact same claim sets are quotiented, with their provenance aliases.
    return dict(status='GENERATED',rivals=tuple(v[0] for v in seen.values()),aliases=tuple((v[0].name,tuple(v[1])) for v in seen.values()),
                visited=visited,unvisited=total-visited,grade='TRAINING_ORIGINATED_PREDICTIVE_RIVALS')


def investigate(training,target,*,discovery_options,rival_options=None,inquiry_options):
    """Train and freeze first; no target input is passed to the discovery call.

    training: keyword arguments of B66.freeze, target: target-side frame,
    rows, axes, mapping and eligible_n. No frame identity establishes actual
    independent observation, and no measurement is issued by this operation.
    """
    f,d=freeze(**training,**discovery_options)
    r=rivals(f,**(rival_options or {}))
    if r['status']!='GENERATED': return dict(frozen=f,discovery=d,rivals=r,inquiry=None)
    q=policy(f,**target,rivals=r['rivals'],**inquiry_options)
    return dict(frozen=f,discovery=d,rivals=r,inquiry=q,grade='GENERATED_DISCOVERY_TO_MODELED_INQUIRY_NOT_NATIVE_EVIDENCE')
