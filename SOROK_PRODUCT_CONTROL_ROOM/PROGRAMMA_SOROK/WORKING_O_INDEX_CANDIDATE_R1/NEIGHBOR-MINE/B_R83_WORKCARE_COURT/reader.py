def _world_recurrent_work_care_receipt(world,actor,basis):
    """Exact objective work settlements and actual care occurrences.

    Use the existing world claims/occurrences, not an imputed wage
    understanding or the current employer's funds. Paid, partly paid and
    entirely unpaid externally controlled work are distinct valid cases.
    Never expose these analyst-side receipts to the semantic constructor.
    """
    from math import isfinite
    try:
        aid=_aid(actor)
        if basis.get('actor')!=aid:return None
        pairs=basis['recurrent_work_care_courses']
        if len(pairs)!=3:return None
        rows=[];seen=set()
        for p in pairs:
            work,care=p['work'],p['care'];occ={}
            for k,src in (('WORK',work),('CARE',care)):
                q=_one([q for q in world['public_history'] if q.get('primary_occurrence_cue_ref')==src['own_sign_ref']])
                if (not q or (q.get('actor'),q.get('action'),q.get('status'),q.get('clock'),q.get('target'))!=
                        (aid,k,'PERFORMED',src['clock'],src['target'])):return None
                occ[k]=q
            idx=occ['WORK'].get('material_claim_ref')
            claims=world['material_claims']
            if type(idx) is not int or not 1<=idx<=len(claims) or idx in seen:return None
            seen.add(idx);claim=claims[idx-1]
            if (claim.get('worker'),claim.get('site'),claim.get('clock'))!=(aid,work['location'],work['clock']-1):return None
            if sum((q.get('worker'),q.get('clock'))==(aid,claim['clock']) for q in claims)!=1:return None
            paid,due,unpaid=[claim[k] for k in ('wage','wage_due','wage_unpaid')]
            if (not isinstance(claim.get('controller'),str) or claim['controller']==aid
                    or claim.get('worker_control_of_output') is not False
                    or not all(type(x) in (int,float) and isfinite(x) and x>=0 for x in (paid,due,unpaid))
                    or due<=0 or paid>due or round(paid+unpaid,5)!=due):return None
            rows.append({'work_event_ref':work['event_ref'],'care_event_ref':care['event_ref'],
                         'work_occurrence_digest':digest(occ['WORK']),'care_occurrence_digest':digest(occ['CARE']),
                         'material_claim_ref':idx,'material_claim_digest':digest(claim),
                         'settlement_kind':'PAID' if unpaid==0 else 'UNPAID' if paid==0 else 'PARTIAL_PAYMENT'})
        b={'actor':aid,'source_ref':basis['id'],'settlements':rows,
           'not_actor_accessible_account_or_current_work_permission':True}
        return {'id':stable_id('recurrent_work_care_world_receipt',b),**b}
    except (KeyError,TypeError,ValueError,ArithmeticError):return None


def issue_world_recurrent_work_care(world,actor,experience,event_ref):
    out=[]
    for b in _recurrent_possible(actor,experience,event_ref):
        receipt=_world_recurrent_work_care_receipt(world,actor,b)
        if receipt:out.append({**b,'objective_settlements':receipt})
    return out


def qualified_recurrent_work_care_refs(world,actor):
    out=set()
    for f in actor.get('forms',{}).values():
        b=(f.get('historical_formation') or {}).get('work_care_basis') or {}
        if 'recurrent_work_care_courses' not in b:continue
        if (work_care_standing(actor,b) and _world_recurrent_work_care_receipt(world,actor,b)==b.get('objective_settlements')):
            out.add(b['id'])
    return sorted(out)


def possible_recurrent_work_care_concerns(actor,experience,event_ref,*,world=None):
    """Personal handles only; no objective body deltas or institution books."""
    out=[]
    bases=issue_world_recurrent_work_care(world,actor,experience,event_ref) if world is not None else []
    for b in bases:
        w,c=b['work'],b['care']
        out.append({'id':b['id'],'location':c['location'],'recipient_ref':c['target'],
                    'project_refs':[w['project_ref'],c['project_ref']],
                    'care_sign_ref':c['own_sign_ref'],'recipient_presence_ref':c['presence_ref'],
                    'prior_episode_refs':copy(b['prior_episode_refs']),
                    'courses':[{'work_episode_ref':p['work']['episode_ref'],
                                'care_episode_ref':p['care']['episode_ref'],
                                'work_clock':p['work']['clock'],'care_clock':p['care']['clock']}
                               for p in b['recurrent_work_care_courses']],
                    'not_compulsory_conflict_or_resolution':True})
    return out


def _world_receipt_shape(receipt,basis):
    if (not isinstance(receipt,dict) or receipt.get('actor')!=basis.get('actor')
            or receipt.get('source_ref')!=basis.get('id')
            or receipt.get('not_actor_accessible_account_or_current_work_permission') is not True
            or receipt.get('id')!=stable_id('recurrent_work_care_world_receipt',{k:v for k,v in receipt.items() if k!='id'})):return False
    rows=receipt.get('settlements')
    if not isinstance(rows,list) or len(rows)!=3:return False
    return all(isinstance(row,dict) and row.get('work_event_ref')==p['work']['event_ref']
               and row.get('care_event_ref')==p['care']['event_ref']
               and type(row.get('material_claim_ref')) is int and row['material_claim_ref']>0
               and row.get('settlement_kind') in ('PAID','UNPAID','PARTIAL_PAYMENT')
               and all(isinstance(row.get(k),str) and row[k] for k in
                       ('work_occurrence_digest','care_occurrence_digest','material_claim_digest'))
               for row,p in zip(rows,basis['recurrent_work_care_courses']))
