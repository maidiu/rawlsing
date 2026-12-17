"""Actual C124/C181/C188 cross-formation contrast; authored, NOT_RUN here."""
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from C181_DISTRIBUTIVE_REPRODUCTION_FRONTIER import Inquiry as Distribution,read as distribution
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount,Equation
from C188_MATERIAL_TRAJECTORY_COMPARISON import Cell,Mapping,Rival,Inquiry
from C195_COMPARATIVE_MATERIAL_TRAJECTORIES import Side,Axis,RivalLink,Comparison,compare
from test_C124_FORWARD_RECIPIENT import material


def test_actual_joint_history_comparative_formation_scopes():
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
    out=compare(c,admitted=(*a,l,r,*axes,link,c))
    assert out['state']=='COMPLETE_SCOPED_PROJECTED_CONTRAST'
    assert out['left_projection']['scope']==out['right_projection']['scope']=='EXPLICIT_EPISODE_SUBSET'
    assert any(x['vector']==('1','1') and x['state']=='EXCLUSIVE_IN_SCOPED_PROJECTED_MODELS' for x in out['left_contrast'])
    assert any(x['vector']==('1','0') and x['state']=='SHARED_EXACT_PROJECTED_WITNESS' for x in out['left_contrast'])
    assert out['rival_contrasts'][0]['shared_profiles']
    assert out['selected'] is out['probability'] is out['actual_history'] is None
