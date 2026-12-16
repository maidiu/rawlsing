"""Independently observed institutional continuation tests prior scientific rivals.

Use actual succession.revise and the existing comparison kernel. The earlier
finite calibration and modeled bearer profiles are conserved only under an
explicit hypothetical continuity warrant, never real respondent transport.
"""
from dataclasses import dataclass, replace
from mastra.families import Held
from C57_SUCCESSOR_COURSE import _revision
from C41_PRACTICE_CHANGE import (Menu, ParticipantOffer, IndependentAnswer,
    compare_rivals, read_learned, project_courses)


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


def _resolve_revision(field,record,material,admitted,predecessor=None):
    if type(material) is not ObservedSuccession or material not in admitted:
        raise Held('independent observed succession admission required')
    if predecessor is None:
        r=_revision(field,record,material.before,material.after,material.change,admitted,observed=True)
    else:
        # Later itinerary steps must use the actual owner-rebuilt preceding
        # inquiry, never the captured Field object from preparation. Its
        # semantic identity and exact admitted record must match the warrant.
        from mastra.succession import identity, revise
        if (material.before not in admitted or material.after not in admitted
                or predecessor.fields!=(field,) or predecessor.records!=(record,)
                or identity(predecessor)!=identity(material.before)
                or predecessor.budget!=material.before.budget
                or len(material.after.fields)!=1 or len(material.after.records)!=1
                or not material.after.records[0].decisions):
            raise Held('changed observed succession predecessor')
        r=revise(predecessor,material.after,material.change,admitted=admitted)
    if _material(material.before,material.after,material.change,r)!=material:
        raise Held('changed independently observed succession')
    return r


def _resolve(field,record,material,admitted):
    return _resolve_revision(field,record,material,admitted).inquiry.fields[0]


@dataclass(frozen=True)
class PreparedHistoricalRevision:
    original: Menu
    original_answers: tuple
    material: ObservedSuccession
    extra: object
    continuity: str
    menu: Menu
    answers: tuple


