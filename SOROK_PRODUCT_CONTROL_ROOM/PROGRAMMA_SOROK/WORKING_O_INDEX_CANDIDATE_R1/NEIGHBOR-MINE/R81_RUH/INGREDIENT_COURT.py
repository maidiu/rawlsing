"""MINE-A R81 exact HB offer-reader extraction, controlled upstream rows."""
import json, hashlib
from copy import deepcopy

SOURCES = {
'_exercise_ingredient_signature': '''def _exercise_ingredient_signature(use,ingredient):
    # Do not create diversity merely from event/sign IDs, order or clock.
    # Different actual course or received source/feature may matter; the
    # semantic constructor can still produce equal meanings or nonformation.
    signs=sorted({digest({'kind':s.get('kind'),'source_actor':s.get('source_actor'),
                          'tags':sorted({t.casefold() for t in s.get('tags',[]) if isinstance(t,str)})})
                  for s in ingredient['exercise_received_signs']})
    meaning=ingredient.get('semantic_substance_at_exercise')
    return (use.get('project_ref'),use.get('operation'),tuple(signs),
            digest(meaning) if meaning is not None else None)
''',
'_bounded_formation_ingredient_offers': '''def _bounded_formation_ingredient_offers(local,cross,variants):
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
''',
'possible_exercised_formation_sources': '''def possible_exercised_formation_sources(actor,experience,event_ref):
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
                'exercised_operation':q['operation'],
                'meaning_hypothesis':(ingredient.get('semantic_substance_at_exercise') or {}).get('content',f['content']),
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
'''
}
EXPECTED={'_exercise_ingredient_signature':(726,0xd6588218),'_bounded_formation_ingredient_offers':(662,0x9292dcf2),'possible_exercised_formation_sources':(2511,0xcb639222)}
def require(v,msg):
    if not v:raise ValueError(msg)
def fnv(s):
    h=2166136261
    for c in s:h=((h^ord(c))*16777619)&0xffffffff
    return h
for name,s in SOURCES.items():
    require((len(s),fnv(s))==EXPECTED[name],name+' source mismatch')
    exec(compile(s,'HB:'+name,'exec'),globals())
# Stub upstream qualified ports only; digest is canonical synthetic identity,
# not claimed native utility execution. No actor world or receipt fabricated as evidence.
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def _receiving_exercise(*args):return None
def historical_form_standing_reader(actor):return lambda f:True
def _formation_ingredients(actor,f,*args,**kwargs):return f['controlled_rows']
def _exercise_ingredient_offer(actor,f,q):return deepcopy(q['ingredient'])
def row(ref,meaning=None,feature='care',source='other'):
    i={'exercise_received_signs':[{'kind':'address','source_actor':source,'tags':[feature]}]}
    if meaning is None:i['semantic_substance_at_exercise_status']='UNRECORDED_LEGACY_USE'
    else:i['semantic_substance_at_exercise']={'content':meaning,'kind':'MEDIATOR','not_a_conscious_self_account':True}
    return {'location':'home','use_kind':'EXPLICIT_PROJECT_FREE_FORM_EXERCISE','operation':'SING','project_ref':None,'episode_ref':ref,'ingredient':i}
def offers(rows,content='present content'):
    actor={'id':'a','forms':{'f':{'id':'f','historical_formation':{'activity_refs':[]},'content':content,'controlled_rows':rows}}}
    experience={'actor':'a','status':'PERFORMED','participated':True,'own_practical_selection':True,'location':'home','clock':10,'ref':'ex'}
    before=deepcopy((actor,experience));o=possible_exercised_formation_sources(actor,experience,'ev')
    require(before==(actor,experience),'nonmutation');return o
def refs(o):return [q['prior_episode_ref'] for q in o]
base=row('recorded','care as shared rest');legacy=row('legacy');threat=row('threat','care as shared rest','threat');newmeaning=row('newmeaning','song as self-expression')
results={}
results['same_known_dedup']=refs(offers([base,row('same','care as shared rest')]))
require(results['same_known_dedup']==['recorded'],'known equivalent')
results['coverage_only_variant']=refs(offers([base,legacy]))
require(results['coverage_only_variant']==['recorded','legacy'],'coverage distinction')
results['with_coverage_slot']=refs(offers([base,legacy,threat,newmeaning]))
results['without_coverage_slot']=refs(offers([base,row('legacy','care as shared rest'),threat,newmeaning]))
require(results['with_coverage_slot']==['recorded','legacy','threat'],'coverage displacement')
require(results['without_coverage_slot']==['recorded','threat','newmeaning'],'known comparator')
results['same_source_different_other']=refs(offers([base,row('other2','care as shared rest',source='other2')]))
require(results['same_source_different_other']==['recorded','other2'],'Other distinction')
old=offers([base,legacy],'current A');new=offers([base,legacy],'current B')
results['present_content_change']=[[(q['prior_episode_ref'],q['meaning_hypothesis'],q['historical_ingredient'].get('semantic_substance_at_exercise_status','RECORDED')) for q in o] for o in (old,new)]
require(old[0]==new[0] and old[1]['meaning_hypothesis']!=new[1]['meaning_hypothesis'] and old[1]['historical_ingredient']==new[1]['historical_ingredient'],'legacy current hypothesis only')
print(json.dumps({'scope':'exact three HB extracted functions, controlled qualified ports; no native life','source_checks':{n:[len(s),format(fnv(s),'08x'),hashlib.sha256(s.encode()).hexdigest()] for n,s in SOURCES.items()},'results':results},sort_keys=True))
