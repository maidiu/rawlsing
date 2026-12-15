"""R3 provisional, history-qualified and *non-unitary* psychodynamic currents.

Not universal clinical affect science. No one scalar sums together desire, care,
prohibition, bodily need, or activity. Only acquired actor-scoped tendencies can
alter voluntary action eligibility. Opposed tendencies are conserved rather than
silently sorted into one rational preference. The current is a *situated read*,
not a new source-of-truth for the psyche and not a mind-reading public tip.
"""
from .types import copy, GRADE
from .organism import ACTIONS
import math

POLARITIES = {'APPROACH', 'WITHHOLD'}


def validate_tendencies(form):
    # Existing form-strength and motor threshold are executable quantities,
    # not unconstrained strings supplied by a construction model.
    if not isinstance(form,dict):raise ValueError('INVALID_ACQUIRED_FORM_PARAMETERS')
    for key,default in (('strength',.5),('body_min',0)):
        v=form.get(key,default)
        if (isinstance(v,bool) or not isinstance(v,(int,float)) or
                not math.isfinite(v) or not 0<=v<=1):
            raise ValueError('INVALID_ACQUIRED_FORM_PARAMETERS')
    scope=form.get('scope',{})
    if (not isinstance(scope,dict) or
            not isinstance(scope.get('locations',[]),list) or
            any(not isinstance(x,str) for x in scope.get('locations',[])) or
            ('counterpart' in scope and scope['counterpart'] is not None and
             (not isinstance(scope['counterpart'],str) or not scope['counterpart'])) or
            not isinstance(form.get('cues',[]),list) or
            any(not isinstance(x,str) for x in form.get('cues',[]))):
        raise ValueError('INVALID_ACQUIRED_FORM_PARAMETERS')
    ts=form.get('tendencies', [])
    if not isinstance(ts, list) or len(ts)>12:
        raise ValueError('INVALID_ACQUIRED_TENDENCIES')
    for t in ts:
        if (not isinstance(t, dict) or t.get('polarity') not in POLARITIES or
                not isinstance(t.get('action'),str) or t['action'] not in ACTIONS or
                not isinstance(t.get('cue_terms',[]),list) or
                not all(isinstance(x,str) for x in t.get('cue_terms',[]))):
            raise ValueError('INVALID_ACQUIRED_TENDENCIES')


