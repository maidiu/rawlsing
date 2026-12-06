"""Actor-owned witnessed relational hypotheses becoming conditional conduct.

B19: qualify an optional semantic reconstitution through an actual third-party
act, a personally acquired hypothesis, and prior independently exercised means.
No new psyche, relationship score, consent inference or objective model of the
Other's mind. Retain the receipt on the native other-model and form owners.
"""
from .types import copy, digest, stable_id, GRADE


def witnessed_receipts(actor, experience):
    aid=actor.get('id')
    if (experience.get('actor')!=aid or type(experience.get('ref')) is not str or
            type(experience.get('clock')) is not int or type(experience.get('location')) is not str):return []
    out=[]
    for cue in experience.get('perceived_cues',[]):
        if type(cue) is not dict:continue
        source=cue.get('source_actor');target=cue.get('actor_accessible_target_ref')
        kind=cue.get('kind');ref=cue.get('id')
        if (kind not in ('performed_care','performed_feed','performed_impose') or
                cue.get('public_person_directed_act_not_private_intention') is not True or
                any(type(x) is not str or not x for x in (source,target,ref)) or
                len({aid,source,target})!=3):continue
        basis={'actor':aid,'experience_ref':experience['ref'],'clock':experience['clock'],
               'location':experience['location'],'source_actor_ref':source,
               'target_actor_ref':target,'witnessed_cue_ref':ref,'witnessed_kind':kind}
        out.append({'id':stable_id('actor_witnessed_relation',basis),**basis})
    return out


def _paths(owner, basis):
    rows=owner.get('evidence_paths',[]) if type(owner) is dict else owner.evidence_paths
    return [p for p in rows if p.get('event')==basis.get('event') and
            p.get('experience_ref')==basis.get('experience_ref') and
            basis.get('witnessed_cue_ref') in p.get('received_cue_refs',[]) and
            {k:v for k,v in basis.items() if k!='event'} in p.get('witnessed_third_party_receipts',[])]


def qualify_model(actor,experience,event_ref,candidate):
    rows=[r for r in witnessed_receipts(actor,experience)
          if r['id']==candidate.get('operative_model_ref') and
          r['source_actor_ref']==candidate.get('other_ref') and
          r['target_actor_ref']==candidate.get('about_relation_with_ref') and
          r['witnessed_cue_ref']==candidate.get('witnessed_cue_ref')]
    if len(rows)!=1:raise ValueError('TRIADIC_MODEL_UNISSUED_WITNESS')
    b={**rows[0],'event':event_ref}
    if len(_paths(actor,b))!=1:raise ValueError('TRIADIC_MODEL_RECEIPT_MISSING')
    if any(m.get('operative_witness',{}).get('id')==b['id'] for ms in actor['other_models'].values() for m in ms):
        raise ValueError('TRIADIC_MODEL_DUPLICATE')
    return b


def _models(owner,b):
    models=owner['other_models'] if type(owner) is dict else owner.other_models
    return [m for m in models.get(b['source_actor_ref'],[]) if
            m.get('operative_witness')==b and m.get('event')==b['event'] and
            m.get('about_relation_with_ref')==b['target_actor_ref'] and
            m.get('witnessed_cue_ref')==b['witnessed_cue_ref']]


def _get(owner, key):
    return owner.get(key,[]) if type(owner) is dict else getattr(owner,key)


def _episode_receipt(owner,episode,basis):
    """Join the exact addressed performed own choice, not generic CARE."""
    aid=basis['actor'];target=basis['target_actor_ref'];op=episode.get('actor_felt_attempt')
    if (episode.get('actor')!=aid or type(episode.get('clock')) is not int or
            episode['clock']>=basis['clock'] or op not in ('CARE','FEED') or
            episode.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' or
            episode.get('selected_addressed_party_ref')!=target or
            episode.get('selected_possible_end_trial_ref') or episode.get('unfinished_own_activity')):
        return None
    paths=[p for p in _get(owner,'evidence_paths') if p.get('event')==episode['event_ref'] and
           p.get('experience_ref')==episode['experience_ref'] and p.get('own_action')==op]
    history=[p for p in _get(owner,'participation_history') if p.get('actor')==aid and
             p.get('event_ref')==episode['event_ref'] and p.get('experience_ref')==episode['experience_ref'] and
             p.get('own_status')=='PERFORMED' and p.get('own_attempted_operation')==op and
             p.get('own_selected_addressed_party_ref')==target]
    if (len(paths)!=1 or len(history)!=1 or
            episode.get('id')!=stable_id('personally_lived_genesis_episode',
                {'actor':aid,'event':episode['event_ref'],'experience':episode['experience_ref']}) or
            history[0].get('id')!=stable_id('participation',{'actor':aid,'event':episode['event_ref'],
                'experience':episode['experience_ref'],'operation':op})):
        return None
    return {'id':episode['id'],'operation':op,'episode_digest':digest(episode),
            'participation_digest':digest(history[0]),'path_digest':digest(paths[0]),
            'selected_project_refs':copy(episode.get('selected_project_refs') or [])}


