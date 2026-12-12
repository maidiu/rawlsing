"""Stage the exact historical inputs consumed by the declared R87 full-slice court.
No selected package, source authority, or graph mutation. Existing derivation validates
the B13 archive and the historical source/version pins after this acquisition.
"""
import hashlib,json,sys
from pathlib import Path
PINS={
  "routine_spec_pins.json": "65ded53370f119a8678b9434fffbf22d337fe9c8",
  "routine_residuals.json": "d08cb20d214e55f90c1d1643ced15ffe7ba3496a",
  "b13_receive_lock.json": "880a67d0e9f9b1c2ad0d5c82685a884bcafd752d",
  "visitor_spec_pins.json": "d960e83b14544edbed5352c087ce8cd734131a4e",
  "visitor_residuals.json": "71930f31f413888e99ffcde2277b73bedf7ecf4c",
  "probe_visitor_mediation.py": "1052b1fccc22fe97a178370d61747328f099124f",
  "visitor_mediation_probe_receipt.json": "2d1b760db587a38a9e67e497547010513e1a5b34",
  "generative_spec_pins.json": "81572be0f9a8bfea22db9786c79d1504c2502738",
  "generative_residuals.json": "d6852a1dfa2614a092a7b97717b5a4743e1d6ee7",
  "probe_generative_afterlife.py": "e22341057eacf8ecb241a02aa86374933cf04e98",
  "generative_probe_receipt.json": "49671f3a32be45963b5a5e524bcd049e8e70a4b0",
  "NEIGHBOR_MINE_B13_EVIDENCE.zip": "eff77698e21dc73161bf4c5b3ea8bb98eeb35951"
}
def need(x,msg):
    if not x:raise ValueError(msg)
def gitblob(b):
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def main():
    source,bundle=map(Path,sys.argv[1:3])
    staged={}
    for n,h in PINS.items():
        b=(source/n).read_bytes();need(gitblob(b)==h,"FRESH_HISTORICAL_INPUT_PIN:"+n)
        target=bundle/n
        need(not target.exists() or target.read_bytes()==b,"FRESH_INPUT_COLLISION:"+n)
        staged[n]=b
    b13=json.loads(staged["b13_receive_lock.json"])
    a=staged[b13["archive_name"]]
    need(len(a)==b13["archive_bytes"] and hashlib.sha256(a).hexdigest()==b13["archive_sha256"],"B13_ARCHIVE_PIN")
    for n,b in staged.items():(bundle/n).write_bytes(b)
    print("FRESH_R87_INPUTS_STAGED",len(staged),"NOT_A_DERIVATION_PASS")
if __name__=="__main__":main()
