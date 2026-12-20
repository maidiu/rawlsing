"""Unified NEIGHBOR port, Zero-LLM LiveTurnSession custody extension, and Research Audit Surface."""
from __future__ import annotations

import fcntl
from typing import Any

from .manifest import ENGINE_AUTHORITY, setup_paths
from .transaction import DunyaRuntime, load_participant

setup_paths()
import mii  # type: ignore
from live_turn_port_r38 import (  # type: ignore
    LiveAttemptCustody,
    OneTurnPolicy,
    ValidatingSemanticService,
    require,
)
from neighbor_runtime import EncounterRefusal, NeighborEncounter  # type: ignore

SALWA_HOUSE_SENSORY_GEOMETRY = {
    "grade": "SOURCEFREE_TEST_ONLY",
    "user_conditions": {
        "home": {
            "light": "lit",
            "sightline": "unobstructed",
            "hearing": True,
            "sound_path": "audible",
        },
        "courtyard": {
            "light": "lit",
            "sightline": "unobstructed",
            "hearing": True,
            "sound_path": "audible",
        },
    },
    "actor_conditions": {
        "Salwa": {
            "facing": "entrance",
            "hearing": True,
            "visual": True,
            "light": "lit",
            "sightline": "unobstructed",
            "sound_path": "audible",
        },
        "Mariam": {
            "facing": "entrance",
            "hearing": True,
            "visual": True,
            "light": "lit",
            "sightline": "unobstructed",
            "sound_path": "audible",
        },
        "Rima": {
            "facing": "entrance",
            "hearing": True,
            "visual": True,
            "light": "lit",
            "sightline": "unobstructed",
            "sound_path": "audible",
        },
    },
}

FORBIDDEN_PRIVATE_VISITOR_KEYS = frozenset(
    {
        "dunya_participant",
        "c117_six_stage",
        "center_exercises",
        "contenders",
        "rivals",
        "germ_state_sha256",
        "private_pre_event_psychodynamics",
    }
)


class _NoOpLiveProvider:
    """Explicit provider stub verifying zero-LLM Participant turns never invoke remote inference."""

    def __init__(self):
        self.calls = 0

    def call(self, *args: Any, **kwargs: Any) -> Any:
        self.calls += 1
        raise AssertionError("UNEXPECTED_LLM_CALL_ON_LOCAL_PARTICIPANT_BEAT")


class DunyaLiveTurnSession:
    """Unified turn custody port permitting zero-LLM local Participant beats alongside R38 semantic custody."""

    def __init__(
        self,
        runtime: DunyaRuntime,
        custody_path: str,
        *,
        provider: Any = None,
        sourcefree_attested: bool = False,
    ):
        require(sourcefree_attested is True, "LIVE_SOURCEFREE_ATTESTATION_REQUIRED")
        self.rt = runtime
        self.provider = provider if provider is not None else _NoOpLiveProvider()
        require(hasattr(self.provider, "call"), "LIVE_EXPLICIT_CALL_PROVIDER")
        verified = self.rt.verify()
        require(verified["valid"], "LIVE_NATIVE_CHAIN_INVALID")
        root = self.rt.ledger.events(limit=1)[0]["chain_hash"]
        self.custody = LiveAttemptCustody(custody_path, root)

    def _run(self, operation: Any) -> Any:
        lock_path = self.custody.path.with_suffix(self.custody.path.suffix + ".lock")
        with lock_path.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            before = self.rt.verify()
            require(before["valid"], "LIVE_NATIVE_CHAIN_INVALID")
            source = before["last_hash"]
            policy_wrapper = OneTurnPolicy(self.rt, self.provider, self.custody, source)
            old_semantic = self.rt.semantic
            self.rt.semantic = ValidatingSemanticService(policy_wrapper)
            try:
                result = operation()
                after = self.rt.verify()
                require(after["valid"], "LIVE_NATIVE_CHAIN_INVALID")
                count = after["events"] - before["events"]
                require(count in (0, 1), "LIVE_MULTIPLE_NATIVE_EVENTS")
                if count == 1:
                    evt = self.rt.ledger.latest_event()
                    require(evt["kind"] == "ACTOR_LIFE_TRANSITION", "LIVE_NATIVE_EVENT_MISMATCH")
                    if policy_wrapper.started:
                        require(policy_wrapper.policy is not None, "LIVE_NATIVE_EVENT_WITHOUT_POLICY")
                        self.custody.update(
                            source,
                            outcome="ACTUAL_TURN_COMMITTED",
                            native_receipt=evt["id"],
                            after_hash=after["last_hash"],
                            local_semantic_tasks=dict(policy_wrapper.policy.counts),
                            local_packet_bytes=policy_wrapper.policy.packet_bytes,
                        )
                    else:
                        # DUNYĀ I extension: locally resolved Participant beats commit cleanly at 0 LLM calls.
                        self.custody.reserve(
                            source,
                            {
                                "source_chain_hash": source,
                                "outcome": "ACTUAL_LOCAL_TURN_COMMITTED",
                                "native_receipt": evt["id"],
                                "actor_id": evt["actor_id"],
                                "after_hash": after["last_hash"],
                                "llm_provider_calls": 0,
                                "engine_authority": ENGINE_AUTHORITY,
                            },
                        )
                else:
                    require(not policy_wrapper.started, "LIVE_POLICY_WITHOUT_NATIVE_EVENT")
                return result
            finally:
                self.rt.semantic = old_semantic

    def bind_neighbor(self, user_id: str) -> NeighborEncounter:
        session = self

        class BoundDunyaNeighbor(NeighborEncounter):
            _live_session = session

            def independent_actor_beat(self, actor_id: str):
                return session._run(lambda: super(BoundDunyaNeighbor, self).independent_actor_beat(actor_id))

        encounter = BoundDunyaNeighbor(self.rt, user_id, mii_module=mii)
        return encounter

    def after_user_contribution(self, encounter: NeighborEncounter, *, profile: dict[str, Any] | None = None) -> Any:
        require(encounter.runtime is self.rt, "LIVE_FOREIGN_ENCOUNTER")
        if getattr(encounter, "_live_session", None) is self:
            return encounter.continue_independent_life_during_visit(profile=profile)
        return self._run(lambda: encounter.continue_independent_life_during_visit(profile=profile))

    def close(self) -> None:
        self.custody.close()