def qualify_reconstitution(actor,experience,event_ref,candidate,form,receipt):
    """Distinct witnessed model + actual own prior means. No assigned valence."""
    ref=candidate.get('witnessed_relation_model_ref')
    rows=[m for ms in actor['other_models'].values() for m in ms
          if m.get('operative_witness',{}).get('id')==ref]
    if len(rows)!=1:raise ValueError('TRIADIC_FORM_MODEL_MISSING')
    model=rows[0];basis=model['operative_witness']
    if (basis['actor']!=actor['id'] or basis['event']!=event_ref or
            basis['experience_ref']!=experience['ref'] or len(_paths(actor,basis))!=1 or
            len(_models(actor,basis))!=1 or
            basis['witnessed_cue_ref'] not in [r['ref'] for r in receipt['received_signs']]):
        raise ValueError('TRIADIC_FORM_WITNESS_MISMATCH')
    if (form.get('kind') not in ('RELATIONAL_INVESTMENT','TENSION') or
            form.get('scope')!={'counterpart':basis['target_actor_ref'],'locations':[basis['location']]} or
            not set(form['cues']) & {basis['source_actor_ref'],basis['target_actor_ref']}):
        raise ValueError('TRIADIC_FORM_SCOPE')
    present={c.get('source_actor') for c in experience['perceived_cues'] if c.get('kind')=='coactor_present'}
    if not {basis['source_actor_ref'],basis['target_actor_ref']}<=present:
        raise ValueError('TRIADIC_FORM_CONTEXT_NOT_RECEIVED')
    prior_refs={r['ref'] for r in receipt['prior_episodes']}
    episodes=[r for e in actor.get('lived_genesis_episodes',[]) if e['id'] in prior_refs
              and (r:=_episode_receipt(actor,e,basis)) is not None]
    projects={p['id']:p for p in actor.get('projects',[])}
    links=receipt['activity_refs'];new=candidate.get('new_undertaking')
    operations=set(receipt['qualified_operations'])
    if (not operations or not operations <= {r['operation'] for r in episodes} or
            bool(links)==bool(new)):
        raise ValueError('TRIADIC_FORM_REQUIRES_OWN_EXERCISED_CARE_AND_ONE_COURSE_PATH')
    for pid in links:
        p=projects[pid]
        if (p.get('addressed_party_ref')!=basis['target_actor_ref'] or
                not set(p['means'])<=operations or
                not all(any(pid in e['selected_project_refs'] and e['operation']==op
                            for e in episodes) for op in p['means'])):
            raise ValueError('TRIADIC_FORM_PRIOR_PARTICULAR_COURSE_MISSING')
    if new is not None and (type(new) is not dict or type(new.get('id')) is not str or not new['id'] or
            new.get('addressed_party_ref')!=basis['target_actor_ref'] or
            type(new.get('means')) is not list or not new['means'] or
            any(type(op) is not str for op in new['means']) or not set(new['means'])<=operations):
        raise ValueError('TRIADIC_NEW_COURSE_ADDRESS_OR_MEANS')
    return {'witness':copy(basis),'model_digest':digest(model),'source_project_refs':copy(links),
            'source_episodes':copy(episodes),'qualified_operations':sorted(operations),
            **({'new_undertaking_ref':new['id']} if new is not None else {}),
            'not_other_mind_or_obligation':True,'grade':GRADE}


def _basis_intact(owner, receipt, seen=frozenset()):
    """Standing actor-owned ancestry, independently of present co-presence.

    Later revaluation never edits the earlier evidence or grants access to it.
    Strict temporal descent and unique named rows exclude self-supporting
    chains. A lost source disables its dependent organization, not all care.
    """
    if receipt is None:return True
    b=receipt['witness'];aid=owner.get('id') if type(owner) is dict else owner.actor
    if b['actor']!=aid or len(_paths(owner,b))!=1:return False
    models=_models(owner,b)
    if len(models)!=1 or digest(models[0])!=receipt['model_digest']:return False
    projects={p['id']:p for p in _get(owner,'projects')}
    refs={e['id'] for e in receipt['source_episodes']}
    episodes=[r for e in _get(owner,'lived_genesis_episodes') if e.get('id') in refs and
              (r:=_episode_receipt(owner,e,b)) is not None and r in receipt['source_episodes']]
    if len(episodes)!=len(receipt['source_episodes']) or len({e['id'] for e in episodes})!=len(episodes):return False
    for pid in receipt['source_project_refs']:
        p=projects.get(pid)
        if (not p or p.get('status','active')!='active' or p.get('addressed_party_ref')!=b['target_actor_ref'] or
                not set(p.get('means',[]))<=set(receipt['qualified_operations']) or
                not all(any(pid in e['selected_project_refs'] and e['operation']==op for e in episodes) for op in p['means'])):
            return False
    new=receipt.get('new_undertaking_ref')
    if new is not None:
        p=projects.get(new)
        if (not p or p.get('addressed_party_ref')!=b['target_actor_ref'] or
                p.get('witnessed_relational_basis')!=receipt or
                not set(p.get('means',[]))<={e['operation'] for e in episodes}):return False
    revision=receipt.get('later_relational_revaluation')
    if revision is not None:
        fid=revision['predecessor_form_ref']
        forms=_get(owner,'forms');old=forms.get(fid,{})
        prior=old.get('historical_formation',{}).get('witnessed_relational_basis')
        if (fid in seen or not prior or digest(prior)!=revision['predecessor_basis_digest'] or
                not _contrast(prior['witness'],b) or revision['later_witness_ref']!=b['id'] or
                not set(receipt['qualified_operations'])<=set(prior['qualified_operations']) or
                revision['relation'] not in ('INHIBITS','COMPETES')):return False
        if not _basis_intact(owner,prior,seen|{fid}):return False
    return True


