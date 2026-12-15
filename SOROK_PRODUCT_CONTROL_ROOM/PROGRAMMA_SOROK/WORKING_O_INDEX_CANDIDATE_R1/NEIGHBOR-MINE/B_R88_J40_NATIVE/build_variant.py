"""Disposable optional cue reconstitution on the already bounded relocation offer."""
from pathlib import Path
import shutil,hashlib,sys
root=Path(__file__).resolve().parent;src=Path(sys.argv[1]).resolve();dst=root/'source'
if dst==src:raise ValueError('owner checkout forbidden')
if not dst.exists():shutil.copytree(src,dst)
p=dst/'um_sorok_organism'/'relational_metabolism.py';s=p.read_text();sha=hashlib.sha1(f'blob {len(s.encode())}\0'.encode()+s.encode()).hexdigest()
if sha!='9329989a2d8cc965bd1854691bee7fa79928e8d4':raise ValueError(('not J37 variant',sha))
helper='''def _care_relocation_received_cue_basis(actor,effective,basis):
    """Optional local solicitation from two exact received own-feed signs.

    Preserve original acquisition; no new world rights or automatic meaning.
    The existing relocation basis already binds both material receipts/paths.
    """
    if basis is None or 'new_locations' not in basis:return None
    source=basis.get('source',{})
    if source.get('source_kind')!='TWO_OWN_SELECTED_LOCAL_HELD_FEEDS':return None
    witnesses=[]
    for name in ('first_local_source','later_local_source'):
        receipt=source[name]['feeding'];ev=receipt['event_ref'];ref=receipt['received_action_sign_ref']
        paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==ev]
        if len(paths)!=1 or digest(paths[0])!=source[name]['path_digest']:return None
        rows=[x for x in paths[0].get('lived_affect_signs_analytic_only',[])
              if x.get('ref')==ref and x.get('kind')=='performed_feed'
              and x.get('source_actor')==actor['id'] and 'material_food_given' in x.get('tags',[])]
        if len(rows)!=1:return None
        witnesses.append({'event_ref':ev,'received_sign':copy(rows[0])})
    if len({x['event_ref'] for x in witnesses})!=2:return None
    terms=['material_food_given']
    if effective.get('cue_terms')==terms:return None
    return {**copy(basis),'cue_reconstitution':{'previous_cue_terms':copy(effective.get('cue_terms',[])),
             'new_cue_terms':terms,'two_received_local_signs':witnesses,
             'no_new_world_right_or_automatic_motive':True}}


'''
marker='def _refunction_offer_basis(actor, raw, effective, event, ex, last, prior_digest, target):'
if s.count(marker)!=1:raise ValueError('helper anchor drift')
s=s.replace(marker,helper+marker,1)
old="            if expected is None or b!=expected:return None\n            h=r.get('interpretive_hypothesis_not_causal_truth')"
new="            if 'cue_reconstitution' in b:\n                expected=_care_relocation_received_cue_basis(actor,effective,expected)\n            if expected is None or b!=expected:return None\n            h=r.get('interpretive_hypothesis_not_causal_truth')"
if s.count(old)!=1:raise ValueError('replay anchor drift')
s=s.replace(old,new)
old="                effective['witnessed_source_actor_ref']=b['new_witnessed_source_actor_ref']\n        else:"
new="                effective['witnessed_source_actor_ref']=b['new_witnessed_source_actor_ref']\n            if 'cue_reconstitution' in b:\n                effective['cue_terms']=copy(b['cue_reconstitution']['new_cue_terms'])\n        else:"
if s.count(old)!=1:raise ValueError('projection anchor drift')
s=s.replace(old,new)
old="                    out.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':m['id'],\n                                'care_authority_refunction_basis':b,'semantic_hypothesis_required_or_abstain':True})\n            continue"
new="                    out.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':m['id'],\n                                'care_authority_refunction_basis':b,'semantic_hypothesis_required_or_abstain':True})\n                    local=_care_relocation_received_cue_basis(actor,m,b)\n                    if local is not None:\n                        out.append({'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':m['id'],\n                                    'care_authority_refunction_basis':local,'semantic_hypothesis_required_or_abstain':True})\n            continue"
if s.count(old)!=1:raise ValueError('offer anchor drift')
p.write_text(s.replace(old,new))
