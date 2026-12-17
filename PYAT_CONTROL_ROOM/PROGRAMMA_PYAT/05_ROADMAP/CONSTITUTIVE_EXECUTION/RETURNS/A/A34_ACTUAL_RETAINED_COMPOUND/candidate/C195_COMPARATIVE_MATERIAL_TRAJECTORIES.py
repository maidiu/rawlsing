"""Cross-formation temporal contrasts over exact local C188/C191 inquiries.

No pooled histories, implied common ontology, frequency or causal transport.
Explicit many-to-one correspondence is a modeled comparison premise, not law.
"""
from dataclasses import dataclass
from C188_MATERIAL_TRAJECTORY_COMPARISON import Inquiry,_text,_require,_token,read
from C191_EVIDENCE_MATERIAL_TRAJECTORY_COMPARISON import Prepared,read as read_evidence


@dataclass(frozen=True)
class Side:
    name: str
    inquiry: Inquiry
    warrant: str
    episode_ids: tuple | None = None  # None: entire local material census
    evidence: Prepared | None = None


@dataclass(frozen=True)
class Axis:
    name: str
    left_cell: str
    right_cell: str
    left_meanings: tuple
    right_meanings: tuple
    warrant: str


@dataclass(frozen=True)
class RivalLink:
    name: str
    left: int  # index in the exact admitted left inquiry
    right: int
    warrant: str


@dataclass(frozen=True)
class Comparison:
    left: Side
    right: Side
    axes: tuple
    warrant: str
    rival_links: tuple = ()
    pair_budget: int = 100000


def _meanings(rows):
    _require(type(rows) is tuple and 1<=len(rows)<=256,'bounded semantic correspondence required')
    out={}
    for row in rows:
        _require(type(row) is tuple and len(row)==2,'invalid semantic correspondence')
        k,v=map(_token,row)
        _require(k not in out,'ambiguous local meaning')
        out[k]=v
    return out


def _axes(q,admitted):
    _require(type(q.axes) is tuple and 1<=len(q.axes)<=256,'bounded comparative axes required')
    local=tuple({c.name:i for i,c in enumerate(s.inquiry.cells)} for s in (q.left,q.right))
    seen=set();used=[set(),set()];tables=[]
    for a in q.axes:
        _require(type(a) is Axis and a in admitted and _text(a.name) and a.name not in seen and _text(a.warrant)
                 and a.left_cell in local[0] and a.right_cell in local[1]
                 and a.left_cell not in used[0] and a.right_cell not in used[1],
                 'unadmitted or ambiguous comparative axis')
        seen.add(a.name);used[0].add(a.left_cell);used[1].add(a.right_cell)
        tables.append(((local[0][a.left_cell],_meanings(a.left_meanings)),
                       (local[1][a.right_cell],_meanings(a.right_meanings))))
    return tuple(tuple(x[i] for x in tables) for i in (0,1)),tuple(tuple(n for n in m if n not in u) for m,u in zip(local,used))


def _links(q,admitted):
    _require(type(q.rival_links) is tuple and len(q.rival_links)<=8,'bounded rival correspondence required')
    names=set();used=[set(),set()]
    for l in q.rival_links:
        _require(type(l) is RivalLink and l in admitted and _text(l.name) and l.name not in names and _text(l.warrant)
                 and type(l.left) is int and 0<=l.left<len(q.left.inquiry.rivals) and l.left not in used[0]
                 and type(l.right) is int and 0<=l.right<len(q.right.inquiry.rivals) and l.right not in used[1],
                 'unadmitted or ambiguous rival correspondence')
        names.add(l.name);used[0].add(l.left);used[1].add(l.right)


def _side(side,fabric,admitted):
    if side.evidence is None:
        _require(fabric is None,'unbound evidence fabric')
        return read(side.inquiry,admitted=admitted),None
    _require(type(side.evidence) is Prepared and side.evidence in admitted and side.evidence.request.inquiry==side.inquiry,
             'unbound evidence-conditioned side')
    e=read_evidence(fabric,side.evidence,admitted=admitted)
    return e['comparison'],e['prepared']


def _project_side(side,report,axes):
    if report is None or 'profiles' not in report:
        return None
    profiles=dict(report['profiles']);census=tuple(e for e,_ in report['paths'])
    _require(len(profiles)==len(report['profiles'])==len(census)==len(set(census)) and set(census)==set(profiles),
             'changed material trajectory profile census')
    ids=census if side.episode_ids is None else side.episode_ids
    _require(set(ids)<=set(census),'unknown episode in comparative scope')
    exact={};partial={};audit=[]
    for e in ids:
        raw=profiles[e];v=tuple(table.get(raw[i]) for i,table in axes)
        bucket=partial if None in v else exact
        bucket.setdefault(v,[]).append(e)
        audit.append((e,raw,v))
    return dict(exact={k:tuple(v) for k,v in exact.items()},partial={k:tuple(v) for k,v in partial.items()},
                audit=tuple(audit),scope='ENTIRE_LOCAL_CENSUS' if side.episode_ids is None else 'EXPLICIT_EPISODE_SUBSET',
                episode_ids=ids)


