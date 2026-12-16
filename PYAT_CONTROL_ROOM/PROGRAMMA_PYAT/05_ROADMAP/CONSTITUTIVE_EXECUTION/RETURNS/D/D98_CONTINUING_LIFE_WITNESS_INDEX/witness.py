@dataclass(frozen=True)
class Witness:
    episode: str
    table: tuple
    schedule: tuple
    current_unresolved: tuple
    earlier_unresolved: tuple
    access_contingent: bool
    recipe_state: str
    lifetime_burdens: tuple
    qualified_without_unresolved_history: bool
