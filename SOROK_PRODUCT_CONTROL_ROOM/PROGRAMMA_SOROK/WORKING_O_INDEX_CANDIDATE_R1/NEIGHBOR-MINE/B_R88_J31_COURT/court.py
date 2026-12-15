from copy import deepcopy as copy
from pathlib import Path
from types import SimpleNamespace

GRADE='controlled source excerpt';RELATIONS={'SUPPORTS','INTERPRETS_THROUGH','QUARANTINES_FROM'}
def _tokens(access):return {str(v).lower() for c in access.cues for v in c.get('tags',[])+[c.get('kind','')]}
def validate_motif(m,forms):
    if not set(m['source_forms'])<=forms.keys():raise RuntimeError('fixture invalid form')
def situated_relation_links(links,site):return links
def quarantine_pairs(links,site):return {(l['source'],l['target']) for l in links if l['relation']=='QUARANTINES_FROM'}
def link_ref(l):return l['id']
s=Path(__file__).with_name('reader.py').read_text();idx=s.index('def derive_relational_metabolism(')
for q,n,h0 in [(s[:idx].strip(),385,0x1aa89873),(s[idx:].strip(),8087,0x2ab00a30)]:
    h=2166136261
    for c in q:h=((h^ord(c))*16777619)&0xffffffff
    if (len(q),h)!=(n,h0):raise RuntimeError((len(q),hex(h)))
exec(compile(s,'reader.py','exec'))
forms={k:{'id':k,'origin':['origin'],'enables':([op] if op else [])} for k,op in [('care','CARE'),('petition','SIGN_FOOD_PETITION'),('feed','FEED')]}
base={'id':'m','status':'ACTIVE','source_forms':['care','petition'],'effects':[{'kind':'RELATION_MEDIATION','source':'care','target':'petition','mediated_action':'SIGN_FOOD_PETITION','relation':'INTERPRETS_THROUGH','polarity':'APPROACH'}],'locations':['home'],'cue_terms':['petition'],'witnessed_source_actor_ref':'B','origin':['origin']}
relocated={**copy(base),'source_forms':['care','feed'],'effects':[{**base['effects'][0],'target':'feed','mediated_action':'FEED'}],'locations':['workshop'],'witnessed_source_actor_ref':None}

def cue(kind,source=None,tags=()):return {'kind':kind,'source_actor':source,'tags':list(tags)}
def run(m,cues,site='home',active=None,blocked=(),links=()):
    c=SimpleNamespace(forms=copy(forms),links=copy(list(links)),relational_motifs=[copy(m)])
    a=SimpleNamespace(location=site,cues=list(cues));before=copy(vars(c))
    out=derive_relational_metabolism(c,a,set(m['source_forms']) if active is None else active,blocked)
    if vars(c)!=before:raise RuntimeError('mutated constitution')
    return out

def acts(m,cues,**kw):return [q['action'] for q in run(m,cues,**kw)['action_currents']]
def check(label,x,y):
    if x!=y:raise RuntimeError((label,x,y))
    print(label,repr(x))

signed=cue('performed_speak','B',['petition']);feed=cue('performed_feed','C',['feed']);public=cue('public_notice_visible',None,['petition'])
check('qualified local original',acts(base,[signed]),['SIGN_FOOD_PETITION'])
check('presence alone is not witness',acts(base,[cue('coactor_present','B',['petition'])]),[])
check('wrong Other does not meet witness',acts(base,[cue('performed_speak','C',['petition'])]),[])
check('separate cue term and unrelated same-Other sign can jointly solicit',acts(base,[public,cue('performed_work','B')]),['SIGN_FOOD_PETITION'])
check('source inhibited target direct still mediates',acts(base,[signed],active={'petition'},blocked={'care'}),['SIGN_FOOD_PETITION'])
check('target inhibited not resurrected',acts(base,[signed],active={'care'},blocked={'petition'}),[])
check('both inhibited no current',acts(base,[signed],active=set(),blocked={'care','petition'}),[])
check('dormant source absent not reached',acts(base,[signed],active={'petition'}),[])
check('dormant motif not operative',acts({**base,'status':'DORMANT'},[signed]),[])
check('old site no current after relocation',acts(relocated,[signed]),[])
check('new site actual local feed alone no current if old cue retained',acts(relocated,[feed],site='workshop'),[])
check('new site old petition cue solicits feed even from new Other',acts(relocated,[cue('performed_speak','C',['petition'])],site='workshop'),['FEED'])
check('new site local feed works when cue terms refunction in controlled contrast',acts({**relocated,'cue_terms':['feed']},[feed],site='workshop'),['FEED'])
check('revised cue no longer recruited by old petition alone',acts({**relocated,'cue_terms':['feed']},[signed],site='workshop'),[])
check('context not enough without target active',acts({**relocated,'cue_terms':['feed']},[feed],site='workshop',active={'care'},blocked={'feed'}),[])
check('readset only on eligible current',run(relocated,[feed],site='workshop')['readset'],[])
check('readset records motif on operative old cue',run(relocated,[signed],site='workshop')['readset'],['m'])
