"""HA LXXIII controlled shared recruitment contrasts (not native compose)."""
from um_sorok_organism.constitution import _joint_qualified_recruitment
from um_sorok_organism.expectation_afterlife import practice_affect_scope_available
from copy import deepcopy


def exercise():
    checks=0
    def check(value, name):
        nonlocal checks
        if not value:raise RuntimeError(name)
        checks+=1
    forms={'cue':{'enables':[]},'practice':{'enables':['PLAY']},
           'a':{'enables':[]},'b':{'enables':[]},'rival':{'enables':['REST']},'veto':{'enables':[]}}
    scopes={'a':{'mediated_practice_scope':{'target_form_ref':'practice','project_ref':'p','operation':'PLAY','location':'home'}},
            'b':{'particular_practice_scope':{'practice_form_ref':'practice','project_ref':'p','operation':'PLAY','location':'home'}}}
    projects=[{'id':'p','means':['PLAY']}]
    base={'cue','rival'}
    def edge(a,b):return {'source':a,'target':b}
    def solve(positive=(),negative=(),seed=base,courses=projects,location='home',qualified=None,motif=None):
        def available(support):
            return {fid for fid,b in scopes.items() if practice_affect_scope_available(b,location,courses,support,forms)}
        def relations(reached,blocked):
            rows=[]
            if motif and motif[0] in reached|blocked:
                rows.append({'target_form':motif[1],'source_form_refs':[motif[0]],'motif_ref':'m','suppressed_source_refs':[]})
            return {'recruitment_candidates':rows}
        return _joint_qualified_recruitment(seed,set(forms) if qualified is None else qualified,
                                            positive,negative,relations,scopes,available)
    before=deepcopy((forms,scopes,projects,base))
    link=[edge('cue','practice')]
    r=solve(link)
    check(r[0]=={'cue','practice','rival','a','b'},'both source families share indirect practice support')
    check(r[5]==set(),'both available')
    check(solve(link,courses=[])[0]=={'cue','practice','rival'},'fixed psyche changed world/course support')
    check(solve(link,courses=[])[5]=={'a','b'},'dependency loss is dormant')
    check(solve()[0]==base,'fixed world changed history link')
    check(solve(link,location='away')[5]=={'a','b'},'scope location')
    check(solve(link,courses=[{'id':'p','means':['REST']}])[5]=={'a','b'},'scope operation')
    check(solve(link,courses=projects*2)[5]=={'a','b'},'ambiguous project')
    check(solve(link,qualified=set(forms)-{'b'})[0]=={'cue','practice','rival','a'},'historical standing independent')
    check(solve(link,qualified=set(forms)-{'practice'})[5]=={'a','b'},'missing target standing')
    r=solve(motif=('cue','practice'))
    check(r[0]=={'cue','practice','rival','a','b'},'motif-mediated independent support')
    check('practice' in r[1] and 'practice' not in r[4],'motif provenance separate')
    check(solve([edge('a','practice')],seed=base|{'a'})[0]==base,'no link self-bootstrap')
    check(solve(seed=base|{'a'},motif=('a','practice'))[0]==base,'no motif self-bootstrap')
    r=solve(link,[edge('veto','practice'),edge('a','rival')],seed=base|{'veto'})
    check(r[0]=={'cue','rival','veto'},'lost prerequisite releases downstream veto')
    check(r[2]=={'practice'} and r[5]=={'a','b'},'actual inhibition distinct from unavailability')
    check(not r[6],'self-consistent local cut')
    r=solve(link,[edge('a','practice')])
    check(r[6],'oscillation explicit')
    check('a' not in r[0] and 'practice' not in r[0],'conservative cut does not invent resolution')
    for fid,b in scopes.items():
        check(practice_affect_scope_available(b,'home',projects,{'practice'},forms),'exact scope '+fid)
        check(not practice_affect_scope_available(b,'home',projects,set(),forms),'target missing '+fid)
        check(not practice_affect_scope_available(b,'home',projects,{'practice'},{**forms,'practice':{'enables':[]}}),'target means missing '+fid)
        key=next(iter(b));check(not practice_affect_scope_available({key:None},'home',projects,{'practice'},forms),'malformed '+fid)
    check(not practice_affect_scope_available({**scopes['a'],**scopes['b']},'home',projects,{'practice'},forms),'ambiguous combined identity')
    check(solve(link)[0]=={'cue','practice','rival','a','b'},'restore independent history and world')
    check((forms,scopes,projects,base)==before,'nonmutation')
    return checks


def test_shared_practice_dependencies():
    if exercise()!=30:raise RuntimeError('missing court check')


if __name__=='__main__':
    print('HA LXXIII shared dependency: %d explicit checks PASS' % exercise())
