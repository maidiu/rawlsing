"""Independently observed institutional continuation tests prior scientific rivals.

Use actual succession.revise and the existing comparison kernel. The earlier
finite calibration and modeled bearer profiles are conserved only under an
explicit hypothetical continuity warrant, never real respondent transport.
"""
from dataclasses import dataclass, replace
from mastra.families import Held
from C57_SUCCESSOR_COURSE import _revision
from C41_PRACTICE_CHANGE import (Menu, ParticipantOffer, IndependentAnswer,
    compare_rivals, read_learned)


@dataclass(frozen=True)
class ObservedSuccession:
    before: object
    after: object
    change: object
    joined_scope: tuple
    record: object
    excluded: tuple


def _material(before,after,change,revision):
    return ObservedSuccession(before,after,change,revision.inquiry.fields[0].scope,
                              revision.inquiry.records[0],revision.excluded)


def prepare_observed(field,record,before,after,change,*,admitted):
    """Owner-derived joined scope; not a new observation or automatic admission."""
    r=_revision(field,record,before,after,change,admitted,observed=True)
    return _material(before,after,change,r)


def _resolve(field,record,material,admitted):
    if type(material) is not ObservedSuccession or material not in admitted:
        raise Held('independent observed succession admission required')
    r=_revision(field,record,material.before,material.after,material.change,admitted,observed=True)
    if _material(material.before,material.after,material.change,r)!=material:
        raise Held('changed independently observed succession')
    return r.inquiry.fields[0]


@dataclass(frozen=True)
class PreparedHistoricalRevision:
    original: Menu
    original_answers: tuple
    material: ObservedSuccession
    extra: object
    continuity: str
    menu: Menu
    answers: tuple


def _derive(field,menu,material,extra,prior_answers,continuity,admitted):
    from mastra.participation import Correspondence
    if (type(menu) is not Menu or menu not in admitted or not continuity
            or type(extra) is not Correspondence or extra not in admitted):
        raise Held('independently admitted historical profile continuity required')
    a,b=menu.premise.arms
    joined=_resolve(field,b.record,material,admitted)
    base=b.model
    if (extra.scope!=joined.scope or extra.basis!=base.basis or not extra.source
            or not extra.links or len({k for k,_,_ in extra.axes})!=len(extra.axes)
            or {k for k,_,_ in extra.axes}!={k for l in extra.links for k in l.profile.axes}
            or any(l.activity not in joined.rules
                  or not b.record.through<joined.rules[l.activity].at<=material.record.through
                  for l in extra.links)):
        raise Held('unbound intervening practice correspondence')
    # Preserve every original base constraint, adding independently admitted
    # links at the newly observed cut, without changing prior rival profiles.
    axes={k:(ref,reading) for k,ref,reading in base.axes}
    for k,ref,reading in extra.axes:
        if k in axes and axes[k]!=(ref,reading): raise Held('changed historical interpretation')
        axes[k]=(ref,reading)
    combined=replace(base,scope=joined.scope,axes=tuple((k,*v) for k,v in axes.items()),
                     links=base.links+extra.links)
    after=replace(b,record=material.record,model=combined)
    premise=replace(menu.premise,arms=(a,after))
    candidates=tuple(replace(c,model=replace(c.model,scope=joined.scope)) for c in menu.candidates[1])
    new=replace(menu,premise=premise,candidates=(menu.candidates[0],candidates))
    answers=[]
    for ans in prior_answers:
        if (type(ans) is not IndependentAnswer or ans not in admitted or ans.offer not in admitted
                or ans.premise!=menu.premise):
            raise Held('unadmitted predecessor record answer')
        o=ans.offer
        if type(o) is ParticipantOffer and o.arm==1 and o.through is None:
            o=replace(o,through=b.record.through)
        answers.append(replace(ans,premise=premise,offer=o))
    return PreparedHistoricalRevision(menu,tuple(prior_answers),material,extra,continuity,new,tuple(answers)),joined


def prepare_historical_revision(field,menu,material,extra,*,admitted,prior_answers=(),continuity):
    """Return exact new objects for external admission, not a scientific finding."""
    return _derive(field,menu,material,extra,tuple(prior_answers),continuity,frozenset(admitted))[0]


@dataclass(frozen=True)
class HistoricalRevision:
    before: object
    after: object
    prepared: PreparedHistoricalRevision
    eliminated: tuple
    retained: tuple
    grade: str = 'HYPOTHETICAL_OBSERVED_SUCCESSOR_REVISION_NOT_CAUSAL_IDENTIFICATION'


def _read(studies,fields,prepared,admitted,read_original,limits):
    if type(prepared) is not PreparedHistoricalRevision or prepared not in admitted:
        raise Held('independent historical revision admission required')
    before=read_original()
    current,joined=_derive(fields[1],prepared.original,prepared.material,prepared.extra,
                           prepared.original_answers,prepared.continuity,admitted)
    if current!=prepared: raise Held('changed prepared historical revision')
    after=compare_rivals(studies,(fields[0],joined),prepared.menu,admitted=admitted,
                         answers=prepared.answers,**limits)
    # Revalidate the original read after the new joined inference; this also
    # preserves live learned-origin checks when that entry was used.
    original=read_original()
    def keys(r): return {(w.pair,w.identity,w.comparison.pattern) for w in r.alternatives}
    old,new=keys(before),keys(after)
    if keys(original)!=old or not new<=old:
        raise Held('historical successor expanded or changed predecessor scientific support')
    return HistoricalRevision(before,after,prepared,tuple(sorted(old-new,key=repr)),tuple(sorted(new,key=repr)))


def read_historical_revision(studies,fields,prepared,*,admitted,**limits):
    studies,fields,admitted=tuple(studies),tuple(fields),frozenset(admitted)
    return _read(studies,fields,prepared,admitted,lambda:compare_rivals(studies,fields,prepared.original,
                        admitted=admitted,answers=prepared.original_answers,**limits),limits)


def read_learned_historical_revision(sources,studies,fields,learned,prepared,*,admitted,**limits):
    sources,studies,fields,admitted=tuple(sources),tuple(studies),tuple(fields),frozenset(admitted)
    return _read(studies,fields,prepared,admitted,lambda:read_learned(sources,studies,fields,learned,
                        prepared.original,admitted=admitted,answers=prepared.original_answers,**limits)[0],limits)