def relational_basis_available(constitution,access,receipt):
    if receipt is None:return True
    b=receipt['witness']
    if (constitution.actor!=b['actor'] or access.actor!=b['actor'] or
            b['clock']>access.world_clock or b['location']!=access.location):return False
    present={c.get('source_actor') for c in access.cues if c.get('kind')=='coactor_present'}
    if not {b['source_actor_ref'],b['target_actor_ref']}<=present:return False
    return _basis_intact(constitution,receipt)


def _contrast(earlier,later):
    # Provisional bounded contrast: care vs imposition. A later sign does
    # not itself decide whether the actor restrains, sustains or contests an
    # earlier personal investment. Other kinds of revaluation remain open.
    care={'performed_care','performed_feed'}
    return (earlier['clock']<later['clock'] and
        all(earlier[k]==later[k] for k in ('actor','source_actor_ref','target_actor_ref','location')) and
        ((earlier['witnessed_kind'] in care and later['witnessed_kind']=='performed_impose') or
         (earlier['witnessed_kind']=='performed_impose' and later['witnessed_kind'] in care)))


def revaluation_offers(actor,experience):
    """Optional, actor-local differentiation of an older standing form.

    No offer from an unseen act, a different pair, or mere passage of time.
    The basis is derived again at admission; offered IDs are not permission
    to invent meaning, polarity, scope, or independently exercised means.
    """
    result=[]
    for w in witnessed_receipts(actor,experience):
        present={c.get('source_actor') for c in experience['perceived_cues'] if c.get('kind')=='coactor_present'}
        if not {w['source_actor_ref'],w['target_actor_ref']}<=present:continue
        for fid,f in actor.get('forms',{}).items():
            prior=f.get('historical_formation',{}).get('witnessed_relational_basis')
            if not prior or f.get('lifecycle','ACTIVE')=='ENDED' or not _contrast(prior['witness'],w):continue
            if not _basis_intact(actor,prior):continue
            basis={'actor':actor['id'],'predecessor_form_ref':fid,
                'predecessor_basis_digest':digest(prior),'later_witness_ref':w['id']}
            ref=stable_id('witnessed_relational_revaluation',basis)
            if any(x.get('historical_formation',{}).get('witnessed_relational_basis',{}).get('later_relational_revaluation',{}).get('id')==ref
                    for x in actor['forms'].values()):continue
            result.append({'id':ref,**basis,'earlier_witnessed_kind':prior['witness']['witnessed_kind'],
                'later_witnessed_kind':w['witnessed_kind'],'qualified_operations':copy(prior['qualified_operations']),
                'predecessor_personal_meaning_analytic_only':f.get('content'),
                'allowed_relations':['INHIBITS','COMPETES'],
                'not_automatic_change_or_knowledge_of_other_mind':True})
    return result


def qualify_revaluation(actor,experience,candidate,form,formation,receipt):
    req=candidate.get('relational_revaluation')
    if (type(req) is not dict or set(req)!={'ref','relation'} or
            req['relation'] not in ('INHIBITS','COMPETES') or candidate.get('kind')!='DIFFERENTIATE'):
        raise ValueError('RELATIONAL_REVALUATION_REQUEST_INVALID')
    rows=[o for o in revaluation_offers(actor,experience) if o['id']==req['ref']]
    if len(rows)!=1:raise ValueError('RELATIONAL_REVALUATION_UNISSUED_CONTRAST')
    o=rows[0];old=actor['forms'][o['predecessor_form_ref']]
    if (receipt['witness']['id']!=o['later_witness_ref'] or
            o['predecessor_form_ref'] not in formation['source_form_refs'] or
            not set(receipt['qualified_operations'])<=set(o['qualified_operations']) or
            form.get('scope')!=old.get('scope') or form.get('content')==old.get('content') or
            form.get('lifecycle','ACTIVE')!='ACTIVE' or
            candidate.get('new_undertaking') is not None):
        raise ValueError('RELATIONAL_REVALUATION_PREDECESSOR_OR_SCOPE_MISMATCH')
    return {'id':o['id'],'predecessor_form_ref':o['predecessor_form_ref'],
            'predecessor_basis_digest':o['predecessor_basis_digest'],
            'later_witness_ref':o['later_witness_ref'],'relation':req['relation'],
            'earlier_organization_retained':True,'grade':GRADE}