def enact_currents(constitution, access, active_forms, candidates, relational=None, historical=None):
    """Composes differentiated pressures without universal numerical conversion.

    A learned WITHHOLD does not vanish from the iceberg when thwarted by a
    learned APPROACH; it becomes an unresolved antagonism. Without counterforce,
    it suspends an action from the actor-originated candidate set. An externally
    injected action remains disclosed as injection and may transgress the form.
    """
    cues={str(x).lower() for c in access.cues for x in c.get('tags',[])+[c.get('kind','')]}
    forces={};currents=[]
    b=constitution.body
    for metric,flag,threshold in (('nutrition','HUNGER',.42),('rest','EXHAUSTION',.4),('comfort','DISTRESS',.35)):
        if b.get(metric,1.0)<threshold:
            currents.append({'kind':'ORGANISMIC_CONDITION','state':flag,
                'source':'CURRENT_BODY','objective_body_state':metric,
                'not_a_conscious_motive':True})
    for form in active_forms.values():
        validate_tendencies(form)
        for t in form.get('tendencies',[]):
            if t.get('cue_terms') and not (set(v.lower() for v in t['cue_terms']) & cues):
                continue
            a=t['action'];pol=t['polarity'];ident=form['id']
            from .historical_work_care import remunerated_care_current_scope
            if (scope:=remunerated_care_current_scope(form,a)) is not None:
                currents.append({'kind':'ACQUIRED_REMUNERATED_CARE_CURRENT','action':a,'polarity':pol,'form_ref':ident,'course_scope':scope,'grade':GRADE,'not_global_operation_inhibition':True})
                continue
            from .standing_earned import particular_shortfall_scope
            ref=particular_shortfall_scope(form)
            if ref is not None:
                currents.append({'kind':'ACQUIRED_PARTICULAR_ACTION_CURRENT','action':a,'polarity':pol,'form_ref':ident,'settlement_ref':ref,'grade':GRADE,'no_universal_motive_strength':True})
                continue
            forces.setdefault(a,{}).setdefault(pol,[]).append(ident)
            currents.append({'kind':'ACQUIRED_ACTION_CURRENT','action':a,'polarity':pol,
                'form_ref':ident,'grade':GRADE,'no_universal_motive_strength':True})
    # An acquired relation-of-relations may produce an action current without
    # restoring an inhibited source form to direct ability. No universal
    # psychological force coefficient is inferred from the motif.
    for mediated in (relational or {}).get('action_currents', []):
        action=mediated['action']; polarity=mediated['polarity']
        ref='motif:'+mediated['motif_ref']
        forces.setdefault(action,{}).setdefault(polarity,[]).append(ref)
        current={'kind':'RELATIONALLY_MEDIATED_ACTION_CURRENT',
            'action':action,'polarity':polarity,'motif_ref':mediated['motif_ref'],
            'source_form_refs':copy(mediated['source_form_refs']),
            'has_inhibited_source':mediated['has_inhibited_source'],
            'grade':GRADE,'not_actor_self_knowledge':True}
        # Exact historical compatibility: the earlier explicit ACTION_CURRENT
        # still has its old record shape. Only the newly operative relational
        # transduction carries extra source-causal metadata.
        if mediated.get('mode') is not None:
            current.update({
                'mediation_mode':mediated['mode'],
                'relation_transduced':mediated['mediation_relation'],
                'relation_source_ref':mediated['mediation_source_ref'],
                'relation_target_ref':mediated['mediation_target_ref'],
                'not_objective_justification_of_conduct':True})
        if 'lived_cross_context_revaluation' in mediated:
            current['lived_cross_context_revaluation']=copy(
                mediated['lived_cross_context_revaluation'])
        currents.append(current)
    for h in (historical or {}).get('currents', []):
        action=h['action'];polarity=h['polarity'];ref='history:'+h['ref']
        forces.setdefault(action,{}).setdefault(polarity,[]).append(ref)
    updated=[];antagonisms=[];suspended=[]
    for option in candidates:
        o=copy(option);action=o['action'];polarities=forces.get(action,{})
        approach=sorted(set(polarities.get('APPROACH',[])))
        withhold=sorted(set(polarities.get('WITHHOLD',[])))
        if approach and withhold:
            o['psychodynamic_status']='UNRESOLVED_CONTRADICTION'
            o['opposed_currents']={'approach':approach,'withhold':withhold}
            antagonisms.append({'action':action,'approach':approach,'withhold':withhold,
               'resolution':'UNDETERMINED; NO FORCED HARMONY', 'actor':constitution.actor})
            updated.append(o)
        elif withhold:
            suspended.append({'action':action,'by_form_refs':withhold,
              'status':'SITUATED_ACQUIRED_INHIBITION','still_bodily_possible':True})
        else:
            if approach:
                o['psychodynamic_status']='ACQUIRED_APPROACH_WITHOUT_RECORDED_COUNTERCURRENT'
                o['support_currents']=approach
                if any(ref.startswith('history:') for ref in approach):
                    o['score'] += .16
                    o['historical_pre_cue_rank_effect']='BOUNDED_SOURCEFREE_POLICY'
            updated.append(o)
    return {'candidate_actions':updated,'currents':currents,'antagonisms':antagonisms,
            'suspended':suspended,'grade':GRADE}


# One bounded targetless route. An acquired relationally mediated approach
# and an independently formed direct approach can make the same particular
# embodied/vocal operation positively joint. No force addition, no default
# settlement of opposed currents or adjudication of other practical targets.
# Preserve the legacy offline route; all extensions require explicit semantic
# election. No bodily eligibility or independent world authority is added.
LEGACY_RELATIONAL_COENACTMENT_OPERATIONS=frozenset(('SING','REST'))
EXPLICIT_TARGETLESS_COENACTMENT_OPERATIONS=frozenset(('PRACTICE','EAT','WORK'))
PARTICULAR_MATERIAL_COENACTMENT_OPERATIONS=frozenset(('INSPECT','REPAIR'))
RELATIONAL_COENACTMENT_OPERATIONS=(LEGACY_RELATIONAL_COENACTMENT_OPERATIONS |
    EXPLICIT_TARGETLESS_COENACTMENT_OPERATIONS | PARTICULAR_MATERIAL_COENACTMENT_OPERATIONS)


