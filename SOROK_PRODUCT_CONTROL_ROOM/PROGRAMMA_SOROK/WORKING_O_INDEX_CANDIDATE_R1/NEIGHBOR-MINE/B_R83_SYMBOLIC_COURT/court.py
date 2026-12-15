from copy import deepcopy as copy
from types import SimpleNamespace,ModuleType
import hashlib,json,sys
from pathlib import Path

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def stable_id(prefix,value):return prefix+':'+digest(value)

# Controlled upstream standing and graph projection ports; not native runtime.
pkg=ModuleType('fixture');pkg.__path__=[];sys.modules['fixture']=pkg
m=ModuleType('fixture.relational_metabolism');m.situated_relation_links=lambda links,location:links;m.quarantine_pairs=lambda links,location:{(q['source'],q['target']) for q in links if q.get('fixture_quarantined')};sys.modules[m.__name__]=m
m=ModuleType('fixture.historical_formation');m.reconstitutive_link_standing=lambda actor,edge:actor.get('fixture_ancestor_stands',True);sys.modules[m.__name__]=m
s=Path(__file__).with_name('reader.py').read_text()
for a,b,h0 in [('def symbolic_recognition_solicited(', '_POSITIVE_SYMBOLIC_EDGES=','b13fb270'),('_POSITIVE_SYMBOLIC_EDGES=','def freeze_symbolic_course_edges(','3ed7cc48'),('def freeze_symbolic_course_edges(','def _historical_symbolic_edge(','f37f565d'),('def _historical_symbolic_edge(',None,'e7cc8e1b')]:
    q=s[s.index(a):s.index(b) if b else None].strip();h=2166136261
    for c in q.encode():h=((h^c)*16777619)&0xffffffff
    if f'{h:08x}'!=h0:raise RuntimeError((a,hex(h),h0))
ns={'__name__':'fixture.reader','__package__':'fixture','digest':digest,'stable_id':stable_id,'copy':copy};exec(compile(s,'reader.py','exec'),ns)
solicit=ns['symbolic_recognition_solicited'];freeze=ns['freeze_symbolic_course_edges'];stands=ns['_historical_symbolic_edge'];identity=ns['_symbolic_edge_identity']

def check(label,actual,expected):
    if actual!=expected:raise RuntimeError((label,actual,expected))
    print(label,repr(actual))
words='you have a right to rest'
form={'id':'m','content':'rest without shame','historical_formation':{'symbolic_recognition_basis':{'words_digest':digest(words),'source_actor':'Jake'},'source_form_refs':['t']}}
forms={'m':form,'t':{'id':'t','content':'rest'}}
def cue(source='Jake',text=words,**kw):
    return {'kind':'performed_speak','utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE','lexical_comprehension':'SOURCEFREE_CAPACITY_ELIGIBLE','utterance_text_hash':digest(text),'spoken_text':text,'source_actor':source,**kw}
def hear(*cues):return solicit(form,SimpleNamespace(cues=cues))
check('same words original speaker',hear(cue()),True)
check('same words different speaker',hear(cue('Sam')),True)
check('paraphrase original speaker',hear(cue(text='you deserve a break')),False)
q=cue();q['lexical_comprehension']='NOT_ESTABLISHED';check('ineligible lexical receipt',hear(q),False)
q=cue(text='work harder');q['utterance_text_hash']=digest(words);check('forged hash',hear(q),False)
check('no speech receipt',hear(),False)
edge={'id':'edge','source':'m','target':'t','relation':'SUPPORTS','contexts':['home'],'origin':['origin'],'historically_reconstitutive_edge':True,'evidence':{'witness':'original'}}
active={'recruited':[forms['m'],forms['t']]}
def witness(e=edge,active=active,site='home'):
    c=SimpleNamespace(forms=forms,links=[e],actor='A',clock=10)
    return freeze(c,active,site)
row=witness()[0]
check('positive original edge frozen',row['edge_digest']==digest(identity(edge)),True)
check('different site not frozen',witness(site='shop'),[])
check('negative edge not frozen',witness({**edge,'relation':'INHIBITS'}),[])
check('quarantined edge not frozen',witness({**edge,'fixture_quarantined':True}),[])
check('mediator alone not frozen',witness(active={'recruited':[form]}),[])
check('revision already present not frozen',witness({**edge,'relational_history':[{'relation':'SUPPORTS','contexts':['home'],'event':'later'}]}),[])
paths=[{'event':'origin'},{'event':'prior'},{'event':'exercise'},{'event':'later'}]
def historical(e=edge,ps=paths,ancestor=True):
    owner={'links':[e],'evidence_paths':ps,'fixture_ancestor_stands':ancestor};before=copy(owner)
    out=stands(owner,row,2)
    if owner!=before:raise RuntimeError('mutated owner')
    return out
check('original historical edge stands',historical(),True)
rev={**edge,'relation':'INHIBITS','relational_history':[{'event':'later','relation':'SUPPORTS','contexts':['home']}]}
check('later inversion does not erase earlier exercise',historical(rev),True)
check('earlier inversion outside initial route',historical({**rev,'relational_history':[{'event':'prior','relation':'SUPPORTS','contexts':['home']}]}),False)
check('missing revision source refused',historical({**rev,'relational_history':[{'event':'missing','relation':'SUPPORTS','contexts':['home']}]}),False)
check('later local revaluation preserves original',historical({**edge,'contextual_revaluations':[{'event_ref':'later'}]}),True)
check('earlier local revaluation refused',historical({**edge,'contextual_revaluations':[{'event_ref':'prior'}]}),False)
check('historical source cut refused',historical(ancestor=False),False)
check('duplicate event identity refused',historical(ps=paths+[{'event':'prior'}]),False)
# At the exact choice index the revision is not considered earlier. Native
# chronology must distinguish pre-world composition from after-choice revision.
check('same event revision reconstructed as post-choice',historical({**rev,'relational_history':[{'event':'exercise','relation':'SUPPORTS','contexts':['home']}]}),True)
