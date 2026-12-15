"""Actual MASTRA A24/D08 boundary comparison; authored, not locally executed."""
from pathlib import Path
import importlib.util
import sys
import pytest
from test_actual_shared_read import semantic
import test_actual_history_recipient as original


@pytest.mark.parametrize("mode",["ALIGNED","OPPOSED"])
def test_actual_snapshot_parity(tmp_path,monkeypatch,mode):
    # Original A24 history source saved beside candidate under this filename.
    spec=importlib.util.spec_from_file_location("d08_history_preimage",Path(__file__).with_name("history_preimage.py"))
    baseline=importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules,spec.name,baseline)
    spec.loader.exec_module(baseline)
    from history_recipient import read_history
    from mastra.families import Held
    def compare(s,*a,**kw):
        evidence=s.evidence
        reads=[]
        def counted():
            reads.append(1)
            return evidence()
        with monkeypatch.context() as p:
            p.setattr(s,"evidence",counted)
            try:
                old=baseline.read_history(s,*a,batch=True,**kw)
            except Held:
                with pytest.raises(Held):
                    read_history(s,*a,batch=True,**kw)
                raise
            assert len(reads)==4
            reads.clear()
            new=read_history(s,*a,batch=True,**kw)
            assert len(reads)==2
            assert semantic(old)==semantic(new)
            return new
    monkeypatch.setattr(original,"read_history",compare)
    original.test_history_recipient_actual(tmp_path,mode)
