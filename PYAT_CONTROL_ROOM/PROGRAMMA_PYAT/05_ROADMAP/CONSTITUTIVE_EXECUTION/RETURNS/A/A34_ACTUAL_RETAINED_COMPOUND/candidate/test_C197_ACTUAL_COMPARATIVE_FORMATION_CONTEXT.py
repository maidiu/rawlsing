"""Actual C124/C181/C188/C170 comparative context path; authored, NOT_RUN here."""
import json
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C173_MATERIAL_HISTORY_CONTINUATION import Context,Frontier,prepare_frontier
from C197_COMPARATIVE_FORMATION_CONTEXT import ComparativeContext
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from C181_DISTRIBUTIVE_REPRODUCTION_FRONTIER import Inquiry as Distribution,read as distribution
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount,Equation
from C188_MATERIAL_TRAJECTORY_COMPARISON import Cell,Mapping,Rival,Inquiry
from C195_COMPARATIVE_MATERIAL_TRAJECTORIES import Side,Axis,RivalLink,Comparison,compare
from test_C124_FORWARD_RECIPIENT import material


def test_actual_comparative_context_enters_local_material_origination():
    h,a,_=material(resolved=True);family,pairs=replay(h,admitted=a)
    root=next(e for e in family.levels[0] if episode_id(e)==h.stages[0].parent_id)
    terminals=tuple(e for e,_ in pairs);times=('prior','continuation')
    cells=tuple(Cell(t,t,'attained',None,'exact modeled provision correspondence') for t in times)
    def meanings(es):
        return tuple(sorted({(canonical(e.attained),canonical(int('work-care' in e.attained))) for e in es}))
    maps=(Mapping('prior','provision',meanings((root,)),'generated correspondence'),
          Mapping('continuation','provision',meanings(terminals),'generated correspondence'))
    domains=(('reserve',(0,1)),('switch',(0,1)),('provision',(0,1)))
    accounts=tuple(StructuralAccount(name,domains,(Equation('provision',(var,),(((0,),0),((1,),1))),))
                   for name,var in (('persistent','reserve'),('switch-dependent','switch')))
    rivals=tuple(Rival(x,('reserve',),(('prior','provision','1'),),(('continuation','switch','0'),),maps,'generated rival') for x in accounts)
    q=Inquiry(h,times,cells,rivals,'generated local trajectory comparison')
    d=Distribution(h,'exact material formation census')
    a=(*a,*cells,*maps,*accounts,*rivals,q,d)
    groups=distribution(d,admitted=a)['groups']
    available=next(g for g in groups if any('work-care' in row['outcome'].attained for row in g['rows']))
    blocked=next(g for g in groups if all('work-care' not in row['outcome'].attained for row in g['rows']))
    def side(name,g):
        return Side(name,q,'exact independently nominated modeled formation group',
                    tuple(sorted(row['episode_id'] for row in g['rows'])))
    l,r=side('available formation',available),side('blocked formation',blocked)
    axes=tuple(Axis(t,t,t,m.meanings,m.meanings,'explicit comparison of local provision meaning') for t,m in zip(times,maps))
    link=RivalLink('persistent local mechanism contrast',0,0,'explicit rival nomination')
    c=Comparison(l,r,axes,'generated comparison of two particular formations',(link,))
    parent,field=next((e,f) for e,f in pairs if episode_id(e) in l.episode_ids and 'work-care' in e.attained)
    fabric=EvidenceFabric.empty()
    plan=Plan(fabric.snapshot_digest,episode_id(parent),field.scope,())
    ctx=ComparativeContext(episode_id(parent),field.scope,c,'left','independent comparative challenge')
    nominated=Context(episode_id(parent),'locally reconstruct after comparative challenge',structural=ctx)
    frontier=Frontier(h,(plan,),'Generate plural local material reconstructions',contexts=(nominated,))
    admitted=(*a,l,r,*axes,link,c,parent,plan,ctx,nominated,frontier)
    opportunities=prepare_frontier(fabric,frontier,admitted=admitted)['opportunities']
    request=next(o.request for o in opportunities if o.parent_id==episode_id(parent))
    prompt=json.loads(request.prompt)['structural_context']
    assert prompt['comparison_state']=='EXCLUSIVE_IN_SCOPED_PROJECTED_MODELS'
    assert prompt['local_profile']['projected']==['1','1']
    assert prompt['counterpart']=='blocked formation' and prompt['local_rivals']
    assert prompt['selected'] is None