def assert_zero_private_leakage(visitor_surface: Any) -> bool:
    """Recursively verify that no private Participant or C117-J key appears on the MII visitor surface."""
    if isinstance(visitor_surface, dict):
        hit = FORBIDDEN_PRIVATE_VISITOR_KEYS.intersection(visitor_surface.keys())
        if hit:
            raise AssertionError(f"VISITOR_SURFACE_PRIVATE_LEAK:{sorted(hit)}")
        for val in visitor_surface.values():
            assert_zero_private_leakage(val)
    elif isinstance(visitor_surface, (list, tuple)):
        for item in visitor_surface:
            assert_zero_private_leakage(item)
    return True


def research_audit_surface(runtime: DunyaRuntime) -> dict[str, Any]:
    """Read-only investigator surface displaying Centers, C117-J stages, and watchpoints."""
    _, world = runtime.ledger.world(runtime.world_id)
    actors = runtime.ledger.actors()
    actor_audits = {}
    for aid, rec in sorted(actors.items()):
        p = load_participant(rec)
        state = p.germ.state()
        actor_audits[aid] = {
            "location": rec["location"],
            "body": dict(rec["body"]),
            "receipt_count": len(p.germ.history),
            "germ_state_sha256": rec["dunya_participant"]["germ_state_sha256"],
            "centers": {
                str(cid): {
                    "span": c["span"],
                    "exercise": c["exercise"],
                    "uses": c["uses"],
                    "contacts": c["contacts"],
                    "gates_count": len(c["gates"]),
                    "exclusions_count": len(c["exclusions"]),
                }
                for cid, c in sorted(state["centers"].items())
            },
        }
    transitions = [
        {
            "id": e["id"],
            "clock": e["clock"],
            "actor_id": e["actor_id"],
            "c117_six_stage": e["envelope"]["payload"].get("c117_six_stage"),
            "epistemic_status": e["envelope"]["payload"].get("epistemic_status"),
            "watchpoints": e["envelope"]["payload"].get("watchpoints"),
        }
        for e in runtime.ledger.events()
        if e["kind"] == "ACTOR_LIFE_TRANSITION"
    ]
    return {
        "surface_kind": "DUNYA_I_RESEARCH_AUDIT_READONLY",
        "engine_authority": world.get("engine_authority"),
        "clock": world["clock"],
        "household_accounts": {
            "purses_lbp": dict(world["dunya_household"]["purses_lbp"]),
            "house_account_lbp": world["dunya_household"]["house_account_lbp"],
            "claims_count": len(world["dunya_household"]["claims"]),
            "rework_queue_count": len(world["dunya_household"].get("rework_queue", ())),
        },
        "actors": actor_audits,
        "transition_count": len(transitions),
        "recent_transitions": transitions[-5:],
    }
