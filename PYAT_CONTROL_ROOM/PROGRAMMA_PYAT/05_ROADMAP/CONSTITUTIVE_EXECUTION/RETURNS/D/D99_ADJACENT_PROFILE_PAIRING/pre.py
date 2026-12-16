def _join(base,rule,*,budget):
    """Existential pairing only, never a common law or universal availability.

    Keep the full local table/schedule witnesses, without Cartesian
    materialization of independent count-table combinations. A pair is
    eligible only along the same exact traversed material history.
    """
    require(type(budget) is int and budget>0 and len(base.profile_readings)==2,
            'bounded paired historical staffing required')
    left,right=base.profile_readings
    if base.state!='COMPLETE_CONDITIONAL_TEMPORAL_MATERIAL_READ' or any(
        x.state!='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING' for x in (left,right)):
        return Reading(base,rule,(),(),0,'HELD_INCOMPLETE_LOCAL_STAFFING')
    by_left={};by_right={}
    # Source-local packet identities need not be equal even when the literal
    # response codes coincide. Match actual entrance kind/slot, not actor id.
    def entrances(reading):
        out={}
        for c in reading.cases:
            for ent,p in c.provisions:
                for packet,_ in p.entrances:
                    m=packet.material()
                    key=(c.scope,packet.ref)
                    v=(m['entrance'],m['scenario_slot_not_actor_id'])
                    require(key not in out or out[key]==v,'aliased sourcefree entrance')
                    out[key]=v
        return out
    slots=(entrances(base.left),entrances(base.right))
    for i,(reading,index) in enumerate(((left,by_left),(right,by_right))):
        for p in reading.profiles:
            require((p.scope,p.entrance_ref) in slots[i],'profile packet not at actual local entrance')
            require(p.upper is bool(p.witnesses),'changed local existential support')
            for w in p.witnesses:
                index.setdefault(w.episode,{}).setdefault((p.scope,p.entrance_ref,p.profile),[]).append(w)
    out=[];missing=[];visited=0
    allow=None if rule.allowed is None else frozenset(rule.allowed)
    for t in base.transitions:
        a=by_left.get(t.predecessor,{})
        b=by_right.get(t.successor,{})
        require(all(k[0]==t.left_scope for k in a) and all(k[0]==t.right_scope for k in b),
                'staffed history differs from exact material transition')
        joined=False
        for (ls,lr,lp),lw in a.items():
            for (rs,rr,rp),rw in b.items():
                # Charge all candidate pairs before filtering, including
                # rejected semantic and entrance pairs.
                if visited>=budget:return Reading(base,rule,(),(),visited,'HELD_PAIRED_PROFILE_BUDGET')
                visited+=1
                if slots[0][ls,lr]!=slots[1][rs,rr] or (allow is not None and (lp,rp) not in allow):continue
                qualified=(any(w.qualified_without_unresolved_history for w in lw)
                           and any(w.qualified_without_unresolved_history for w in rw))
                out.append(Witness(lr,rr,lp,rp,t,tuple(lw),tuple(rw),
                    'BOTH_LOCAL_PATHS_QUALIFIED' if qualified else 'CONDITIONAL_HISTORY_UNRESOLVED'))
                joined=True
        if not joined:
            reason=('NO_EARLIER_PROFILE_STAFFING' if not a else 'NO_LATER_PROFILE_STAFFING' if not b
                    else 'NO_ADMITTED_PROFILE_PAIR')
            missing.append((t.predecessor,t.successor,reason))
    return Reading(base,rule,tuple(out),tuple(missing),visited,
                   'COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS')
