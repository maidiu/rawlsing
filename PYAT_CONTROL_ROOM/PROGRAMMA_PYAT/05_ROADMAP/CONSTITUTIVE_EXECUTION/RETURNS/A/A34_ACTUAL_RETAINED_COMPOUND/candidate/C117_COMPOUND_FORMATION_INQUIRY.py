"""C117: join semantic formation abduction to actual B125/B126 science.
Independent material challenge is a second evidential channel, never a survey proxy.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import (
    Proposal, episode_id, view, canonical, decode, key, exact, require, integer, advance,
    strings, relation_kind)
from C67_MATERIAL_DISCOVERY import DiscoveryHold

@dataclass(frozen=True)
class JointProposal:
    parent_id: str
    empirical_cut: str
    empirical_packet: str
    discovery: str
    rivals: tuple  # (name, exact B rival id, material Proposal)
    scan_budget: int = 24
    max_signals: int = 12
    grade: str = 'MODELED_COMPOUND_CONJECTURES__NOT_RECEIPTS'
    bridge_budget: int = 8
    model_receipt: str = ''  # canonical callback receipt; never scientific authority
    material_context: str = ''  # exact same-operation replay context, not occurrence
    normalized: bool = False
    formations: tuple = ()     # (independent formation name, unadmitted Proposal)
    associations: tuple = ()   # independent proposed Association rows, never admission
    conceptual: bool = False   # fresh optional B144 grammar
    conceptual_context: str = ''  # exact current local definition/diagnostic, not material warrant
    model_response: str = ''  # exact bounded response, never a grant
    open_relations: bool = False  # legacy default for old proposals; fresh origin uses True
    joint_relations: bool = False  # preserve prior prompt bytes; fresh origin uses True

@dataclass(frozen=True)
class ScopedAssociation:
    """Independent acceptance of one proposed edge in this exact local joint.

    The generic B incidence helper is intentionally scope-free; the owner
    binds admission to the full parent/cut/material context/model proposal.
    """
    joint: JointProposal
    association: object


def _relation(joint,empirical,proposals,accepted,admitted):
    from B142_FORMATION_ASSOCIATIONS import Association,compile_relation
    require(type(joint) is JointProposal and type(admitted) is tuple and type(accepted) is tuple
            and all(type(x) is ScopedAssociation and type(x.joint) is JointProposal
                    and x.joint==joint and type(x.association) is Association for x in accepted),
            'unbound compound association scope')
    # Only exact independently admitted scoped edges become admitted to
    # B's generic relation compiler. Missing scope admission is explicit
    # unadmitted, not deletion of the material or other edges.
    live=tuple(x for x in admitted if type(x) is ScopedAssociation and type(x.joint) is JointProposal
                and x.joint==joint and type(x.association) is Association)
    return compile_relation(tuple(r['id'] for r in empirical['rivals']),
                            tuple(key(p.packet) for p in proposals),joint.associations,
                            tuple(x.association for x in accepted),
                            admitted=tuple(x.association for x in accepted if x in live))


def _prompt(cut,parent,field,discovery,signals,frozen,assessment,_material_context,normalized=False,
            conceptual=False,concept_context=None,open_relations=False,joint_relations=False):
    """One exact model request construction for origination and reception."""
    from B125_SEMANTIC_ORIGINATION import encode
    payload=dict(task='Propose genuinely distinct material formations and measurable rival predictions. '
                 'No empirical prediction establishes a material relation or grants access. '
                 'Each material alternative must explain a different possible reproduction, rupture, '
                 'collective organization or cultural circulation. Use exact resource and actor identities. '
                 'Keep nonformation where warranted.',
                 empirical=dict(cut=cut['cut'],roles={k:list(v) for k,v in cut['domains'].items()},
                     configurations=signals,meanings=cut['meanings']),
                 material=view(parent,field),
                 contract=dict(empirical='B125 reason/rivals packet; one material edit per rival name',
                     formations='[{name,edit}] where edit is C116 account/carry/retire/additions/new_resources/claims/trigger/relations/lineage',
                     note='New resource starts at zero; all future access remains unresolved. '
                          'Triggers: occurred/missing/stock_min/lifetime_burden_min/repetitions/needs_met/needs_unmet/relations_exercised. '
                          'Lineage rows: before/after/account. Claims map need identity to bearer/alternatives; '
                          'preserve every prior need and bearer, with empty alternatives for no provision. '
                          'Optional lifecycle rows: kind/identity/triggers/account; kinds entry, departure, collective_formation, need_emergence, need_retirement. '
                          'Explicit lifecycle accounts for every new or retired need; no new entrant veto.'))
    if frozen is not None:
        payload['task']='Construct materially distinct possible formations associated with the frozen scientific rival identities. Do not rewrite their empirical claims. The empirical assessment and independent material challenge are different evidence channels; neither establishes the other.'
        payload['empirical']['frozen_rivals']=frozen['rivals']
        payload['empirical']['current_challenge']={k:v for k,v in assessment.items() if k not in ('proof','pair_proof')}
        payload['empirical']['history_record']=discovery['record_id']
        del payload['contract']['empirical']
    require(type(normalized) is bool and type(conceptual) is bool,'explicit compound grammar required')
    if conceptual and frozen is None:
        from B144_CONCEPTUAL_ABSTRACTION import CONTRACT
        payload['contract']['conceptual_construction']=CONTRACT
    if concept_context is not None:
        require(frozen is not None and concept_context['cut']==cut['cut'],
                'unbound local conceptual context')
        payload['empirical']['conceptual_context']=concept_context
        payload['task']+=' Treat named conceptual classes as provisional finite abstractions. Their local descriptive diagnostic may resist the proposed organization. Do not equate conceptual classes with material relations; construct independently challengeable material alternatives.'
    if normalized:
        payload['task']+=' Scientific explanations and material formations vary independently. Several explanations may refer to one formation, and one explanation may refer to several formations. Propose each physically distinct formation once. Offer only defensible conjectural associations; unoffered combinations remain unsearched, not disproved.'
        if frozen is None:
            payload['contract']['empirical']='B125 reason/rivals packet; independently compiled scientific explanations'
        payload['contract']['formations']='[{name,edit}] with independently unique formation names and operationally distinct C116 edits; 2 to 8 rows'
        payload['contract']['associations']=(
            '[{rival_id,formation_name,rationale}] using exact frozen scientific rival IDs'
            if frozen is not None else
            '[{rival_name,formation_name,rationale}] using names in the proposed empirical packet')
        payload['contract']['association_note']='No inferred association, material or scientific authority; at most 64 independently proposed edges.'
    material_context=''
    if _material_context is not None:
        # Private same-operation C141 argument, generated from actual C124
        # replay, never a caller's purported new material receipt.
        require(type(_material_context) is dict and _material_context.get('parent')==episode_id(parent)
                and _material_context.get('grade')=='INDEPENDENT_CHALLENGES_ON_MODELED_PATH__NOT_OCCURRENCE',
                'unbound historical material challenge context')
        material_context=encode(_material_context)
        payload['material']['historical_challenges']=_material_context
        payload['task']+=' Retain earlier independent material challenge provenance. A contradiction or unresolved correspondence challenges the modeled path, not observed occurrence. Propose distinct future organizations responsive to those limits; do not rewrite or erase earlier challenges.'
    require(type(open_relations) is bool,'explicit relation grammar required')
    if open_relations:
        payload['contract']['relation_kind']='An open, bounded local semantic name, not a fixed taxonomy. Every kind must be anchored in actual proposed activities, bearers, veto channels and resource flows. Alternative labels alone do not make distinct material formations; preserve different semantic accounts as accounts. Do not infer or grant access from a name.'
    require(type(joint_relations) is bool and (not joint_relations or open_relations),'invalid relation inquiry grammar')
    if joint_relations:
        from C115_BECOMING_FORMATIONS import relation_prompt_context
        payload['material']['relation_inquiry']=relation_prompt_context(parent,field)
        payload['task']+=' Consider the actual bounded co-possibility, shared practice, control and contradiction evidence in material.relation_inquiry when proposing reorganization. A complete blocked conjunction is conditional on the supplied model. Unsearched, omitted or held alternatives are not absent. Do not treat a supported route as an actual event.'
    payload['output_contract']=payload['contract']
    return encode(payload),material_context


def _verify_context_receipt(joint,prompt,*,allow_unattributed=False):
    """Check the prompt identity, not an assertion of authenticated model use."""
    from hashlib import sha256
    from B125_SEMANTIC_ORIGINATION import encode
    receipt=decode(joint.model_receipt)
    require(type(receipt) is dict,'invalid historical material model receipt')
    if allow_unattributed and receipt.get('status')=='CALLBACK_RESPONSE_UNATTRIBUTED':
        require(receipt.get('packet_sha256')==sha256(prompt.encode('utf-8')).hexdigest()
                and receipt.get('empirical_authority') is False and receipt.get('world_write') is False,
                'model receipt does not bind exact historical material prompt')
        return
    descriptor=receipt.get('descriptor')
    require(type(descriptor) is dict
            and receipt.get('status')=='CANDIDATE_TEXT_RETURNED_NOT_EMPIRICAL_WARRANT'
            and receipt.get('empirical_authority') is False and receipt.get('world_write') is False
            and descriptor.get('purpose')=='SCIENTIFIC_CONJECTURE_ONLY'
            and descriptor.get('packet_sha256')==sha256(prompt.encode('utf-8')).hexdigest()
            and receipt.get('request_sha256')==sha256(encode(descriptor).encode('utf-8')).hexdigest(),
            'model receipt does not bind exact historical material prompt')


def _verify_concept_response(joint,parent,empirical,domains,signals,*,frozen):
    """Replay the original concept-bearing callback response, not a new one.

    Independent material/association admission still follows the existing
    courts. A matching content hash is not authenticated model identity,
    source permission, causal proof or material authority.
    """
    from hashlib import sha256
    from B125_SEMANTIC_ORIGINATION import compile_rivals,decode_proposal
    receipt=decode(joint.model_receipt)
    raw=joint.model_response
    require(type(raw) is str and raw and len(raw.encode('utf-8'))<=1000000
            and type(receipt) is dict
            and receipt.get('response_sha256')==sha256(raw.encode('utf-8')).hexdigest(),
            'model receipt does not bind exact concept-bearing response')
    packet=decode_proposal(raw,byte_cap=1000000)
    exact(packet,('formations' if frozen else 'empirical formations')+
                 (' associations' if joint.normalized else ''))
    compiled=empirical if frozen else compile_rivals(packet['empirical'],domains,signals)
    require(compiled==empirical,'changed concept-bearing scientific response')
    rows=_compile_formations(parent,packet,compiled,normalized=joint.normalized,frozen=frozen,
                             **({'open_relations':True} if joint.open_relations else {}))
    require(rows==(joint.rivals,joint.formations,joint.associations),
            'changed concept-bearing material response')


def originate(study,parent,field,proposer,*,scan_budget=24,max_signals=12,bridge_budget=8,
              history=None,cell_budget=8192,timeout_ms=2000,normalized=False,conceptual=False):
    return _originate(study,parent,field,proposer,scan_budget=scan_budget,max_signals=max_signals,
                      bridge_budget=bridge_budget,history=history,cell_budget=cell_budget,timeout_ms=timeout_ms,
                      normalized=normalized,conceptual=conceptual)


def _formation_rows(joint):
    """One physical alternative per exact packet; legacy adapter is bijective."""
    require(type(joint.normalized) is bool,'invalid compound relation grammar')
    if joint.normalized:
        require(not joint.rivals and type(joint.formations) is tuple and type(joint.associations) is tuple,
                'mixed legacy and normalized compound grammar')
        return joint.formations
    require(not joint.formations and not joint.associations,'mixed legacy and normalized compound grammar')
    return tuple((name,p) for name,_,p in joint.rivals)


def formation_signature(edit, *, open_relations=False):
    """Retain legacy identity; new vocabulary is not physical multiplicity.

    The exact proposal still carries its original relation kind and account.
    Only the distinct-material-alternative check forgets names of kinds.
    Relation IDs and all operative anchors remain; no inferred homology.
    """
    require(type(open_relations) is bool,'explicit relation grammar required')
    operational={k:v for k,v in edit.items() if k!='account'}
    operational['lineage']=[{k:v for k,v in x.items() if k!='account'} for x in edit['lineage']]
    if open_relations:
        relations=[]
        require(type(edit['relations']) is list and len(edit['relations'])<=32,'bounded relations')
        for row in edit['relations']:
            exact(row,'key kind bearers controllers activities resources')
            require(relation_kind(row['kind']) and all(strings(row[k]) for k in
                ('bearers','controllers','activities','resources')),'invalid relational proposal')
            relations.append(dict(key=row['key'],**{k:sorted(row[k]) for k in
                ('bearers','controllers','activities','resources')}))
        operational['relations']=relations
    for k in ('carry','retire','additions','new_resources','relations','lineage'):
        operational[k]=sorted(operational[k],key=canonical)
    if 'lifecycle' in operational:
        operational['lifecycle']=sorted(({k:v for k,v in x.items() if k!='account'} for x in operational['lifecycle']),key=canonical)
    return key(operational)


def _compile_formations(parent,packet,compiled,*,normalized,frozen,open_relations=False):
    """Reuse one operational distinctness court, independent of association count."""
    rows=packet['formations'];require(type(rows) is list and 2<=len(rows)<=8,'plural formations required')
    edits={}
    for row in rows:
        exact(row,'name edit')
        n=row['name']
        require(type(n) is str and n and n not in edits,'duplicate formation name')
        edits[n]=row['edit']
    if not normalized:
        require(set(edits)=={r['name'] for r in compiled['rivals']},'incomplete material/empirical rival correspondence')
    order=tuple(edits) if normalized else tuple(r['name'] for r in compiled['rivals'])
    signatures=set();formations=[]
    for name in order:
        e=edits[name]
        exact(e,'account carry retire additions new_resources claims trigger relations lineage'+(' lifecycle' if 'lifecycle' in e else ''))
        sig=formation_signature(e,open_relations=open_relations)
        require(sig not in signatures,'semantic relabeling without distinct material edit')
        signatures.add(sig)
        formations.append((name,Proposal(episode_id(parent),canonical(e),'')))
    if not normalized:
        return tuple((name,r['id'],p) for (name,p),r in zip(formations,compiled['rivals'])),(),()
    from B142_FORMATION_ASSOCIATIONS import Association,compile_relation
    by_name={r['name']:r['id'] for r in compiled['rivals']}
    ids=tuple(r['id'] for r in compiled['rivals'])
    by_formation={name:key(p.packet) for name,p in formations}
    raw=packet['associations']
    require(type(raw) is list and len(raw)<=64,'bounded explicit compound association rows')
    edges=[]
    for row in raw:
        exact(row,('rival_id' if frozen else 'rival_name')+' formation_name rationale')
        raw_rival=row['rival_id' if frozen else 'rival_name']
        require(type(raw_rival) is str,'unbound proposed scientific rival identity')
        rid=raw_rival if frozen else by_name.get(raw_rival)
        name=row['formation_name']
        require(type(rid) is str and rid in ids and type(name) is str and name in by_formation
                and type(row['rationale']) is str and row['rationale'].strip()
                and len(row['rationale'].encode('utf-8'))<=4096,'unbound proposed compound association')
        edges.append(Association(rid,by_formation[name],row['rationale'],''))
    edges=tuple(edges)
    # B owns exact pair census and admission logic. Here no edge is admitted.
    compile_relation(ids,tuple(by_formation.values()),edges,(),admitted=())
    return (),tuple(formations),edges


def _originate(study,parent,field,proposer,*,scan_budget=24,max_signals=12,bridge_budget=8,
               history=None,cell_budget=8192,timeout_ms=2000,_material_context=None,normalized=False,
               conceptual=False):
    """One guarded callback receives real retained empirical configurations AND
    the material/relational history. The two channels remain distinct.
    """
    from B125_SEMANTIC_ORIGINATION import read_cut, originate as scan, compile_rivals, encode
    from B126_SEMANTIC_CONTINUATION import _guarded_callback,adjudicate
    from B135_FROZEN_RESEARCH import reopen
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    require(integer(max_signals) and 1<=max_signals<=32 and integer(scan_budget) and 1<=scan_budget<=256,'bounded signal context')
    cut=read_cut(study)
    require(integer(bridge_budget) and bridge_budget<=256,'bounded bridge inquiry')
    from C157_CONCEPTUAL_FORMATION_CONTEXT import conceptual_context
    frozen=None; assessment=None;concept_context=None
    if history is None:
        discovery=scan(study,budget=scan_budget,bridge_budget=bridge_budget)
        signals=discovery['signals'][:max_signals]
    else:
        discovery,frozen=reopen(study,history,expected_cut=cut['cut'])
        signals=discovery['signals']
        assessment=adjudicate(study,frozen['rivals'],cell_budget=cell_budget,timeout_ms=timeout_ms)
        concept_context=conceptual_context(study,cut,frozen,origin=discovery)
    if not signals:
        raise DiscoveryHold('no qualifying retained empirical configuration')
    prompt,material_context=_prompt(cut,parent,field,discovery,signals,frozen,assessment,_material_context,
                                     normalized,conceptual,concept_context,True,True)
    raw=_guarded_callback(study,proposer,prompt)
    model_receipt=receipt_for(proposer,prompt,raw)
    packet=decode(raw)
    if frozen is None:
        exact(packet,'empirical formations'+(' associations' if normalized else ''))
        require(conceptual or 'concepts' not in packet['empirical'],'named conceptual grammar not requested')
        compiled=compile_rivals(packet['empirical'],cut['domains'],signals)
        concept_context=conceptual_context(study,cut,compiled)
    else:
        exact(packet,'formations'+(' associations' if normalized else ''))
        require(reopen(study,history,expected_cut=cut['cut'])==(discovery,frozen),
                'changed scientific lineage during material conjecture')
        compiled=frozen
    rivals,formations,associations=_compile_formations(parent,packet,compiled,normalized=normalized,frozen=frozen is not None,open_relations=True)
    require(read_cut(study)['cut']==cut['cut'],'changed empirical source during joint origination')
    joint=JointProposal(episode_id(parent),cut['cut'],canonical(compiled),canonical(discovery),tuple(rivals),scan_budget,max_signals,bridge_budget=bridge_budget,model_receipt=canonical(model_receipt),material_context=material_context,normalized=normalized,formations=formations,associations=associations,
                        conceptual=conceptual,conceptual_context=encode(concept_context) if concept_context is not None else '',
                        model_response=raw,open_relations=True,joint_relations=True)
    if material_context or joint.model_response:
        _verify_context_receipt(joint,prompt,allow_unattributed=not bool(material_context))
    if joint.model_response:
        _verify_concept_response(joint,parent,compiled,cut['domains'],signals,frozen=frozen is not None)
    return joint

@dataclass(frozen=True)
class MaterialObservation:
    parent_id: str
    kind: str  # closing_stock, lifetime_burden, occurrence, relation_exercised, need_attained
    key: str
    lo: int
    hi: int
    source: str
    correspondence: str  # independent mapping of observed scope/unit/time to modeled quantity
    # Admission of this object never admits a formation or selects a history.

def _value(episode,field,observation):
    k=observation.key
    if observation.kind=='closing_stock':
        return dict(episode.stock).get(k)
    if observation.kind=='lifetime_burden':
        actors={v for a in field.rules.values() for v in (*a.parties,*a.veto,*a.burdens)}
        if k not in actors and k not in dict(episode.lifetime_burdens):return None
        return dict(episode.lifetime_burdens).get(k,0)
    if observation.kind=='occurrence':
        return int(k in episode.schedule) if k in field.rules else None
    if observation.kind=='need_attained':
        return int(k in episode.attained) if any(c[0]==k for c in episode.claims) else None
    if observation.kind=='relation_exercised':
        r=next((r for r in episode.relations if r[0]==k),None)
        if r is None:return None
        return int(set(r[4])<=set(episode.schedule))
    raise DiscoveryHold('unbound material observation kind')

def evaluate_material(episode,field,observations):
    values=tuple(_value(episode,field,o) for o in observations)
    bad=tuple(i for i,(o,v) in enumerate(zip(observations,values)) if v is not None and not o.lo<=v<=o.hi)
    unknown=tuple(i for i,v in enumerate(values) if v is None)
    return ('CONTRADICTED' if bad else 'UNRESOLVED' if unknown else 'COMPATIBLE',values,bad,unknown)

def validate_material_observations(parent_id,observations,admitted):
    observations=tuple(observations)
    require(len(observations)<=128 and len(set(observations))==len(observations),'bounded distinct material observations')
    for o in observations:
        require(type(o) is MaterialObservation and o in admitted and o.parent_id==parent_id
                and o.kind in ('closing_stock','lifetime_burden','occurrence','relation_exercised','need_attained')
                and type(o.key) is str and o.key and integer(o.lo) and integer(o.hi) and o.lo<=o.hi
                and o.source and o.correspondence and (o.kind not in ('occurrence','relation_exercised','need_attained') or o.hi<=1),
                'unadmitted or invalid independent material observation')
    return observations

def material_challenge_rows(material, formation_rows, proposals, recipes, observations):
    """The material court, shared by compound and non-survey entrances."""
    require(len(formation_rows)==len(proposals)==len(recipes),'incomplete material challenge rows')
    formations=[]
    for (name,_),p,recipe in zip(formation_rows,proposals,recipes):
        pid=key(p.packet)
        witnesses=tuple((episode_id(e),evaluate_material(e,f,observations))
                        for e,f in material.episodes if e.assumption_ids[-1]==pid)
        labels={v[0] for _,v in witnesses}
        status=('UNSEARCHED' if material.state!='COMPLETE_BOUNDED_MODELED_SUCCESSORS'
                else 'TRIGGER_NOT_SATISFIED' if (pid,'TRIGGER_NOT_SATISFIED') in material.held
                else 'NO_FEASIBLE_SUCCESSOR_IN_BOUNDED_MODEL' if not witnesses
                else 'COMPATIBLE_WITNESS' if 'COMPATIBLE' in labels and observations
                else 'NO_INDEPENDENT_MATERIAL_CHALLENGE' if not observations
                else 'UNRESOLVED_MATERIAL_CORRESPONDENCE' if 'UNRESOLVED' in labels
                else 'MATERIAL_PREDICTION_CONTRADICTED')
        formations.append(dict(name=name,material_id=pid,material=status,recipe=recipe,witnesses=witnesses))
    return tuple(formations)

def screen(study,parent,field,joint,proposals,*,admitted,observations=(),
           schedule_budget=4096,authorized_offers=(),cell_budget=8192,timeout_ms=2000,
           access_plans=None,role_budget=4096,access_case_budget=4096,recipe_plans=None,history=None,
           _material_context=None,accepted_associations=None):
    """Read both courts on the same named rival without converting one into the other.
    Returns all material alternatives, including contradicted/held ones.
    """
    from B125_SEMANTIC_ORIGINATION import read_cut,compile_rivals,originate as scan,encode
    from B126_SEMANTIC_CONTINUATION import adjudicate
    require(type(joint) is JointProposal and joint in admitted and joint.parent_id==episode_id(parent),
            'unadmitted compound model')
    require(joint.material_context==('' if _material_context is None else encode(_material_context)),
            'changed historical material challenge context')
    cut=read_cut(study)
    require(cut['cut']==joint.empirical_cut,'new empirical cut requires explicit re-origination/re-admission')
    formation_rows=_formation_rows(joint)
    require(type(proposals) is tuple and 2<=len(proposals)==len(formation_rows)<=8
            and len({name for name,_ in formation_rows})==len(formation_rows)
            and len({p.packet for _,p in formation_rows})==len(formation_rows),'incomplete model admission')
    for (_,candidate),accepted in zip(formation_rows,proposals):
        require(type(accepted) is Proposal and accepted in admitted and accepted.warrant
                and accepted.parent_id==candidate.parent_id and accepted.packet==candidate.packet,
                'changed material proposal at admission')
    observations=validate_material_observations(joint.parent_id,observations,admitted)
    empirical=decode(joint.empirical_packet)
    origin=decode(joint.discovery)
    require(integer(joint.scan_budget) and 1<=joint.scan_budget<=256 and integer(joint.max_signals)
            and 1<=joint.max_signals<=32 and integer(joint.bridge_budget) and joint.bridge_budget<=256,
            'invalid original scan bounds')
    if origin.get('kind')=='FROZEN_CONTINUING_RESEARCH':
        from B135_FROZEN_RESEARCH import reopen
        current_origin,current_rivals=reopen(study,history,expected_cut=cut['cut'])
        require(canonical(current_origin)==joint.discovery and current_rivals==empirical,
                'changed frozen scientific lineage or active rivals')
        signals=origin['signals']
    else:
        require(history is None,'fresh joint cannot be rebound to another scientific history')
        require(canonical(scan(study,budget=joint.scan_budget,bridge_budget=joint.bridge_budget))==joint.discovery,'forged or changed discovery evidence')
        signals=origin['signals'][:joint.max_signals]
    require(origin['cut']==cut['cut'],'stale empirical origins')
    if joint.normalized:
        accepted_associations=() if accepted_associations is None else accepted_associations
        relation=_relation(joint,empirical,proposals,accepted_associations,admitted)
    else:
        require(accepted_associations is None and
                [(r['name'],r['id']) for r in empirical['rivals']]==[(n,i) for n,i,_ in joint.rivals],
                'stale empirical rivals or unexpected association admission')
        relation=None
    # Reuse B125/B144 for the exact original consequences AND their names.
    from C157_CONCEPTUAL_FORMATION_CONTEXT import recompile,conceptual_context
    frozen_origin=origin.get('kind')=='FROZEN_CONTINUING_RESEARCH'
    require(type(joint.conceptual) is bool and (frozen_origin or joint.conceptual or 'concepts' not in empirical),
            'invalid named conceptual grammar')
    # B135 already performed B147 exact reconstruction on the live frozen
    # packet; fresh packets use the same shared compiler directly.
    if not frozen_origin:recompile(empirical,cut['domains'],signals)
    concept_context=conceptual_context(study,cut,empirical,origin=origin if frozen_origin else None)
    require(joint.conceptual_context==(encode(concept_context) if concept_context is not None else ''),
            'changed local conceptual definition or diagnostic context')
    a=adjudicate(study,empirical['rivals'],authorized_offers=authorized_offers,
                 cell_budget=cell_budget,timeout_ms=timeout_ms)
    require(type(joint.open_relations) is bool and type(joint.joint_relations) is bool
            and (not joint.joint_relations or joint.open_relations),'explicit relation grammar required')
    response_required=joint.open_relations or joint.conceptual or concept_context is not None
    require(type(joint.model_response) is str and bool(joint.model_response)==response_required,
            'missing or unexpected concept-bearing response')
    if _material_context is not None or response_required:
        # C141 uses frozen science and exactly the original no-offer
        # assessment in its prompt. Later offers do not rewrite it.
        require(_material_context is None or frozen_origin,
                'historical material context requires frozen scientific rivals')
        assessment=(a if not authorized_offers else adjudicate(study,empirical['rivals'],
                    cell_budget=cell_budget,timeout_ms=timeout_ms)) if frozen_origin else None
        prompt,context=_prompt(cut,parent,field,origin,signals,empirical if frozen_origin else None,
                               assessment,_material_context,joint.normalized,joint.conceptual,
                               concept_context if frozen_origin else None,joint.open_relations,joint.joint_relations)
        require(context==joint.material_context,'changed historical material prompt context')
        _verify_context_receipt(joint,prompt,allow_unattributed=_material_context is None)
    if response_required:
        _verify_concept_response(joint,parent,empirical,cut['domains'],signals,frozen=frozen_origin)
    if access_plans is None:
        material=advance(parent,field,proposals,admitted=admitted,schedule_budget=schedule_budget)
    else:
        from C121_FORMATION_ACCESS import advance as access_advance
        material=access_advance(parent,field,proposals,admitted=admitted,access_plans=access_plans,
            schedule_budget=schedule_budget,role_budget=role_budget,case_budget=access_case_budget)
    if recipe_plans is None:
        recipes=(None,)*len(proposals)
    else:
        from C123_FORMATION_RECIPES import read as recipe_read
        require(type(recipe_plans) is tuple and len(recipe_plans)==len(proposals),'incomplete gross recipe challenge')
        recipes=tuple(recipe_read(parent,field,p,plan,admitted=admitted) for p,plan in zip(proposals,recipe_plans))
    scientific={r['id']:r for r in a['rivals']}
    require(set(scientific)=={r['id'] for r in empirical['rivals']},'changed scientific account family')
    formations=material_challenge_rows(material,formation_rows,proposals,recipes,observations)
    if relation is None:
        # Historical exact one-to-one return shape retained.
        report=tuple(dict(row,empirical_id=rid,empirical=scientific[rid],
                         joint=compound_status(scientific[rid]['status'],row['material'],row['recipe']))
                     for row,(_,rid,_) in zip(formations,joint.rivals))
        normalized_report={}
    else:
        report=()
        normalized_report=dict(formations=formations,relation=relation,
                               accounts=_account_reports(relation,formations,scientific))
    require(read_cut(study)['cut']==cut['cut'] and joint in admitted and all(o in admitted for o in observations),
            'source or material receipt revoked')
    if relation is not None:
        require(_relation(joint,empirical,proposals,accepted_associations,admitted)==relation,
                'changed scoped compound association admission')
    if origin.get('kind')=='FROZEN_CONTINUING_RESEARCH':
        require(reopen(study,history,expected_cut=cut['cut'])==(origin,empirical),'scientific lineage changed during compound challenge')
    return dict(cut=cut['cut'],empirical=a,material=material,observations=observations,rivals=tuple(report),
                model_receipt=decode(joint.model_receipt) if joint.model_receipt else None,
                scientific_history_record=origin.get('record_id'),
                selected=None,probability=None,actual_history=None,**normalized_report,
                **({'conceptual_context':concept_context} if concept_context is not None else {}))


def _account_reports(relation,formations,scientific):
    """Exactly one account verdict per admitted edge; physical rows shared."""
    by_material={f['material_id']:f for f in formations}
    require(len(by_material)==len(formations),'duplicate physical formation report')
    return tuple(dict(association=e,empirical_id=e.rival_id,material_id=e.material_id,
                      empirical=scientific[e.rival_id],
                      joint=compound_status(scientific[e.rival_id]['status'],
                              by_material[e.material_id]['material'],by_material[e.material_id]['recipe']))
                 for e in relation.edges)


def compound_status(empirical_status,material_status,recipe):
    return ('COMPOUND_ACCOUNT_CONTRADICTED' if empirical_status=='PREDICTION_CONTRADICTED'
            or material_status in ('MATERIAL_PREDICTION_CONTRADICTED','NO_FEASIBLE_SUCCESSOR_IN_BOUNDED_MODEL')
            or (recipe is not None and recipe.state=='MAPPED_RECIPE_CONTRADICTED')
            else 'COMPOUND_ACCOUNT_NOT_ESTABLISHED')

def reassess(old_study,new_study,parent,field,joint,proposals,*,admitted,
             observations=(),access_plans=None,recipe_plans=None,
             schedule_budget=4096,role_budget=4096,access_case_budget=4096,
             authorized_offers=(),cell_budget=8192,timeout_ms=2000,history=None,_material_context=None,
             accepted_associations=None):
    """Retest the exact compound conjectures after separately acquired evidence.

    The old actual Study must remain readable: no forged historical scan, no
    auto-transfer to a changed frame. C109 verifies additive evidence; B126
    reopens the original semantic rivals under the same meanings and pins.
    The material and recipe worlds are carried from the live old replay, not
    regenerated from survey frequencies. No acquisition or authority implied.
    """
    from C35_TARGET_FAMILY import capture
    from C109_EMPIRICAL_REGENERATION import _addition
    from B125_SEMANTIC_ORIGINATION import read_cut,digest
    from B126_SEMANTIC_CONTINUATION import _reopen,adjudicate
    require(type(admitted) is tuple and old_study is not new_study,
            'separate retained historical and successor study required')
    old_snapshot,new_snapshot=capture(old_study),capture(new_study)
    added=_addition(old_snapshot,new_snapshot)
    old_cut,new_cut=read_cut(old_study),read_cut(new_study)
    require(old_cut['cut']==joint.empirical_cut and new_cut['cut']!=old_cut['cut'],
            'unbound additive compound evidence')
    old_calls,new_calls=old_study.calls,new_study.calls
    baseline=screen(old_study,parent,field,joint,proposals,admitted=admitted,
                    observations=observations,access_plans=access_plans,recipe_plans=recipe_plans,
                    schedule_budget=schedule_budget,role_budget=role_budget,access_case_budget=access_case_budget,
                    authorized_offers=authorized_offers,cell_budget=cell_budget,timeout_ms=timeout_ms,
                    history=history,_material_context=_material_context,accepted_associations=accepted_associations)
    active=decode(joint.empirical_packet)['rivals']
    origin=decode(joint.discovery)
    signals=origin['signals'] if origin.get('kind')=='FROZEN_CONTINUING_RESEARCH' else origin['signals'][:joint.max_signals]
    previous=dict(basis=digest(old_cut['basis']),meanings=old_cut['meanings'],
                  source_pin_ids=[digest(p) for p in old_cut['pins']],active=active,active_signals=signals)
    reopened,grounds=_reopen(new_study,previous,new_cut)
    require(reopened==active and grounds==signals,'changed material rival scientific binding')
    assessment=adjudicate(new_study,reopened,authorized_offers=authorized_offers,
                          cell_budget=cell_budget,timeout_ms=timeout_ms)
    scientific={r['id']:r for r in assessment['rivals']}
    require(set(scientific)=={r['id'] for r in baseline['empirical']['rivals']},
            'changed scientific rival identity')
    rows=tuple(dict(r,empirical=scientific[r['empirical_id']],
                    joint=compound_status(scientific[r['empirical_id']]['status'],r['material'],r['recipe']))
               for r in baseline['rivals'])
    normalized_report=({'accounts':_account_reports(baseline['relation'],baseline['formations'],scientific)}
                       if joint.normalized else {})
    if baseline.get('conceptual_context') is not None:
        from C157_CONCEPTUAL_FORMATION_CONTEXT import recompile,conceptual_context
        packet=recompile(decode(joint.empirical_packet),new_cut['domains'],signals)
        current=conceptual_context(new_study,new_cut,packet)
        require(current is not None and all(current[k]==baseline['conceptual_context'][k]
                for k in ('reason','definitions','uses','grade')),'changed conceptual definition during additive read')
        normalized_report['conceptual_context']=current
    require(capture(old_study)==old_snapshot and capture(new_study)==new_snapshot
            and read_cut(old_study)['cut']==old_cut['cut'] and read_cut(new_study)['cut']==new_cut['cut']
            and (old_study.calls,new_study.calls)==(old_calls,new_calls),
            'changed source or implicit acquisition during compound reassessment')
    if origin.get('kind')=='FROZEN_CONTINUING_RESEARCH':
        from B135_FROZEN_RESEARCH import reopen
        require(reopen(old_study,history,expected_cut=old_cut['cut'])==(origin,decode(joint.empirical_packet)),
                'changed frozen scientific lineage during additive reassessment')
    return dict(before=baseline,after=dict(baseline,cut=new_cut['cut'],empirical=assessment,rivals=rows,**normalized_report),
                added=added,material_witness_ids=tuple(episode_id(e) for e,f in baseline['material'].episodes),
                grade='ADDITIVE_EMPIRICAL_REASSESSMENT__MATERIAL_CONSTITUTION_UNCHANGED',
                selected=None,probability=None,actual_history=None)
