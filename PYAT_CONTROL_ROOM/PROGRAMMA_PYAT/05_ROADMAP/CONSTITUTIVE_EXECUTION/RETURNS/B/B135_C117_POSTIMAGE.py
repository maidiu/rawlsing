"""C117: join semantic formation abduction to actual B125/B126 science.
Independent material challenge is a second evidential channel, never a survey proxy.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import (
    Proposal, episode_id, view, canonical, decode, key, exact, require, integer, advance)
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
    model_receipt: str = ''  # canonical callback receipt; never scientific authority

def originate(study,parent,field,proposer,*,scan_budget=24,max_signals=12,
              history=None,cell_budget=8192,timeout_ms=2000):
    """One guarded callback receives real retained empirical configurations AND
    the material/relational history. The two channels remain distinct.
    """
    from B125_SEMANTIC_ORIGINATION import read_cut, originate as scan, compile_rivals, encode
    from B126_SEMANTIC_CONTINUATION import _guarded_callback,adjudicate
    from B135_FROZEN_RESEARCH import reopen
    from B133_SEMANTIC_MODEL_PROPOSER import receipt_for
    require(integer(max_signals) and 1<=max_signals<=32 and integer(scan_budget) and 1<=scan_budget<=256,'bounded signal context')
    cut=read_cut(study)
    frozen=None; assessment=None
    if history is None:
        discovery=scan(study,budget=scan_budget)
        signals=discovery['signals'][:max_signals]
    else:
        discovery,frozen=reopen(study,history,expected_cut=cut['cut'])
        signals=discovery['signals']
        assessment=adjudicate(study,frozen['rivals'],cell_budget=cell_budget,timeout_ms=timeout_ms)
    if not signals:
        raise DiscoveryHold('no qualifying retained empirical configuration')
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
    payload['output_contract']=payload['contract']
    prompt=encode(payload)
    raw=_guarded_callback(study,proposer,prompt)
    model_receipt=receipt_for(proposer,prompt,raw)
    packet=decode(raw)
    if frozen is None:
        exact(packet,'empirical formations')
        compiled=compile_rivals(packet['empirical'],cut['domains'],signals)
    else:
        exact(packet,'formations')
        require(reopen(study,history,expected_cut=cut['cut'])==(discovery,frozen),
                'changed scientific lineage during material conjecture')
        compiled=frozen
    rows=packet['formations'];require(type(rows) is list and 2<=len(rows)<=8,'plural formations required')
    edits={}
    for row in rows:
        exact(row,'name edit')
        n=row['name']
        require(type(n) is str and n and n not in edits,'duplicate formation name')
        edits[n]=row['edit']
    require(set(edits)=={r['name'] for r in compiled['rivals']},'incomplete material/empirical rival correspondence')
    signatures=set()
    rivals=[]
    for rival in compiled['rivals']:
        e=edits[rival['name']]
        exact(e,'account carry retire additions new_resources claims trigger relations lineage'+(' lifecycle' if 'lifecycle' in e else ''))
        operational={k:v for k,v in e.items() if k!='account'}
        operational['lineage']=[{k:v for k,v in x.items() if k!='account'} for x in e['lineage']]
        # Ignore description-only variants and top-level list ordering. Physical
        # activity offsets/roles and lineage membership remain operative.
        for k in ('carry','retire','additions','new_resources','relations','lineage'):
            operational[k]=sorted(operational[k],key=canonical)
        if 'lifecycle' in operational:
            operational['lifecycle']=sorted(({k:v for k,v in x.items() if k!='account'} for x in operational['lifecycle']),key=canonical)
        sig=key(operational)
        require(sig not in signatures,'semantic relabeling without distinct material edit')
        signatures.add(sig)
        rivals.append((rival['name'],rival['id'],Proposal(episode_id(parent),canonical(e),'')))
    require(read_cut(study)['cut']==cut['cut'],'changed empirical source during joint origination')
    return JointProposal(episode_id(parent),cut['cut'],canonical(compiled),canonical(discovery),tuple(rivals),scan_budget,max_signals,model_receipt=canonical(model_receipt))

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

def screen(study,parent,field,joint,proposals,*,admitted,observations=(),
           schedule_budget=4096,authorized_offers=(),cell_budget=8192,timeout_ms=2000,
           access_plans=None,role_budget=4096,access_case_budget=4096,recipe_plans=None,history=None):
    """Read both courts on the same named rival without converting one into the other.
    Returns all material alternatives, including contradicted/held ones.
    """
    from B125_SEMANTIC_ORIGINATION import read_cut,compile_rivals,originate as scan
    from B126_SEMANTIC_CONTINUATION import adjudicate
    require(type(joint) is JointProposal and joint in admitted and joint.parent_id==episode_id(parent),
            'unadmitted compound model')
    cut=read_cut(study)
    require(cut['cut']==joint.empirical_cut,'new empirical cut requires explicit re-origination/re-admission')
    require(type(proposals) is tuple and len(proposals)==len(joint.rivals),'incomplete model admission')
    for (_,_,candidate),accepted in zip(joint.rivals,proposals):
        require(type(accepted) is Proposal and accepted in admitted and accepted.warrant
                and accepted.parent_id==candidate.parent_id and accepted.packet==candidate.packet,
                'changed material proposal at admission')
    observations=tuple(observations)
    require(len(observations)<=128 and len(set(observations))==len(observations),'bounded distinct material observations')
    for o in observations:
        require(type(o) is MaterialObservation and o in admitted and o.parent_id==joint.parent_id
                and o.kind in ('closing_stock','lifetime_burden','occurrence','relation_exercised','need_attained')
                and type(o.key) is str and o.key and integer(o.lo) and integer(o.hi) and o.lo<=o.hi
                and o.source and o.correspondence and (o.kind not in ('occurrence','relation_exercised','need_attained') or o.hi<=1),
                'unadmitted or invalid independent material observation')
    empirical=decode(joint.empirical_packet)
    origin=decode(joint.discovery)
    require(integer(joint.scan_budget) and 1<=joint.scan_budget<=256 and integer(joint.max_signals)
            and 1<=joint.max_signals<=32,'invalid original scan bounds')
    if origin.get('kind')=='FROZEN_CONTINUING_RESEARCH':
        from B135_FROZEN_RESEARCH import reopen
        current_origin,current_rivals=reopen(study,history,expected_cut=cut['cut'])
        require(canonical(current_origin)==joint.discovery and current_rivals==empirical,
                'changed frozen scientific lineage or active rivals')
        signals=origin['signals']
    else:
        require(history is None,'fresh joint cannot be rebound to another scientific history')
        require(canonical(scan(study,budget=joint.scan_budget))==joint.discovery,'forged or changed discovery evidence')
        signals=origin['signals'][:joint.max_signals]
    require(origin['cut']==cut['cut'] and [(r['name'],r['id']) for r in empirical['rivals']]==[(n,i) for n,i,_ in joint.rivals],
            'stale empirical rivals or origins')
    # Recompile the original claims, not trusting caller-supplied rival hashes.
    reconstructed={'reason':empirical['reason'],'rivals':[
        {k:v for k,v in r.items() if k not in ('id','operational_signature')} for r in empirical['rivals']]}
    require(compile_rivals(reconstructed,cut['domains'],signals)==empirical,
            'changed compiled scientific proposal')
    a=adjudicate(study,empirical['rivals'],authorized_offers=authorized_offers,
                 cell_budget=cell_budget,timeout_ms=timeout_ms)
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
    report=[]
    scientific={r['id']:r for r in a['rivals']}
    for (name,rid,_),p,recipe in zip(joint.rivals,proposals,recipes):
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
        empirical_status=scientific[rid]['status']
        # This is a judgment about the conjunction, NOT elimination of a
        # possible institution or a scientific causal determination.
        joint_status=('COMPOUND_ACCOUNT_CONTRADICTED' if empirical_status=='PREDICTION_CONTRADICTED'
                      or status in ('MATERIAL_PREDICTION_CONTRADICTED','NO_FEASIBLE_SUCCESSOR_IN_BOUNDED_MODEL')
                      or (recipe is not None and recipe.state=='MAPPED_RECIPE_CONTRADICTED')
                      else 'COMPOUND_ACCOUNT_NOT_ESTABLISHED')
        report.append(dict(name=name,empirical_id=rid,material_id=pid,empirical=scientific[rid],
                           material=status,recipe=recipe,joint=joint_status,witnesses=witnesses))
    require(read_cut(study)['cut']==cut['cut'] and joint in admitted and all(o in admitted for o in observations),
            'source or material receipt revoked')
    if origin.get('kind')=='FROZEN_CONTINUING_RESEARCH':
        require(reopen(study,history,expected_cut=cut['cut'])==(origin,empirical),'scientific lineage changed during compound challenge')
    return dict(cut=cut['cut'],empirical=a,material=material,observations=observations,rivals=tuple(report),
                model_receipt=decode(joint.model_receipt) if joint.model_receipt else None,
                scientific_history_record=origin.get('record_id'),
                selected=None,probability=None,actual_history=None)
