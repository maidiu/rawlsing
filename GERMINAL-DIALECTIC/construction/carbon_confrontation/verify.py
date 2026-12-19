#!/usr/bin/env python3
"""Independent verification & confrontation runner against frozen `astra_nucleus` (`76bbc62878` / `f4fda7f150`).

Verifies:
  1. Exact SHA-256 source pins on all frozen `astra_nucleus`, `astra_r102`, and `astra_reciprocal/material.py` files (proving zero edits to the frozen candidate);
  2. Unfamiliar-practice transfer, matched counterhistory, and repeat/bystander amnesia failures (`unfamiliar_transfer.py`);
  3. Adversarial coincidence, third-party echo, confounded misidentification trap, and changed-surface attacks (`inference_attacks.py`);
  4. Direct graduation-precedence, required-work hijacking, `Person.packet()` suppression, and R102 orientation-bypass audit (`precedence_audit.py`);
  5. Exact deterministic equivalence across runs and under `python3 -B` and `python3 -B -O`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONSTRUCTIONS = HERE.parent
NUCLEUS_DIR = CONSTRUCTIONS / 'astra_nucleus'

sys.path.insert(0, str(NUCLEUS_DIR))
from verify import canonical_json_bytes, pin_sources, require  # noqa: E402

import unfamiliar_transfer  # noqa: E402
import inference_attacks  # noqa: E402
import precedence_audit  # noqa: E402

FROZEN_EVIDENCE_FILE_SHA256 = 'bb3d69bdc8e2b2d16d19a348d14bce73c5af5c227a1047100b1cd27a0699c705'


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def collect():
    frozen_evidence = json.loads((NUCLEUS_DIR / 'evidence.json').read_bytes())
    expected_pins = frozen_evidence['sources']
    actual_pins = pin_sources(NUCLEUS_DIR)
    require(actual_pins == expected_pins, 'frozen astra_nucleus source pins were modified!')
    require(
        sha256_bytes((NUCLEUS_DIR / 'evidence.json').read_bytes()) == FROZEN_EVIDENCE_FILE_SHA256,
        'frozen astra_nucleus/evidence.json hash changed!',
    )

    part1 = unfamiliar_transfer.run()
    part2 = inference_attacks.run()
    part3 = precedence_audit.run()

    replays = part1.pop('replays') + part2.pop('replays') + part3.pop('replays')
    for idx, (left, right) in enumerate(replays):
        require(left == right and len(left) == 64, f'replay mismatch at {idx}')

    return dict(
        frozen_anchor='f4fda7f150f61a87581510222a99d3456ed98387',
        frozen_participant_commit='76bbc62878afb27f52f9f390ba66142c65055278',
        frozen_sources_verified=actual_pins,
        part_1_unfamiliar_transfer=part1,
        part_2_inference_attacks=part2,
        part_3_precedence_and_seam_audit=part3,
        replays_verified=len(replays),
        distinct_replay_states=len({left for left, _ in replays}),
        verdict='HOLD_GRADUATION__TARGETED_KERNEL_REOPEN_REQUIRED',
    )


def main(argv=None):
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args(argv)

    first = collect()
    second = collect()
    first_bytes = canonical_json_bytes(first)
    second_bytes = canonical_json_bytes(second)
    require(first_bytes == second_bytes, 'non-deterministic confrontation output across two runs')

    json_sha = sha256_bytes(first_bytes)
    pretty = (json.dumps(first, sort_keys=True, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    file_sha = sha256_bytes(pretty)
    out_path = HERE / 'evidence.json'

    if args.write:
        out_path.write_bytes(pretty)
    else:
        require(out_path.is_file(), 'evidence.json missing; run with --write')
        require(out_path.read_bytes() == pretty, 'evidence.json mismatch')

    print(f"replays={first['replays_verified']} distinct={first['distinct_replay_states']}")
    print(f"json_sha256={json_sha}")
    print(f"file_sha256={file_sha}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
