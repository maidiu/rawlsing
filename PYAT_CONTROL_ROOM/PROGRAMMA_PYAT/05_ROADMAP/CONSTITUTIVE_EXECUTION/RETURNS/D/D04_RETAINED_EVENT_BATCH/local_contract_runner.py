"""Local-only contract harness: not actual MASTRA, solver or incumbent tests."""
import sys, types
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Hashable
from pathlib import Path
import importlib.util
p=Path(__file__).parent
mastra=types.ModuleType('mastra'); mastra.__path__=[]; sys.modules['mastra']=mastra
fam=types.ModuleType('mastra.families'); sys.modules[fam.__name__]=fam
@dataclass(frozen=True)
class Basis:
    target:str; time:str; measure:str; alignment:str; frame:tuple[str,int]|None=None
@dataclass(frozen=True)
class Event:
    axes:tuple[str,...]; cells:frozenset[tuple[Hashable,...]]
def match(**values): return Event(tuple(values),frozenset([tuple(values.values())]))
@dataclass(frozen=True)
class Bound:
    basis:Basis; source:str; event:Event; lo:F; hi:F; given:Event=match()
@dataclass(frozen=True)
class Range:
    lower:F|None; upper:F|None; may_be_undefined:bool; witnesses:tuple; cells:int; sources:tuple
class Held(RuntimeError): pass
class Inconsistent(ValueError): pass
def identify(*args,**kwargs): raise AssertionError('actual solver not installed')
for name in ('Basis','Event','Bound','Range','Held','Inconsistent','identify','match'):
    setattr(fam,name,globals()[name])
spec=importlib.util.spec_from_file_location('mastra.event_batch',p/'event_batch.py'); mod=importlib.util.module_from_spec(spec); sys.modules[spec.name]=mod; spec.loader.exec_module(mod)
import pytest
raise SystemExit(pytest.main([str(p/'test_event_batch.py'),'-q','-s','-k','not real_retained_owner']))
