# HB LXVII exact signature/budget/offer reader excerpts, controlled source ports.
import hashlib
import json
from copy import deepcopy as copy


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def _exercise_ingredient_signature(use,ingredient):
    # Do not create diversity merely from event/sign IDs, order or clock.
    # Different actual course or received source/feature may matter; the
    # semantic constructor can still produce equal meanings or nonformation.
    signs=sorted({digest({'kind':s.get('kind'),'source_actor':s.get('source_actor'),
                          'tags':sorted({t.casefold() for t in s.get('tags',[]) if isinstance(t,str)})})
                  for s in ingredient['exercise_received_signs']})
    return (use.get('project_ref'),use.get('operation'),tuple(signs))


def _bounded_formation_ingredient_offers(local,cross,variants):
    """Keep legacy prefix and cross-site opportunity, then a bounded contrast.

    This is an offer budget, not a claim of psychological priority.
    """
    primary=(local[:6]+cross[:max(2,8-min(6,len(local)))])[:8] if cross else local[:8]
    if not variants:return primary
    reserve=min(2,len(variants))
    keep=primary[:8-reserve]
    if cross and not any('source_location' in q for q in keep):
        keep=keep[:-1]+[cross[0]] if keep else [cross[0]]
    out=keep+variants[:reserve]
    for q in primary:
        if len(out)>=8:break
        if q not in out:out.append(q)
    return out


def possible_exercised_formation_sources(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('status')!='PERFORMED'
            or not experience.get('participated') or not experience.get('own_practical_selection')):return []
    result=[];cross_result=[];variants=[]
    receiving=_receiving_exercise(actor,event_ref,experience['ref'])
    source_stands=historical_form_standing_reader(actor)
    for f in actor.get('forms',{}).values():
        if not f.get('historical_formation') or not source_stands(f):continue
        rows=_formation_ingredients(actor,f,experience['location'],experience['clock'],cross=receiving is not None,
            receiving_operation=receiving.get('actor_felt_attempt') if receiving else None)
        # Preserve the previous project offer eligibility. The new route
        # does not expose previously unoffered legacy project ancestry.
        legacy_project=bool(f['historical_formation'].get('new_undertaking_ref') or
                            f['historical_formation'].get('activity_refs'))
        seen={}
        for q in rows:
            if not legacy_project and q.get('use_kind')!='EXPLICIT_PROJECT_FREE_FORM_EXERCISE':continue
            loc=q['location'];key=(loc,q.get('use_kind'))
            ingredient=_exercise_ingredient_offer(actor,f,q)
            sig=_exercise_ingredient_signature(q,ingredient)
            previous=seen.setdefault(key,set())
            if sig in previous:continue
            alternate=bool(previous)
            previous.add(sig)
            offer={**({'actual_use_kind':q['use_kind']} if 'use_kind' in q else {}),'source_form_ref':f['id'],'prior_episode_ref':q['episode_ref'],
                'exercised_operation':q['operation'],'meaning_hypothesis':f['content'],
                'historical_ingredient':ingredient,
                'optional_historical_ingredient_not_current_permission_or_self_account':True}
            if loc!=experience['location']:
                offer.update(source_location=loc,receiving_location=experience['location'],
                             requires_independently_exercised_receiving_means=True)
            if alternate:
                if len(variants)<2:variants.append(offer)
            elif loc==experience['location']:result.append(offer)
            else:cross_result.append(offer)
    return _bounded_formation_ingredient_offers(result,cross_result,variants)


# Controlled ports isolate projection; no real native episode or settlement.
def _receiving_exercise(*args):
    return None

def historical_form_standing_reader(actor):
    return lambda f: f.get('stands',True)

def _formation_ingredients(actor,f,*args,**kwargs):
    return f['uses']

def _exercise_ingredient_offer(actor,f,q):
    return {'exercise_use_ref':q['id'],'exercise_received_signs':copy(q['signs'])}

def use(i,tag='care',source='Jake',operation='SPEAK'):
    return {'id':f'u{i}','episode_ref':f'e{i}','location':'home','use_kind':'EXPLICIT_PROJECT_FREE_FORM_EXERCISE','operation':operation,'project_ref':None,'signs':[{'ref':f's{i}','kind':'performed_speak','source_actor':source,'tags':[tag]}]}

def project(rows,status='PERFORMED',stands=True):
    actor={'id':'A','forms':{'p':{'id':'p','content':'acquired meaning','historical_formation':{'event':'origin'},'uses':rows,'stands':stands}}}
    exp={'actor':'A','status':status,'participated':True,'own_practical_selection':{'yes':True},'ref':'current','location':'home','clock':1000}
    before=copy(actor)
    result=possible_exercised_formation_sources(actor,exp,'now')
    if actor!=before:raise RuntimeError('mutated actor')
    return result

def check(label,value,expected):
    if value!=expected:raise RuntimeError((label,value,expected))
    print(label,repr(value))

one=project([use(0)])
check('1 vs 100 equivalent exercises',project([use(i) for i in range(100)])==one,True)
check('distinct received Other',len(project([use(0),use(1,source='Sam')])),2)
check('distinct received feature',len(project([use(0),use(1,tag='threat')])),2)
check('distinct operation',len(project([use(0),use(1,operation='REST')])),2)
check('repeat threat after care',project([use(0),use(1,tag='threat')]+[use(i,tag='threat') for i in range(2,100)])==project([use(0),use(1,tag='threat')]),True)
check('contradictory fourth signature not offered',[v['historical_ingredient']['exercise_use_ref'] for v in project([use(0),use(1,tag='threat'),use(2,tag='praise'),use(3,tag='refusal')])],['u0','u1','u2'])
check('blocked current',project([use(0)],status='BLOCKED'),[])
check('unqualified source',project([use(0)],stands=False),[])
