# `nahag_r102_collision` — Read-Only Diagnostic (`carbon_unified` vs. `NEIGHBOR-MINE` `NAHAG_R102`)

Read-only executable probe importing unmodified [`../carbon_unified/`](../carbon_unified/README.md) (`312f0ffa65`) and testing it against the 5-arm household reproduction + child reciprocity structure of `NEIGHBOR-MINE` `NAHAG_R102` (`archive/neighbor-mine-portable` @ `3b6e7f3aea`).

See [`../../23_NAHAG_R102_COLLISION_DIAGNOSTIC.md`](../../23_NAHAG_R102_COLLISION_DIAGNOSTIC.md) for the full analysis.

## Reproduce
```bash
python3 -B GERMINAL-DIALECTIC/construction/nahag_r102_collision/verify.py
python3 -B -O GERMINAL-DIALECTIC/construction/nahag_r102_collision/verify.py
```
Expected canonical SHA-256 (`normal == -O`):
`beaa4cc2ccf3eb2ad5f4c1925ff92f219d5e1ad06808ac6981105ae0cee502ae`
