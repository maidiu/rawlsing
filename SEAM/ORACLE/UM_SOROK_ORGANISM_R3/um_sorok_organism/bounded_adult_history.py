"""H04: source-constrained *fictional* adult genesis using native forms/projects.

A whole supplied instrument conditions abduction, not objective life facts.
The caller's bounded practice alternatives delimit possible fictional histories;
no past event, institution, individual competence or other's consent is minted.
Model constructs particular interpretations and ends; native owners recruit them.
"""
from math import isfinite
from .types import copy, digest
from .organism import ACTIONS
from .mediated_efficacy import COMPONENTS, seed_fictional_adult_training
from .psychodynamics import validate_tendencies
from .development import validate_activity_priority, KINDS
from .practical_difference import validate_expected_difference
from .relational_metabolism import RELATIONS, link_ref

MODE = 'BOUNDED_FICTIONAL_BACKFILL'
GRADE = 'FICTIONAL_ABDUCTIVE_INITIALIZATION'


def require(ok, reason):
    if not ok:
        raise ValueError('ADULT_HISTORY_' + reason)


def text(x, limit=512):
    return type(x) is str and bool(x.strip()) and len(x) <= limit


def sequence(x, limit=64):
    require(type(x) is list and len(x) <= limit, 'INVALID_SEQUENCE')
    return x


def strings(x, limit=24):
    require(type(x) is list and len(x) <= limit and all(text(v) for v in x)
            and len(set(x)) == len(x), 'INVALID_IDENTITIES')
    return x


def tokens(x):
    return {v.casefold() for v in strings(x)}


def issued_practice_alternatives(historical, age_days):
    """Qualify typed *hypothesis* constraints, without converting them to events."""
    out = {}
    for alternative in historical['historically_supported_alternatives']:
        require(text(alternative.get('source_ref')), 'UNQUALIFIED_ALTERNATIVE_SOURCE')
        for row in sequence(alternative['material_practice_constraints']):
            require(type(row) is dict and set(row) == {'id','operation','location',
                'earliest_age_day','latest_age_day','max_participation_days','cue_terms'},
                'UNTYPED_MATERIAL_CONSTRAINT')
            ident = row['id']
            require(text(ident) and ident not in out and type(row['operation']) is str and row['operation'] in COMPONENTS
                    and text(row['location']), 'INVALID_MATERIAL_CONSTRAINT')
            start, end, cap = (row[k] for k in ('earliest_age_day','latest_age_day',
                                               'max_participation_days'))
            require(type(start) is int and type(end) is int and 0 <= start < end <= age_days
                    and type(cap) in (int,float) and isfinite(cap) and 0 < cap <= end-start,
                    'IMPOSSIBLE_CONSTRAINT_PERIOD')
            require(bool(tokens(row['cue_terms'])), 'NO_SITUATED_DISCRIMINANTS')
            out[ident] = {**copy(row), 'alternative_ref':alternative['candidate_id'],
                          'constraint_digest':digest(row), 'source_grade':alternative['evidence_quality']}
    require(bool(out), 'NO_BOUNDED_PRACTICE_ALTERNATIVES')
    return out