def coenactment_option_binding(alt,actor,clock,operation):
    """Qualify an incumbent practical option, not a new affordance or motive.

    Operation-level historical currents do not establish a concern about
    a particular object. The material election is a separate own selection.
    """
    from .types import stable_id
    if (not isinstance(alt,dict) or alt.get('actor')!=actor or alt.get('as_of_clock')!=clock
            or alt.get('operation')!=operation or alt.get('project_id') is not None):
        return None
    request=alt.get('world_request')
    if (not isinstance(request,dict) or set(request)!={'operation','addressed_party_ref','material_object_ref'}
            or request['operation']!=operation or request['addressed_party_ref'] is not None):return None
    obj=request['material_object_ref']
    if operation in PARTICULAR_MATERIAL_COENACTMENT_OPERATIONS:
        if (type(obj) is not str or not obj
                or alt.get('grounds_status')!='PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE'
                or alt.get('binding_status')!='OBJECT_CURRENTLY_VISIBLE_NOT_EVIDENCE_OF_RIGHTS'
                or alt.get('option_id')!=stable_id('object_practical_option',{
                    'actor':actor,'clock':clock,'operation':operation,'object':obj})):return None
        return {'kind':'CURRENT_MATERIAL_OBJECT','material_object_ref':obj,
                'not_object_specific_motive_or_rights':True}
    if operation not in RELATIONAL_COENACTMENT_OPERATIONS:return None
    if (obj is not None or alt.get('binding_status')!='UNATTRIBUTED_OPERATION'
            or alt.get('option_id')!=stable_id('practical_option',{
                'actor':actor,'clock':clock,'action':operation,'project_ref':None})):return None
    return {'kind':'UNATTRIBUTED_OPERATION'}



def _coenactment_direct_ground(constitution, ref, operation, polarity):
    """A current form and its own lived formation, not an inferred motive."""
    from .types import digest
    f=constitution.forms.get(ref)
    if not f or not f.get('historical_formation') or not f.get('origin'):
        return None
    if not any(t.get('action')==operation and t.get('polarity')==polarity
               for t in f.get('tendencies',[])):
        return None
    paths=[p for p in constitution.evidence_paths if p.get('event')==f['origin'][0]]
    if len(paths)!=1 or not paths[0].get('received_cue_refs'):
        return None
    return {'form_ref':ref,'form_origin':copy(f['origin']),
            'formation_digest':digest(f['historical_formation']),
            'origin_experience_ref':paths[0]['experience_ref'],
            'polarity':polarity}


def coenactment_mediated_ground(m,current,operation,polarity):
    """The exact operative effect of one already qualified historical motif.

    Shared ancestry between motifs is lawful: this is a differentiated
    relational organization, not independent evidence votes or added force.
    """
    from .types import digest
    effects=m.get('effects',[])
    origin=m.get('coactivation_origin')
    if (len(effects)!=1 or not isinstance(origin,dict)
            or current.get('kind')!='RELATIONALLY_MEDIATED_ACTION_CURRENT'
            or current.get('mediation_mode')!='HISTORICALLY_ACQUIRED_RELATION_TRANSDUCTION'
            or current.get('motif_ref')!=m.get('id')
            or current.get('action')!=operation or current.get('polarity')!=polarity
            or current.get('source_form_refs')!=sorted(m['source_forms'])):return None
    e=effects[0]
    if (e.get('kind')!='RELATION_MEDIATION' or e.get('mediated_action')!=operation
            or e.get('polarity')!=polarity or e.get('source')!=current.get('relation_source_ref')
            or e.get('target')!=current.get('relation_target_ref')
            or e.get('relation')!=current.get('relation_transduced')):return None
    return {'motif_ref':m['id'],'motif_origin_digest':digest(origin),
            'motif_effect_digest':digest(e),
            'motif_effect_revision_ref':(m.get('coactivation_effect_revisions') or [{}])[-1].get('id'),
            'motif_origin_receipt_refs':[origin['earlier_receipt_ref'],origin['current_receipt_ref']],
            'mediated_current':copy(current)}


