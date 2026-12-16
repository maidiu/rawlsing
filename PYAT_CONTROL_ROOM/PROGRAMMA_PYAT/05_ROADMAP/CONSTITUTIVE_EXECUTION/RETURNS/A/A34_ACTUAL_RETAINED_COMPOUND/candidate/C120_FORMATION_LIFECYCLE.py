"""C120: explicitly modeled bearer/need life courses; no person or authority issuance."""
from dataclasses import dataclass

@dataclass(frozen=True)
class LifeChange:
    kind: str
    identity: str
    triggers: tuple
    account: str

def lifecycle(parent, field, packet):
    """Compile prospective boundary changes from a previously admitted model packet.
    Every change is conditioned on an exact earlier modeled course. A bearer
    departure is a departure from this bounded field, not a claim of death.
    Retired needs survive in the predecessor/history, never as missing observations.
    """
    from C115_BECOMING_FORMATIONS import require,exact,strings
    prior=set(parent.roster)
    historical={b for h in parent.history for b in h[9]}
    need_ids={k for k,b,p in parent.claims}
    past_needs={k for h in parent.history for k,b,p in h[7]}
    p=packet.get('lifecycle',[])
    require(type(p) is list and len(p)<=64,'bounded lifecycle changes')
    changes=[];seen=set()
    for row in p:
        exact(row,'kind identity triggers account')
        k,b,t,account=row['kind'],row['identity'],row['triggers'],row['account']
        require(k in ('entry','departure','collective_formation','need_emergence','need_retirement')
                and type(b) is str and b and (k,b) not in seen
                and strings(t) and t and set(t)<=set(field.rules)
                and type(account) is str and account.strip() and len(account)<=1000,
                'unbound lifecycle change')
        if k in ('entry','collective_formation'):
            require(b not in historical,'bearer identity already existed; no implicit resurrection')
            if k=='collective_formation':
                participants={v for a in t for v in field.rules[a].parties if v in prior}
                require(len(participants)>=2,'collective formation requires plural prior participants')
        elif k=='departure':
            require(b in prior,'departure of unknown bearer')
        elif k=='need_emergence':
            require(b not in past_needs,'need identity already existed')
        elif k=='need_retirement':
            require(b in need_ids,'retirement of unknown need')
        seen.add((k,b));changes.append(LifeChange(k,b,tuple(t),account))
    entrants={x.identity for x in changes if x.kind in ('entry','collective_formation')}
    departures={x.identity for x in changes if x.kind=='departure'}
    emerged={x.identity for x in changes if x.kind=='need_emergence'}
    retired={x.identity for x in changes if x.kind=='need_retirement'}
    require(len(entrants)==sum(x.kind in ('entry','collective_formation') for x in changes)
            and not entrants&departures and not emerged&retired,'conflicting lifecycle changes')
    # Conditional alternative inapplicable, not evidence of historical falsity.
    applies=all(set(x.triggers)<=set(parent.schedule) for x in changes)
    return tuple(changes),prior-departures|entrants,entrants,departures,emerged,retired,applies

def verify_needs(parent, claims, emerged, retired, departures):
    from C115_BECOMING_FORMATIONS import require
    before={k:b for k,b,p in parent.claims}
    after={k:b for k,(b,p) in claims.items()}
    require(set(after)==(set(before)-retired)|emerged,
            'unaccounted need emergence or retirement')
    require(all(after[k]==before[k] for k in set(after)&set(before)),
            'continuing need bearer changed')
    require(all(b not in departures for b in after.values()),
            'departed bearer has active need; explicit boundary retirement required')