def install_historical_organization(actor, result, constraints, answers, source_grade):
    """Install exact bounded hypothetical periods and native operative organization.

    Called only inside the detached adult constructor, before ledger initialization.
    A failed proposal commits neither actor nor world nor source. No second call.
    """
    require(actor['role']=='adult', 'NOT_ADULT')
    require(not any(result.get(k) for k in ('forms','links','projects','relational_motifs',
                'fictional_practice_periods')), 'UNQUALIFIED_PARALLEL_INITIALIZATION')
    plan=result.get('historical_organization')
    require(type(plan) is dict and set(plan)=={'periods','formations','relations'}, 'MISSING_PLAN')
    periods={}; intervals=[]; used={}; proposals=[]
    for p in sequence(plan['periods']):
        require(type(p) is dict and set(p)=={'id','constraint_ref','start_age_day',
                  'end_age_day','participation_fraction','support_configuration'}, 'PERIOD_FIELDS')
        ident, ref=p['id'],p['constraint_ref']
        require(text(ident) and ident not in periods and type(ref) is str and ref in constraints,
                'UNISSUED_PERIOD_SOURCE')
        c=constraints[ref]; start,end,fraction=(p[k] for k in
                ('start_age_day','end_age_day','participation_fraction'))
        require(type(start) is int and type(end) is int and c['earliest_age_day'] <= start < end <= c['latest_age_day']
                and type(fraction) in (int,float) and isfinite(fraction) and 0 < fraction <= 1,
                'IMPOSSIBLE_PERIOD')
        dose=(end-start)*fraction
        used[ref]=used.get(ref,0)+dose
        require(used[ref] <= c['max_participation_days']+1e-9, 'CONSTRAINT_DOSE_EXCEEDED')
        intervals.append((start,end,fraction))
        periods[ident]={**copy(p),'constraint':c}
        proposals.append({'past_period_ref':ident,'operation':c['operation'],
            'location':c['location'],'duration_days':end-start,'participation_fraction':fraction,
            'support_configuration':p['support_configuration']})
    # Mutually overlapping hypothesized allocations cannot exceed whole time.
    cuts=sorted({v for a,b,_ in intervals for v in (a,b)})
    for t in cuts:
        require(sum(f for a,b,f in intervals if a<=t<b) <= 1+1e-9, 'OVERLAPPING_LIFE_TIME')
    require(len({p['constraint']['alternative_ref'] for p in periods.values()}) == 1,
            'MIXED_UNDERIDENTIFIED_ALTERNATIVES')
    rows=seed_fictional_adult_training(actor,proposals,source_grade=source_grade)
    for (ident,p), row in zip(periods.items(),rows):
        p['native_ref']=row['id']
        row['bounded_hypothetical_basis']={'constraint_ref':p['constraint_ref'],
                'constraint_digest':p['constraint']['constraint_digest'],
                'alternative_ref':p['constraint']['alternative_ref'],
                'start_age_day':p['start_age_day'],'end_age_day':p['end_age_day']}
        p['practice_digest']=digest(row)
    question_keys={str(q).casefold() for q in answers}
    forms=actor['forms']; projects=actor['projects']
    for entry in sequence(plan['formations']):
        require(type(entry) is dict and set(entry)=={'period_refs','form','project'}, 'FORMATION_FIELDS')
        refs=strings(entry['period_refs']); require(refs and set(refs)<=periods.keys(), 'UNISSUED_FORMATION_PERIOD')
        source=[periods[r] for r in refs]
        allowed_ops={p['constraint']['operation'] for p in source}
        allowed_places={p['constraint']['location'] for p in source}
        allowed_cues=set().union(*(tokens(p['constraint']['cue_terms']) for p in source))
        f=copy(entry['form']); require(type(f) is dict and set(f)<={
            'id','kind','content','object','cues','enables','scope','access','strength','body_min','tendencies','lifecycle'}, 'FORM_FIELDS')
        require(text(f.get('id')) and f['id'] not in forms and type(f.get('kind')) is str and f['kind'] in KINDS
                and text(f.get('content'),1024) and text(f.get('object'))
                and f.get('access','tacit') in ('tacit','articulated')
                and f.get('lifecycle','ACTIVE') in ('ACTIVE','DORMANT'), 'FORM_CONTENT')
        validate_tendencies(f)
        require(all(set(t)<={'action','polarity','cue_terms'} for t in f.get('tendencies',[])),
                'UNQUALIFIED_TENDENCY_FIELDS')
        scope=f.get('scope',{}); cues=tokens(f.get('cues',[]))
        require(cues and cues<=allowed_cues and not cues&question_keys
                and f['object'].casefold() not in question_keys, 'QUESTION_KEY_OR_UNISSUED_CUE')
        require(set(scope)<= {'locations'} and scope.get('locations')
                and set(scope['locations'])<=allowed_places, 'UNISSUED_SCOPE')
        means=set(strings(f.get('enables',[])))
        effects=means|{t['action'] for t in f.get('tendencies',[])}
        require(effects and effects<=allowed_ops and effects<=set(ACTIONS) and all(
            tokens(t.get('cue_terms',[]))<=allowed_cues-question_keys for t in f.get('tendencies',[])), 'UNISSUED_MEANS')
        basis={'actor':actor['id'],'practice_refs':[p['native_ref'] for p in source],
               'constraint_digests':[p['constraint']['constraint_digest'] for p in source],
               'practice_digests':[p['practice_digest'] for p in source],
               'hypothetical_not_lived_event':True, 'not_respondent_psyche':True}
        f.update({'actor':actor['id'],'grade':GRADE,'origin':['fictional_init:'+actor['id']],
                  'adult_historical_basis':copy(basis)})
        forms[f['id']]=f
        p=copy(entry['project'])
        if p is None:continue
        require(type(p) is dict and set(p)<= {'id','object','motive','means','priority','expected_difference'}, 'PROJECT_FIELDS')
        require(all(text(p.get(k)) for k in ('id','object','motive')) and
                not any(x['id']==p['id'] for x in projects) and p['object'].casefold() not in question_keys,
                'PROJECT_CONTENT')
        pm=set(strings(p.get('means',[]))); require(pm and pm<=means and f.get('lifecycle','ACTIVE')=='ACTIVE', 'PROJECT_MEANS')
        validate_activity_priority(p.get('priority',.4))
        expected=validate_expected_difference(p.get('expected_difference'))
        require(not expected or (all(expected.get(k) in (None,actor['id']) for k in
                ('affected_party_ref','beneficiary_ref')) and tokens(expected.get('sign_tags',[]))<=allowed_cues), 'UNISSUED_EXPECTATION')
        p.update({'expected_difference':expected,'status':'active','contextual_only':True,'cue_terms':[],
                  'origin':['fictional_init:'+actor['id']],'grade':GRADE,'adult_historical_basis':copy(basis)})
        projects.append(p)
        actor['activity_links'].append({'source':f['id'],'target':p['id'],'relation':'RECRUITS_ACTIVITY',
            'contexts':copy(scope['locations']),'origin':copy(f['origin']),'grade':GRADE})
    require(forms and projects, 'NO_OPERATIVE_FICTIONAL_PARENT_CONSTITUTION')
    for link in sequence(plan['relations']):
        require(type(link) is dict and set(link)=={'source','target','relation'} and
            link['source'] in forms and link['target'] in forms and link['source']!=link['target'] and
            link['relation'] in RELATIONS, 'UNISSUED_RELATION')
        # Both ends are qualified; their relation is a new fictional hypothesis.
        left,right=forms[link['source']],forms[link['target']]
        locations=sorted(set(left['scope']['locations']) & set(right['scope']['locations']))
        require(bool(locations), 'UNSUPPORTED_CROSS_CONTEXT_RELATION')
        edge={**copy(link),'contexts':locations,'origin':['fictional_init:'+actor['id']],'grade':GRADE}
        edge['id']=link_ref(edge)
        require(not any(link_ref(x)==edge['id'] for x in actor['links']), 'DUPLICATE_RELATION')
        actor['links'].append(edge)
    actor['fictional_practice_period_refs']=[row['id'] for row in rows]
    actor['fictional_backfill']={'mode':MODE,'grade':GRADE,'whole_supplied_instrument_conditioned':bool(answers),
          'source_answer_count':len(answers),'actual_prehistory_events':'NOT_RECONSTRUCTED',
          'empirical_correspondence':'NOT_ESTABLISHED','period_count':len(periods)}


