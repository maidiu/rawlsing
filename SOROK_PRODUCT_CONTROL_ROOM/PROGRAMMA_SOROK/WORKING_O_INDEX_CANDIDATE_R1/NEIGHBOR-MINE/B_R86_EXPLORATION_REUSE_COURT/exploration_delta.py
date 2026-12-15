"""Sourcewise M1 584c8ce exploration-only delta on authenticated detached C final.
Does not receive other M1 f785 changes. Exact helper and hunk from donor.
"""
from pathlib import Path
import hashlib
root=Path(__file__).with_name('explore_source')/'um_sorok_organism'
helper='''def prior_unpurposed_bodily_exploration(actor,location,as_of):
    """A still available bodily operation need not acquire a project.

    This reader is intentionally local and actor-owned. Reuse the actual
    independent preproject-exercise witness; no dose, purpose, event,
    skill, joint intent or worldly permission is added by this read.
    """
    rows=[]
    if actor.get('role')!='child' or type(as_of) is not int:return None
    for row in actor.get('power_exercises',[]):
        if row.get('operation')!='PRACTICE':continue
        basis=preproject_exercise_basis(actor,'PRACTICE',location,row.get('id'),as_of)
        if basis is None:continue
        # A body record alone is not the personally performed course.
        from .historical_formation import _receiving_exercise
        ep=_receiving_exercise(actor,basis.get('event_ref'),basis.get('experience_ref'))
        if (not ep or ep.get('actor_felt_attempt')!='PRACTICE' or ep.get('location')!=location
                or ep.get('clock')!=basis.get('event_clock') or ep.get('selected_project_refs')!=[]
                or ep.get('selected_addressed_party_ref') is not None):continue
        rows.append((basis,ep))
    if not rows:return None
    basis,ep=max(rows,key=lambda p:(p[0]['event_clock'],p[0]['id']))
    return {'exercise_ref':basis['id'],'episode_ref':ep['id'],'event_ref':ep['event_ref'],
            'experience_ref':ep['experience_ref'],'location':location,
            'not_a_motive_or_new_means_or_world_permission':True}


'''
hunk='''    # Declining semantic acquisition must not extinguish the immature
    # organism's opportunity to explore its own body. An earlier genuinely
    # selected local exercise, present site access and body eligibility can
    # leave a further unpurposed act possible. Acquired opposition still
    # passes through the same downstream psychodynamics before selection.
    if (constitution.role=='child' and 'PRACTICE' not in actions
            and 'SITE_ACCESS' in access.affordances and eligible(constitution.body,'PRACTICE')[0]):
        from .mediated_efficacy import prior_unpurposed_bodily_exploration
        view={**vars(constitution),'id':constitution.actor}
        earlier=prior_unpurposed_bodily_exploration(view,access.location,access.clock)
        if earlier:
            actions['PRACTICE']={'action':'PRACTICE','score':.025,
                'basis':['ACTUALLY_EXERCISED_PREPROJECT_BODY'],
                'opportunity':'RENEWED_EXPLORATION_NOT_ACQUIRED_PURPOSE',
                'prior_exploration_receipt':earlier}
            candidate_history_refs.update(earlier[k] for k in ('exercise_ref','episode_ref','event_ref','experience_ref'))
'''
def git(b):return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
for name,old,anchor,insert,expected in [('mediated_efficacy.py','e79e5e4ff56f6b22fdbc830d328885848b041e99','def preproject_vocal_basis(',helper,'155f94b785d8cefadb5091a9db2b140a06d09d27'),('constitution.py','b8ad16f6f6191a96b979d40753bd20fb33d92e8a','    # A personally accessible contribution can open a distinct exploratory\n',hunk,None)]:
 p=root/name; b=p.read_bytes()
 if git(b)!=old:raise RuntimeError((name,'wrong input',git(b)))
 s=b.decode();assert s.count(anchor)==1
 s=s.replace(anchor,insert+anchor);b=s.encode()
 if expected and git(b)!=expected:raise RuntimeError((name,git(b),expected))
 p.write_bytes(b);print(name,git(b),hashlib.sha256(b).hexdigest())
print('hunk SHA256',hashlib.sha256(hunk.encode()).hexdigest())
