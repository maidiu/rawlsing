"""Replay selected B90 joint policies without invoking adaptive search.

Reuse B84's independent answer-cover/attempt-right checker and B88's exact
shared-completion assessment. Bind the frozen grammar and declared comparison
pair in addition to the projected counts. This proves a modeled policy, not
optimality, actual measurement authority, or independent scientific validation.
"""
from dataclasses import fields,is_dataclass
from fractions import Fraction as F
from hashlib import sha256
from json import dumps
from B84_ATTEMPT_POLICY_REPLAY import Checker,Certificate,Hold,_extract
from B86_FROZEN_CONTEXT_LAWS import _frames
from B89_REFINEMENT_RIVALS import Grammar,compile
from B88_JOINT_CONTEXT_CONCLUSIONS import joint


def _material(v):
    if type(v) in (int,str) or v is None: return v
    if type(v) is F: return ['fraction',v.numerator,v.denominator]
    if type(v) is tuple: return ['tuple',*map(_material,v)]
    if is_dataclass(v) and not isinstance(v,type):
        return ['record',type(v).__module__,type(v).__name__,[[f.name,_material(getattr(v,f.name))] for f in fields(v)]]
    raise ValueError('unsupported frozen receipt material')


class JointChecker(Checker):
    def __init__(self,grammar,frames,left,right,axes,*,goal='DECISION',assessment_options=None,**options):
        if type(grammar) is not Grammar or compile(grammar.parent,grammar.refinements,scope_cap=grammar.scope_cap,rival_budget=grammar.rival_budget).get('grammar')!=grammar:
            raise ValueError('exact frozen rival grammar required')
        frames=_frames(frames); used=set(grammar.parent.frames)
        for r in grammar.refinements: used.update(r.revision_frames)
        if set(frames)&used: raise ValueError('separate validation pair required')
        if goal not in ('DECISION','UNIQUE'): raise ValueError('invalid joint goal')
        self.joint_options=dict(assessment_options or {})
        if set(self.joint_options)-{'signature_cap','allocation_cap','state_cap','pair_cap'} or any(type(v) is not int or v<1 for v in self.joint_options.values()):
            raise ValueError('invalid joint assessment caps')
        p=grammar.parent
        super().__init__(left,right,axes,grammar.contexts,p.exposure,p.outcome,dict(grammar.domains),p.exposed,p.positive,**options)
        self.grammar=grammar; self.joint_goal=goal
        material=('B91',self.digest,frames,goal,_material(grammar),tuple(sorted(self.joint_options.items())))
        self.digest=sha256(dumps(material,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

    def leaf(self,frames):
        ds=[]
        for f in frames:
            d={}
            for (r,_),n in f.items(): d[r]=d.get(r,0)+n
            ds.append(d)
        g=self.grammar
        q=joint(ds[0].items(),ds[1].items(),self.roles,g.contexts,self.exposure,self.outcome,self.d,self.exposed,self.positive,g.scopes,g.rivals,
                left_n=self.n[0],right_n=self.n[1],scope_cap=g.scope_cap,rival_cap=g.rival_budget,**self.joint_options)
        if q['status']!='ASSESSED': raise Hold(q.get('reason','JOINT_ASSESSMENT_HELD'))
        labels=tuple((r.name,s) for r,s,_,_ in q['classification'])
        if not all(s in ('NECESSARY','IMPOSSIBLE') for _,s in labels): raise ValueError('joint leaf not settled')
        if self.joint_goal=='UNIQUE' and sum(s=='NECESSARY' for _,s in labels)!=1: raise ValueError('joint leaf not unique')
        return labels


def certify(policy_result,*args,**options):
    c=JointChecker(*args,**options)
    try:
        proof=_extract(policy_result['root'],c.depth); a,b=c.walk(c.frames,proof,c.depth,c.cash)
        if (a,b)!=(policy_result['root']['best_cost'],policy_result['root']['worst_cost']): raise ValueError('claimed costs do not replay')
    except Hold as e: return dict(status='HELD',reason=str(e))
    return dict(status='CERTIFIED',certificate=Certificate(c.digest,proof,a,b,c.nodes,c.answers),grade='SELECTED_JOINT_POLICY_REPLAY_NOT_OPTIMALITY_OR_SOURCE_AUTHORITY')


def verify(certificate,*args,**options):
    try:
        c=JointChecker(*args,**options)
        if (type(certificate) is not Certificate or certificate.digest!=c.digest
            or type(certificate.best_cost) is not F or type(certificate.worst_cost) is not F
            or type(certificate.nodes) is not int or type(certificate.answers) is not int): return False
        a,b=c.walk(c.frames,certificate.proof,c.depth,c.cash)
        return (a,b,c.nodes,c.answers)==(certificate.best_cost,certificate.worst_cost,certificate.nodes,certificate.answers)
    except (Hold,ValueError,KeyError,TypeError,IndexError,AttributeError,OverflowError): return False