def fictional_adult_practice_sources(owner):
    """Read the constructor's actual aggregate rows, not its biography text.

    The rows are fictional antecedents of this actor, not observed episodes,
    empirical skill measurements or warrants to use any present institution.
    No arbitrary form scope, questionnaire key or world roster is a source.
    """
    def get(k,default=None):
        return owner.get(k,default) if isinstance(owner,dict) else getattr(owner,k,default)
    aid=get('id') if isinstance(owner,dict) else get('actor')
    age=get('age_days')
    refs=get('fictional_practice_period_refs',[])
    exposures=get('practice_exposures',[])
    if (get('role')!='adult' or type(aid) is not str or type(age) is not int
            or type(refs) is not list or any(type(x) is not str for x in refs)
            or len(set(refs))!=len(refs) or type(exposures) is not list):return []
    out=[]
    for ref in refs:
        matches=[r for r in exposures if isinstance(r,dict) and r.get('id')==ref]
        if len(matches)!=1:continue
        r=matches[0];days=r.get('estimated_period_length_days');dose=r.get('modeled_participation_days')
        if (r.get('actor')!=aid or not ref.startswith('fictional_adult_practice_')
                or r.get('grade')!='SOURCEFREE_UNDERIDENTIFIED_ADULT_BACKFILL'
                or r.get('actual_individual_events')!='NOT_RECONSTRUCTED'
                or r.get('does_not_grant_permission_or_supporter_consent') is not True
                or r.get('does_not_force_self_knowledge') is not True
                or type(r.get('source_ref')) is not str
                or not r['source_ref'].startswith('FICTIONAL_HISTORICAL_ABDUCTION:')
                or r.get('operation') not in COMPONENTS or not text(r.get('location'))
                or type(days) is not int or not 0<days<=age
                or type(dose) not in (int,float) or not isfinite(dose) or not 0<dose<=days):
            continue
        if 'bounded_hypothetical_basis' in r:
            b=r['bounded_hypothetical_basis']
            if (type(b) is not dict or not all(text(b.get(k)) for k in
                    ('constraint_ref','constraint_digest','alternative_ref'))
                    or type(b.get('start_age_day')) is not int or type(b.get('end_age_day')) is not int
                    or not 0<=b['start_age_day']<b['end_age_day']<=age
                    or b['end_age_day']-b['start_age_day']!=days):continue
        out.append(r)
    return out


def adult_basis_available(constitution, basis):
    """No operative historical form after its actual native basis is severed."""
    if basis is None:return True
    aid=constitution.get('id') if isinstance(constitution,dict) else constitution.actor
    exposures=constitution.get('practice_exposures',[]) if isinstance(constitution,dict) else constitution.practice_exposures
    if type(basis) is not dict or basis.get('actor') != aid:return False
    refs=basis.get('practice_refs',[]);digests=basis.get('constraint_digests',[]);pd=basis.get('practice_digests',[])
    if any(type(x) is not list for x in (refs,digests,pd)):return False
    if not refs or not len(refs)==len(digests)==len(pd) or not all(type(x) is str for x in refs+digests+pd) or len(set(refs))!=len(refs):return False
    for ref, sha, row_digest in zip(refs,digests,pd):
        rows=[r for r in exposures if r.get('id')==ref and
              r.get('actor')==aid and digest(r)==row_digest and
              r.get('grade')=='SOURCEFREE_UNDERIDENTIFIED_ADULT_BACKFILL' and
              (r.get('bounded_hypothetical_basis') or {}).get('constraint_digest')==sha and
              r.get('modeled_participation_days',0)>0]
        if len(rows)!=1:return False
    return True
