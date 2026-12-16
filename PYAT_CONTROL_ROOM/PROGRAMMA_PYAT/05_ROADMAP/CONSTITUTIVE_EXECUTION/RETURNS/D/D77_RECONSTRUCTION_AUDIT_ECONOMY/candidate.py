class AccessHold(RuntimeError):
    pass


def _audit(before,after,mapping):
    """Exact witness contraction, ignoring only revised scope and access labels.
    Compare every material schedule and its same-law scientific support.
    Correlated residual grants are subsequently rebuilt by C106/C107 and C105.
    """
    def index(reading,reverse=None):
        rows={};labels=[]
        for c in reading.material.cases:
            scope=c.scope if reverse is None else reverse[c.scope]
            for o in c.outcomes:
                ids={}
                for s in o.schedules:
                    k=(scope,c.withdrawn,s)
                    if k in rows:raise AccessHold('duplicate exact schedule')
                    rows[k]=(o.attained,o.gross,o.burdens,o.controllers,tuple(sorted(o.unresolved)))
                    ids[s]=k
                labels.append(ids)
        laws={}
        for law in reading.laws:
            key=(frozenset(law.focus_counts),tuple(frozenset(r) for r in law.offer_counts))
            if key in laws or len(law.schedules)!=len(labels):raise AccessHold('aliased scientific law or outcomes')
            keep=set()
            for ids,schedules in zip(labels,law.schedules):
                # Resolve each schedule through its exact outcome-local index.
                # Reuse the full scoped key allocated during material indexing.
                try:keep.update(ids[s] for s in schedules)
                except KeyError:raise AccessHold('unbound supported schedule') from None
            laws[key]=keep
        return rows,laws
    reverse={new:old for old,(new,_) in mapping.items()}
    if len(reverse)!=len(mapping):raise AccessHold('aliased revised field')
    a,al=index(before);b,bl=index(after,reverse)
    expected={}
    for k,v in a.items():
        settled=mapping[k[0]][1]
        if any(settled.get(x) is False for x in k[2]):continue
        expected[k]=(*v[:4],tuple(x for x in v[4] if x not in settled))
    if expected!=b or al.keys()!=bl.keys() or any(al[k]&b.keys()!=bl[k] for k in al):
        raise AccessHold('reconstructed material or scientific witness contraction differs')
    return (len(a),len(b),len(al),sum(map(len,al.values())),sum(map(len,bl.values())))