def _derive(field,menu,material,extra,prior_answers,continuity,admitted,*,predecessor=None):
    from mastra.participation import Correspondence
    if (type(menu) is not Menu or menu not in admitted or not continuity
            or type(extra) is not Correspondence or extra not in admitted):
        raise Held('independently admitted historical profile continuity required')
    a,b=menu.premise.arms
    owner=_resolve_revision(field,b.record,material,admitted,predecessor)
    joined=owner.inquiry.fields[0]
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
    return PreparedHistoricalRevision(menu,tuple(prior_answers),material,extra,continuity,new,tuple(answers)),owner.inquiry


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
    current,inquiry=_derive(fields[1],prepared.original,prepared.material,prepared.extra,
                           prepared.original_answers,prepared.continuity,admitted)
    if current!=prepared: raise Held('changed prepared historical revision')
    after=compare_rivals(studies,(fields[0],inquiry.fields[0]),prepared.menu,admitted=admitted,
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


@dataclass(frozen=True)
class HistoricalItinerary:
    steps: tuple[PreparedHistoricalRevision, ...]
    warrant: str


@dataclass(frozen=True)
class ItineraryReading:
    steps: tuple[HistoricalRevision, ...]
    current: object  # actual owner-rebuilt DatedInquiry; no automatic admission
    grade: str = 'HYPOTHETICAL_REPLAYED_INSTITUTIONAL_ITINERARY_NOT_CAUSAL_IDENTIFICATION'


def _itinerary(studies,fields,itinerary,admitted,read_origin,limits):
    if (type(itinerary) is not HistoricalItinerary or itinerary not in admitted
            or not itinerary.warrant or not itinerary.steps
            or any(type(p) is not PreparedHistoricalRevision or p not in admitted for p in itinerary.steps)):
        raise Held('independently admitted observed itinerary required')
    if len(fields)!=2: raise Held('unmatched original historical fields')
    def keys(r): return {(w.pair,w.identity,w.comparison.pattern) for w in r.alternatives}
    first=read_origin(itinerary.steps[0]); past=first; field=fields[1]
    prior=None; inquiry=None; results=[]
    for p in itinerary.steps:
        if prior is not None:
            if (p.original!=prior.menu or p.original_answers[:len(prior.answers)]!=prior.answers):
                raise Held('observed itinerary omitted or changed predecessor evidence')
            before=compare_rivals(studies,(fields[0],field),p.original,admitted=admitted,
                                  answers=p.original_answers,**limits)
            if not keys(before)<=keys(past): raise Held('intervening answer expanded predecessor support')
        else:
            before=first
        current,inquiry=_derive(field,p.original,p.material,p.extra,p.original_answers,
                                p.continuity,admitted,predecessor=inquiry)
        if current!=p: raise Held('changed prepared historical revision')
        field=inquiry.fields[0]
        after=compare_rivals(studies,(fields[0],field),p.menu,admitted=admitted,answers=p.answers,**limits)
        old,new=keys(before),keys(after)
        if not new<=old: raise Held('historical successor expanded predecessor scientific support')
        results.append(HistoricalRevision(before,after,p,tuple(sorted(old-new,key=repr)),tuple(sorted(new,key=repr))))
        prior,past=p,after
    if keys(read_origin(itinerary.steps[0]))!=keys(first): raise Held('changed itinerary originating support')
    return ItineraryReading(tuple(results),inquiry)


def read_historical_itinerary(studies,fields,itinerary,*,admitted,**limits):
    studies,fields,admitted=tuple(studies),tuple(fields),frozenset(admitted)
    return _itinerary(studies,fields,itinerary,admitted,lambda p:compare_rivals(studies,fields,p.original,
        admitted=admitted,answers=p.original_answers,**limits),limits)


def read_learned_historical_itinerary(sources,studies,fields,learned,itinerary,*,admitted,**limits):
    sources,studies,fields,admitted=tuple(sources),tuple(studies),tuple(fields),frozenset(admitted)
    return _itinerary(studies,fields,itinerary,admitted,lambda p:read_learned(sources,studies,fields,learned,p.original,
        admitted=admitted,answers=p.original_answers,**limits)[0],limits)


@dataclass(frozen=True)
class ItineraryCourseReading:
    history: ItineraryReading
    courses: object
    grade: str = 'HYPOTHETICAL_CONTINUATION_OF_REPLAYED_HISTORY__NO_WORLD_OR_ACTOR_ISSUANCE'

    @property
    def projection(self):
        """D24 compatibility: one result, not a second reader."""
        return self.courses


def project_itinerary_courses(studies,fields,itinerary,courses,*,admitted,answers=None,
                              sources=(),learned=None,**limits):
    """One exact itinerary/course reader, including the retained D24 entry.

    Conserve the whole historical signature set under unchanged evidence.
    Extra independently admitted answers are a separate historical refinement,
    never a side effect of asking about a future course.
    """
    from mastra.succession import identity
    from C41_PRACTICE_CHANGE import Continuation, ContinuationChoice, _course_members
    from C56_WORLD_MATERIAL import WorldMaterialInput, resolve_world_material, check_world_material
    studies,fields,admitted,courses,sources=(tuple(studies),tuple(fields),frozenset(admitted),
                                           tuple(courses),tuple(sources))
    if not courses or any(type(c) not in (Continuation,ContinuationChoice) for c in courses):
        raise Held('post-itinerary courses required')
    if learned is None:
        if sources: raise Held('learned itinerary sources require exact prepared origin')
        read=lambda:read_historical_itinerary(studies,fields,itinerary,admitted=admitted,**limits)
    else:
        read=lambda:read_learned_historical_itinerary(sources,studies,fields,learned,itinerary,
                                                      admitted=admitted,**limits)
    before=read(); last=before.steps[-1].prepared
    answers=last.answers if answers is None else tuple(answers)
    if answers[:len(last.answers)]!=last.answers:
        raise Held('itinerary course omitted or changed predecessor evidence')
    if any(c.premise!=last.menu.premise for c in courses):
        raise Held('unadmitted prospective continuation: itinerary course does not bind current historical premise')
    def keys(r): return {(w.pair,w.identity,w.comparison.pattern) for w in r.alternatives}
    field=before.current.fields[0]; record=last.menu.premise.arms[1].record
    baseline=before.steps[-1].after
    def expected(current,baseline):
        if answers==last.answers: return baseline
        refined=compare_rivals(studies,(fields[0],current),last.menu,admitted=admitted,
                               answers=answers,**limits)
        if not keys(refined)<=keys(baseline): raise Held('final answer expanded historical support')
        return refined
    exact=expected(field,baseline)
    # Material authority must survive the outer itinerary replay, not just
    # the nested prospective compiler. Retain the same configured frontier.
    checks=[]
    for material in dict.fromkeys(member.material for c in courses for _,member in _course_members(c)
                                   if type(member.material) is WorldMaterialInput):
        _,frontier=resolve_world_material(field,record,material,admitted)
        checks.append((material,frontier))
    result=project_courses(studies,(fields[0],field),last.menu,courses,
                           admitted=admitted,answers=answers,**limits)
    if (result.historical.menu!=last.menu or result.historical.answers!=answers
            or keys(result.historical)!=keys(exact)):
        raise Held('post-itinerary continuation changed historical support')
    after=read()
    if (identity(before.current)!=identity(after.current) or
            any(keys(a.after)!=keys(b.after) for a,b in zip(before.steps,after.steps))):
        raise Held('changed institutional itinerary during course inquiry')
    if keys(expected(after.current.fields[0],after.steps[-1].after))!=keys(exact):
        raise Held('changed final answer support during course inquiry')
    for material,frontier in checks:
        check_world_material(after.current.fields[0],record,material,admitted,frontier)
    return ItineraryCourseReading(before,result)


def read_learned_itinerary_courses(sources,studies,fields,learned,itinerary,courses,*,admitted,**limits):
    """D24 entry, implemented by the same C62 reader and exact carried answers."""
    return project_itinerary_courses(studies,fields,itinerary,courses,admitted=admitted,
                                     sources=sources,learned=learned,**limits)
