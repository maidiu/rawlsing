    def semantic_projection(self) -> dict[str, Any]:
        return {
            "schema_id": self.schema_id,
            "schema_version": self.schema_version,
            "typed_state": self.typed_state,
            "authority_snapshot_refs": [x.as_dict() for x in self.authority_snapshot_refs],
            "dependency_refs": [x.as_dict() for x in self.dependency_refs],
            "producer_replay_locator_or_reference_root": canonicalize(
                self.producer_replay_locator_or_reference_root),
            "semantic_fields": _detach_semantic_descendants(self._semantic_fields),
        }

    def as_dict(self) -> dict[str, Any]:
        return {**self.semantic_projection(), "object_id": self.object_id,
                "content_hash": self.content_hash}