def coenactment_current_partition(row):
    """Validate and recover the exact two poles of the issued conjunction."""
    extra=row.get('additional_direct_grounds',[])
    counter=row.get('retained_opposition',[])
    mediated=row.get('additional_mediated_grounds',[])
    contrary=row.get('retained_mediated_opposition',[])
    if any(not isinstance(g,list) or len(g)>8 for g in (extra,counter,mediated,contrary)):return None
    if any(not isinstance(q,dict) for g in (extra,counter,mediated,contrary) for q in g):return None
    primary=row.get('mediated_current')
    if (not isinstance(primary,dict) or primary.get('motif_ref')!=row.get('motif_ref')
            or primary.get('polarity')!='APPROACH' or primary.get('action')!=row.get('operation')):return None
    for group,pol in ((extra,'APPROACH'),(counter,'WITHHOLD')):
        if any(q.get('polarity')!=pol or not isinstance(q.get('form_ref'),str)
               or not q['form_ref'] for q in group):return None
    for group,pol in ((mediated,'APPROACH'),(contrary,'WITHHOLD')):
        for q in group:
            c=q.get('mediated_current')
            if (not isinstance(q.get('motif_ref'),str) or not q['motif_ref']
                    or not isinstance(c,dict) or c.get('motif_ref')!=q['motif_ref']
                    or c.get('polarity')!=pol or c.get('action')!=row.get('operation')
                    or c.get('mediation_mode')!='HISTORICALLY_ACQUIRED_RELATION_TRANSDUCTION'):return None
    if not isinstance(row.get('motif_ref'),str) or not row['motif_ref']:return None
    mediated_only=row.get('determination_mode')=='MEDIATED_WITHOUT_DIRECT_APPROACH'
    direct_keys=('direct_form_ref','direct_form_origin','direct_formation_digest','direct_origin_experience_ref')
    if mediated_only:
        if extra or any(k in row for k in direct_keys) or row.get('semantic_selection_only') is not True:return None
    elif ('determination_mode' in row or not isinstance(row.get('direct_form_ref'),str)
            or not row['direct_form_ref']):return None
    # Identical effect descriptions admitted from identical historical
    # sources do not establish a differentiated plural organization.
    signatures=[(q.get('motif_origin_digest'),q.get('motif_effect_digest'))
                for q in [row,*mediated,*contrary]]
    if any(not isinstance(x,str) or not x for pair in signatures for x in pair):return None
    if len(set(signatures))!=len(signatures):return None
    support=([] if mediated_only else [row['direct_form_ref']])+['motif:'+row['motif_ref']]+[q['form_ref'] for q in extra]+['motif:'+q['motif_ref'] for q in mediated]
    opposed=[q['form_ref'] for q in counter]+['motif:'+q['motif_ref'] for q in contrary]
    if (len(set(support+opposed))!=len(support)+len(opposed)
            or sorted(support)!=row.get('support_refs')
            or len(mediated)>7 or len(extra)>7):return None
    return sorted(support),sorted(opposed)


def coenactment_extended_refs(row):
    """All additional historical source refs, for the existing compose readset."""
    refs=[ref for g in row.get('additional_direct_grounds',[])+row.get('retained_opposition',[])
          for ref in [g['form_ref'],g['origin_experience_ref'],*g['form_origin']]]
    for g in row.get('additional_mediated_grounds',[])+row.get('retained_mediated_opposition',[]):
        refs.extend([g['motif_ref'],*g['motif_origin_receipt_refs'],*g['mediated_current']['source_form_refs']])
        if g.get('motif_effect_revision_ref'):refs.append(g['motif_effect_revision_ref'])
    return refs


