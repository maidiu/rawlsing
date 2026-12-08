import json
from unittest.mock import patch
from test_h80_m2_released_self_meal import ReleasedOwnMeal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.historical_routine_reorganization import _realized_course
original=ConstitutiveRuntime.background
rows=[]
def observed(self,*args,**kwargs):
    result=original(self,*args,**kwargs)
    actor=self.ledger.actor('mother')[1]
    courses=[(r,q) for p in actor['projects'] for r in p.get('recurrent_routines',[]) if r['operation']=='EAT' for q in r.get('modeled_course_receipts',[])]
    world=self.ledger.world()[1]
    effects=world.get('material_self_meal_periods',[])
    rows.append({'effects':[{k:e.get(k) for k in ('requested_food_units','consumed_food_units','uncovered_food_units','actual_recipient_nutrition_gain')} for e in effects], 'courses':[{'realized_predicate':_realized_course(actor,r,q),'receipt':q} for r,q in courses]})
    return result
with patch.object(ConstitutiveRuntime,'background',observed):
    ReleasedOwnMeal('test_acquired_meal_requires_actual_time_and_food').test_acquired_meal_requires_actual_time_and_food()
assert len(rows)==6
for i in (0,1,2,3):
    assert len(rows[i]['courses'])==1, rows[i]
    assert rows[i]['courses'][0]['realized_predicate'] is True
assert rows[3]['effects'][0]['consumed_food_units']==0
print(json.dumps(rows,sort_keys=True,indent=2))
