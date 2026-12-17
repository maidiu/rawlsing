"""B130: relational geometry of rival survival in qualified finite laws.

Status 0 is insufficient support, 1 contradicted, 2 survives.  Neither a
possible status pair nor its witness is an observed population.
"""
from itertools import combinations, product

STATES = tuple(product(range(3), repeat=2))


def pair_scope(n, budget):
    if type(n) is not int or not 0 <= n <= 8 or type(budget) is not int or not 0 <= budget <= 28:
        raise ValueError('bounded rival-pair coverage required')
    all_pairs = tuple(combinations(range(n), 2))
    return all_pairs[:budget], len(all_pairs) - min(budget, len(all_pairs))


def summarize(states):
    """Exact possible pairs, not probabilities or evidence of mechanisms."""
    states = tuple(sorted(set(states)))
    if not states or any(v not in STATES for v in states):
        raise ValueError('nonempty qualified status-pair set required')
    both = (2, 2) in states
    left = any(a == 2 and b != 2 for a, b in states)
    right = any(a != 2 and b == 2 for a, b in states)
    neither = any(a != 2 and b != 2 for a, b in states)
    if not (both or left or right):
        relation = 'NEITHER_CAN_SURVIVE'
    elif left and right:
        relation = 'OVERLAPPING_RIVALS' if both else 'EXCLUSIVE_SURVIVAL_ALTERNATIVES'
    elif left:
        relation = 'RIGHT_SURVIVAL_IMPLIES_LEFT' if both else 'ONLY_LEFT_CAN_SURVIVE'
    elif right:
        relation = 'LEFT_SURVIVAL_IMPLIES_RIGHT' if both else 'ONLY_RIGHT_CAN_SURVIVE'
    else:
        relation = 'SURVIVAL_EQUIVALENT_ON_THIS_FAMILY'
    return dict(relation=relation, states=[list(v) for v in states],
                both_survive=both, left_only=left, right_only=right,
                neither_survives=neither,
                status_equivalent=all(a == b for a, b in states),
                support_unresolved=any(0 in v for v in states),
                novel_discriminant_needed=both and not (left or right))


def observed(rivals, joint, pairs):
    return [dict(left=rivals[i]['id'], right=rivals[j]['id'],
                 **summarize(((joint[i], joint[j]),)),
                 nomination=None, request=None,
                 grade='OBSERVED_STATUS_PAIR_NOT_CAUSAL') for i,j in pairs]


def symbolic(joint, pairs, logic):
    """Nine attainability indicators plus full pair status, per pair.

    A single compatible-law separation batch can determine which indicators
    vary; no new probability or optimization engine is introduced.
    """
    return tuple(value for i,j in pairs for value in (
        *(logic.And(joint[i] == a, joint[j] == b) for a,b in STATES),
        joint[i] * 3 + joint[j]))


def decode(rivals, pairs, proofs, evaluate, eligible):
    """Recover exact pair possibility sets from incumbent Separation proofs.

    evaluate returns all rival statuses for one feasible *model* witness.
    A changing Boolean has both truth values; an invariant Boolean is read
    from its feasible example.  No witness counts escape as observations.
    """
    if len(proofs) != len(pairs)*10:
        raise ValueError('incomplete pair separation proofs')
    result=[]
    for k,(i,j) in enumerate(pairs):
        batch=proofs[10*k:10*k+10]
        attainable=[]
        for state,p in zip(STATES,batch[:-1]):
            if p.conflict:
                if len(p.conflict)!=2 or p.selected==():
                    raise ValueError('invalid changing indicator proof')
                statuses=[evaluate(w) for w in p.conflict]
                flags=[(v[i],v[j])==state for v in statuses]
                if set(flags)!={False,True}:
                    raise ValueError('indicator witnesses do not discriminate')
                attainable.append(state)
            elif p.selected==():
                v=evaluate(p.example)
                if (v[i],v[j])==state:
                    attainable.append(state)
            else:
                raise ValueError('unresolved indicator without conflict witness')
        whole=batch[-1]
        geometry=summarize(attainable)
        if (len(attainable)==1)!=(whole.selected==() and not whole.conflict):
            raise ValueError('pair status contradicts indicator geometry')
        q=whole.selected
        result.append(dict(left=rivals[i]['id'],right=rivals[j]['id'],
            **geometry,nomination=None if q is None else list(q),
            request=list(q) if q and q in eligible else None,
            grade='COMPATIBLE_FINITE_LAW_STATUS_PAIRS_NOT_OBSERVATION'))
    return result


def select_pair(comparisons, eligible):
    """Prefer an authorized question separating genuinely competing rivals.

    Preserve owner offer order; no acquisition permission is inferred.
    """
    candidates={tuple(r['request']) for r in comparisons
                if r['request'] and r['left_only'] and r['right_only']}
    return next((q for q in eligible if q in candidates),None)