def annotate_relational_coenactments(constitution,access,options,currents):
    from .types import stable_id,digest
    forms=constitution.forms;motifs={m['id']:m for m in constitution.relational_motifs if 'coactivation_origin' in m}
    out=[]
    for o in options:
        op=o['action']
        if (op not in RELATIONAL_COENACTMENT_OPERATIONS or o.get('project_courses')
                or o.get('possible_end_trials')
                or o.get('psychodynamic_status') not in (
                    'ACQUIRED_APPROACH_WITHOUT_RECORDED_COUNTERCURRENT','UNRESOLVED_CONTRADICTION')):continue
        alts=o.get('practical_alternatives',[])
        legacy=op in LEGACY_RELATIONAL_COENACTMENT_OPERATIONS
        if legacy and len(alts)!=1:continue
        visible={c.get('material_object_ref') for c in access.cues
                 if c.get('kind')=='material_object_present'}
        qualified=[]
        for alt in alts:
            binding=coenactment_option_binding(alt,constitution.actor,constitution.clock,op)
            if not binding:continue
            if binding['kind']=='CURRENT_MATERIAL_OBJECT' and binding['material_object_ref'] not in visible:continue
            if sum(x.get('option_id')==alt['option_id'] for x in alts)!=1:continue
            qualified.append((alt,binding))
        # Material alternatives already have the incumbent 24-object bound.
        # Never invent a candidate object or substitute another target.
        if not qualified:continue
        direct=[c for c in currents if c.get('kind')=='ACQUIRED_ACTION_CURRENT' and c.get('action')==op and c.get('polarity')=='APPROACH']
        indirect=[c for c in currents if c.get('kind')=='RELATIONALLY_MEDIATED_ACTION_CURRENT' and c.get('action')==op
                  and c.get('polarity')=='APPROACH' and c.get('motif_ref') in motifs and c.get('mediation_mode')=='HISTORICALLY_ACQUIRED_RELATION_TRANSDUCTION']
        direct=sorted(direct,key=lambda c:c['form_ref'])
        indirect=sorted(indirect,key=lambda c:c['motif_ref'])
        if len(direct)>8 or not 1<=len(indirect)<=8:continue
        positive_mediations=[]
        for c in indirect:
            g=coenactment_mediated_ground(motifs[c['motif_ref']],c,op,'APPROACH')
            if not g:break
            positive_mediations.append(g)
        if len(positive_mediations)!=len(indirect):continue
        m=motifs[indirect[0]['motif_ref']]
        grounds=[c['form_ref'] for c in direct]+['motif:'+c['motif_ref'] for c in indirect]
        if len(set(grounds))!=len(grounds):continue
        opposed=o.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION'
        poles=o.get('opposed_currents',{}) if opposed else {}
        if set(poles.get('approach',[]) if opposed else o.get('support_currents',[]))!=set(grounds):continue
        # Retain the independently formed direct side; mediated sources
        # themselves may overlap without implying independent causal votes.
        positive_motifs=[motifs[c['motif_ref']] for c in indirect]
        sources={r for q in positive_motifs for r in q['source_forms']}
        if not sources<=set(forms):continue
        origins={e for q in positive_motifs for e in q['origin']} | {e for r in sources for e in forms[r].get('origin',[])}
        positives=[]
        for c in direct:
            ref=c['form_ref'];df=forms.get(ref,{})
            g=_coenactment_direct_ground(constitution,ref,op,'APPROACH')
            if not g or ref in sources or op not in df.get('enables',[]) or origins.intersection(g['form_origin']):
                break
            positives.append(g);origins.update(g['form_origin'])
        if len(positives)!=len(direct):continue
        counter=[];mediated_counter=[]
        if opposed:
            refs=sorted(set(poles.get('withhold',[])))
            direct_refs=sorted(r for r in refs if not r.startswith('motif:'))
            motif_refs=sorted(r[6:] for r in refs if r.startswith('motif:'))
            if not refs or len(direct_refs)>8 or len(motif_refs)>8:continue
            actual={c['form_ref'] for c in currents if c.get('kind')=='ACQUIRED_ACTION_CURRENT'
                    and c.get('action')==op and c.get('polarity')=='WITHHOLD'}
            indirect_actual=[c for c in currents if c.get('kind')=='RELATIONALLY_MEDIATED_ACTION_CURRENT'
                             and c.get('action')==op and c.get('polarity')=='WITHHOLD']
            if set(direct_refs)!=actual or sorted(c['motif_ref'] for c in indirect_actual)!=motif_refs:continue
            for ref in direct_refs:
                g=_coenactment_direct_ground(constitution,ref,op,'WITHHOLD')
                if not g:break
                counter.append(g)
            if len(counter)!=len(direct_refs):continue
            for c in sorted(indirect_actual,key=lambda c:c['motif_ref']):
                q=motifs.get(c['motif_ref'])
                g=coenactment_mediated_ground(q,c,op,'WITHHOLD') if q else None
                if not g:break
                mediated_counter.append(g)
            if len(mediated_counter)!=len(motif_refs):continue
        # A relational configuration can itself determine the approach.
        # Its target is still a directly recruited acquired means, not an
        # independently approaching motive. Never fabricate a direct form.
        direct_witness={}
        if positives:
            g=positives[0]
            direct_witness={'direct_form_ref':g['form_ref'],'direct_form_origin':copy(g['form_origin']),
                            'direct_formation_digest':g['formation_digest'],
                            'direct_origin_experience_ref':g['origin_experience_ref']}
        else:
            direct_witness={'determination_mode':'MEDIATED_WITHOUT_DIRECT_APPROACH'}
        row={'actor':constitution.actor,'as_of_clock':constitution.clock,'location':access.location,'operation':op,
             **direct_witness,
             'motif_ref':m['id'],'motif_origin_digest':digest(m['coactivation_origin']),
             'motif_effect_digest':digest(m['effects'][0]),
             'motif_effect_revision_ref':(m.get('coactivation_effect_revisions') or [{}])[-1].get('id'),
             'motif_origin_receipt_refs':[m['coactivation_origin']['earlier_receipt_ref'],m['coactivation_origin']['current_receipt_ref']],
             'mediated_current':copy(indirect[0]),'support_refs':sorted(grounds),
             'not_fused_motive_or_resolution_of_other_contradictions':True,'grade':GRADE}
        if len(positives)>1:row['additional_direct_grounds']=positives[1:]
        if counter:row['retained_opposition']=counter
        if len(positive_mediations)>1:row['additional_mediated_grounds']=positive_mediations[1:]
        if mediated_counter:row['retained_mediated_opposition']=mediated_counter
        if counter or mediated_counter:row['contradiction_not_resolved_by_positive_joint_course']=True
        if not positives or len(positives)>1 or counter or len(positive_mediations)>1 or mediated_counter or not legacy:
            row['semantic_selection_only']=True
        if not coenactment_current_partition(row):continue
        rows=[]
        for alt,binding in qualified:
            issued={**copy(row),'option_ref':alt['option_id']}
            if not legacy:issued['practical_binding']=binding
            issued['id']=stable_id('relational_coenactment',issued)
            rows.append(issued)
        o['relational_coenactments']=rows;out.extend(rows)
    return out


def choose_relational_coenactment(options,body):
    """Conservative extension of the existing native particular-care choice."""
    if not isinstance(body,dict) or any(body.get(k,0)<v for k,v in (('rest',.45),('nutrition',.5),('comfort',.4))):return None
    if any(o.get('project_courses') or o.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION'
           or o.get('preproject_recruitment',{}).get('status') in ('ACQUIRED_NONPROJECT_WITHHOLD','UNRESOLVED_PREPROJECT_CONTRADICTION') for o in options):return None
    rows=[r for o in options for r in o.get('relational_coenactments',[])]
    if len(rows)!=1 or any(o.get('support_currents') and o['action']!=rows[0]['operation'] for o in options):return None
    row=rows[0]
    if row.get('semantic_selection_only'):return None
    return {'action':row['operation'],'relational_coenactment_ref':row['id'],'practical_option_id':row['option_ref'],
            'purpose_selection_grade':'SOURCEFREE_RELATIONAL_COENACTMENT','basis':[row['id']]}
