"""Component court for the existing composition joint; controlled scope and motif ports."""
import unittest
from copy import deepcopy
from um_sorok_organism.constitution import _joint_qualified_recruitment as join


def edges(*pairs):return [{'source':s,'target':t} for s,t in pairs]


def read(seed,forms,positive=(),negative=(),dependency=None,world=True,motifs=()):
    dependency=dependency or {}
    def project(active,inhibited):
        return {'recruitment_candidates':[
            {'target_form':target,'motif_ref':str(i),'source_form_refs':sorted(sources),
             'suppressed_source_refs':sorted(sources&inhibited)}
            for i,(sources,target) in enumerate(motifs)
            if sources<=active|inhibited and sources&active]}
    def available(support):
        return {d for d,p in dependency.items() if world and p in support}
    return join(seed,forms,positive,negative,project,dependency,available)


class JointRecruitment(unittest.TestCase):
    def test_legacy_acyclic_and_cycle(self):
        a,_,v,p,_,u,r=read({'a','b','c'},{'a','b','c'},negative=edges(('a','b'),('b','c')))
        self.assertEqual((a,v,p,u,r),({'a','c'},{'b'},{'a','b','c'},set(),False))
        a,_,v,_,_,_,_=read({'a','b'},{'a','b'},negative=edges(('a','b'),('b','a')))
        self.assertEqual((a,v),(set(),{'a','b'}))

    def test_indirect_support_and_world_are_separate(self):
        seed={'a'};forms={'a','p','d','t'};pos=edges(('a','p'),('d','t'))
        dep={'d':'p'};before=deepcopy((seed,forms,pos,dep))
        self.assertEqual(read(seed,forms,pos,dependency=dep)[0],forms)
        self.assertEqual(read(seed,forms,pos,dependency=dep,world=False)[0],{'a','p'})
        self.assertEqual(read(seed,forms,edges(('d','t')),dependency=dep)[0],{'a'})
        self.assertEqual((seed,forms,pos,dep),before)

    def test_motif_recruited_support_is_not_direct(self):
        a,r,_,_,direct,u,_=read({'a','b'},{'a','b','p','d','t'},positive=edges(('d','t')),
            dependency={'d':'p'},motifs=[({'a','b'},'p')])
        self.assertEqual(a,{'a','b','p','d','t'});self.assertEqual(u,set())
        self.assertIn('p',r);self.assertNotIn('p',direct);self.assertNotIn('d',direct)

    def test_no_bootstrap_through_links_or_motifs(self):
        for pos,motifs in [(edges(('a','d'),('d','p')),()),
                           (edges(('a','d')),[({'a','d'},'p')])]:
            a,_,v,p,_,u,_=read({'a','d'},{'a','d','p'},pos,dependency={'d':'p'},motifs=motifs)
            self.assertEqual((a,v,p,u),({'a'},set(),{'a'},{'d'}))

    def test_dependency_loss_releases_spurious_veto(self):
        a,_,v,p,_,u,r=read({'x','p','q'},{'x','p','q','d'},negative=edges(('x','p'),('d','q')),
                            dependency={'d':'p'})
        self.assertEqual((a,v,p,u,r),({'x','q'},{'p'},{'x','p','q','d'},{'d'},False))

    def test_reached_inhibited_dependent_can_still_mediate(self):
        a,r,v,_,_,u,_=read({'p','x'},{'p','x','d','t'},negative=edges(('x','d')),
            dependency={'d':'p'},motifs=[({'d','p'},'t')])
        self.assertEqual((a,v,u),({'p','x','t'},{'d'},set()))
        self.assertEqual(r['t']['suppressed_source_refs'],['d'])

    def test_oscillating_dependency_is_not_a_winner(self):
        a,_,v,_,_,u,r=read({'p'},{'p','d'},negative=edges(('d','p')),dependency={'d':'p'})
        self.assertEqual((a,v,u,r),(set(),{'p'},{'d'},True))

    def test_qualification_cannot_be_overridden_by_dependency(self):
        a,_,v,_,_,u,_=read({'p'},{'p'},positive=edges(('p','d')),dependency={'d':'p'})
        self.assertEqual((a,v,u),({'p'},set(),set()))


if __name__=='__main__':unittest.main()