def _possible(a,b):return all(y is None or x==y for x,y in zip(a,b))


def _contrast(a,b,budget):
    """Index complete vectors; charge only partial compatibility checks.

    An absence is decisive only if the other scoped census is fully known
    for that vector, including possible completion of sparse profiles.
    """
    used=0;required=0;rows=[]
    for v,ids in a['exact'].items():
        if v in b['exact']:
            rows.append(dict(vector=v,episodes=ids,state='SHARED_EXACT_PROJECTED_WITNESS',counterparts=b['exact'][v],possible_partial=None));continue
        required+=len(b['partial'])
        if len(b['partial'])>budget-used:
            rows.append(dict(vector=v,episodes=ids,state='UNSEARCHED_PARTIAL_COUNTERPART_BUDGET',counterparts=(),possible_partial=None));continue
        used+=len(b['partial'])
        possible=tuple(e for p,es in b['partial'].items() if _possible(v,p) for e in es)
        rows.append(dict(vector=v,episodes=ids,state='UNRESOLVED_PARTIAL_COUNTERPART' if possible else 'EXCLUSIVE_IN_SCOPED_PROJECTED_MODELS',
                         counterparts=(),possible_partial=possible))
    return tuple(rows),used,required


def _rival_rows(report,side,link,index,profile):
    r=report['rivals'][index];rows={x['episode']:x for x in r['paths']}
    _require(len(rows)==len(r['paths']) and set(rows)=={e for e,_ in report['paths']},'changed rival path census')
    return dict(side=side.name,local_rival=r['rival'],complete=r['explanation'].complete,
                paths=tuple((e,rows[e]['state'],rows[e]['matching_vectors']) for e in profile))


def compare(q,*,admitted,left_fabric=None,right_fabric=None):
    _require(type(admitted) is tuple and type(q) is Comparison and q in admitted and _text(q.warrant)
             and type(q.pair_budget) is int and 1<=q.pair_budget<=2000000,'unadmitted bounded comparative trajectory inquiry')
    for s in (q.left,q.right):
        _require(type(s) is Side and s in admitted and _text(s.name) and _text(s.warrant)
                 and type(s.inquiry) is Inquiry and s.inquiry in admitted
                 and (s.episode_ids is None or type(s.episode_ids) is tuple and bool(s.episode_ids)
                      and all(_text(e) for e in s.episode_ids) and tuple(sorted(set(s.episode_ids)))==s.episode_ids),
                 'unadmitted or invalid local trajectory side')
    _require(q.left.name!=q.right.name,'distinct local side identities required')
    axes,unaligned=_axes(q,admitted);_links(q,admitted)
    l,le=_side(q.left,left_fabric,admitted);r,re=_side(q.right,right_fabric,admitted)
    lp=_project_side(q.left,l,axes[0]);rp=_project_side(q.right,r,axes[1])
    base=dict(comparison=q,left=l,right=r,left_evidence=le,right_evidence=re,left_projection=lp,right_projection=rp,
              left_unaligned=unaligned[0],right_unaligned=unaligned[1],selected=None,probability=None,actual_history=None,
              grade='EXPLICIT_CROSS_FORMATION_MODEL_PROJECTION_NOT_CAUSAL_TRANSPORT')
    if lp is None or rp is None:
        return dict(base,state='HELD_LOCAL_TRAJECTORY_COURT',left_contrast=(),right_contrast=(),rival_contrasts=(),pair_checks=0,pair_checks_required=None)
    lc,lu,lr=_contrast(lp,rp,q.pair_budget);rc,ru,rr=_contrast(rp,lp,q.pair_budget-lu)
    rivals=tuple(dict(link=link,shared_profiles=tuple(dict(vector=v,
                        left=_rival_rows(l,q.left,link,link.left,lp['exact'][v]),
                        right=_rival_rows(r,q.right,link,link.right,rp['exact'][v]))
                        for v in lp['exact'] if v in rp['exact'])) for link in q.rival_links)
    complete=not lp['partial'] and not rp['partial'] and lu+ru==lr+rr
    qualified=all(z['state']=='COMPLETE_BOUNDED_MATERIAL_TRAJECTORY_COMPARISON' for z in (l,r)) and all(
        e is None or e.state=='ASSERTED_EVIDENCE_BACKGROUND' for e in (le,re))
    return dict(base,state='COMPLETE_SCOPED_PROJECTED_CONTRAST' if complete else 'PARTIAL_SCOPED_PROJECTED_CONTRAST',
                local_rival_courts_complete=qualified,left_contrast=lc,right_contrast=rc,rival_contrasts=rivals,
                pair_checks=lu+ru,pair_checks_required=lr+rr)
