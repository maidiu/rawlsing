"""H65 exact attention projection, actual ambient and world cue access."""
import unittest
from dataclasses import replace
from copy import deepcopy
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.world import add_cue
from um_sorok_organism.constitution import actor_access,materialize
from um_sorok_organism.attention_field import situate_attention,tied_source_interleave

class FocalTies(unittest.TestCase):
    def test_actual_access_and_projection(self):
        a=adult('a','A');a['body'].update(language=.1,rest=.8,comfort=.8,arousal=.5)
        w=blank_world();w['positions']['a']='home'
        phase={'ticks':6,'light':'lit','sound_path':'audible','ambient_features':[
            {'id':f'sound{i}','modality':'auditory','quality':f'Sound {i}','threshold':.2} for i in range(8)]}
        w['sites']['home']['ordinary_environment']={'source_ref':'weather','origin_clock':0,'phases':[phase,{'ticks':phase['ticks'],'light':'dark','sound_path':'blocked','ambient_features':[]}]}
        notice=add_cue(w,'test_notice',['notice'],'home',description='Notice')['id']
        tool=add_cue(w,'test_tool',['tool'],'home',description='Tool')['id']
        hidden=add_cue(w,'test_private',['private'],'home',private_to='someone_else')['id']
        access=actor_access(a,w);c=materialize(a,w)
        ambient=[q for q in access.cues if q['kind']=='ambient_feature_present']
        other=[q for q in access.cues if q['id'] in (notice,tool)]
        self.assertEqual(len(ambient),8);self.assertEqual(len(other),2)
        self.assertNotIn(hidden,[q['id'] for q in access.cues])
        for order in (ambient+other,other+ambient):
            for ceiling,expected in ((8,2),(5,2),(2,1)):
                with self.subTest(ceiling=ceiling,first=order[0]['kind']):
                    z=situate_attention(c,replace(access,cues=order),ceiling=ceiling)
                    f=z['frame'];selected=set(f['focally_eligible_cue_refs']);omitted=set(f['accessible_but_not_focally_selected_refs'])
                    self.assertEqual(len(selected),ceiling)
                    self.assertEqual(len(selected & {notice,tool}),expected)
                    self.assertEqual(selected|omitted,{q['id'] for q in order})
                    self.assertFalse(selected&omitted)
                    self.assertEqual(selected,{q['id'] for q in z['focus_access'].cues})
        for only in (ambient,other):
            f=situate_attention(c,replace(access,cues=only))['frame']
            self.assertEqual(set(f['focally_eligible_cue_refs']),{q['id'] for q in only})

    def test_strict_order_and_intrafamily_order(self):
        rows=[{'index':i,'rank':rank,'cue':{'id':str(i),'kind':kind}} for i,(rank,kind) in enumerate([
            (1,'ambient_feature_present'),(1,'ambient_feature_present'),(1,'other'),
            (2,'other'),(1,'other'),(0,'ambient_feature_present')])]
        before=deepcopy(rows)
        result=tied_source_interleave(rows,lambda x:-x['rank'])
        self.assertEqual([x['index'] for x in result],[3,0,2,1,4,5])
        self.assertEqual(rows,before)

if __name__=='__main__': unittest.main()
