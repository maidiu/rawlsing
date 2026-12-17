class Press:
    def __init__(self, sheets: int, admitted: tuple[str, ...]):
        if isinstance(sheets, bool) or not isinstance(sheets, int):
            raise TypeError("sheets must be an int")
        if sheets < 0:
            raise ValueError("sheets must be non-negative")
        if isinstance(admitted, (str, bytes)):
            raise TypeError("admitted must be an iterable of str")
        try:
            names = tuple(admitted)
        except TypeError:
            raise TypeError("admitted must be an iterable of str") from None
        for name in names:
            if not isinstance(name, str):
                raise TypeError("admitted names must be str")
            if not name:
                raise ValueError("admitted names must be non-empty")
        self.stock = sheets
        self.admitted = set(names)
        self.events: list[dict] = []
        self._prints: dict[str, dict] = {}
        self._next_print = 1
        self._next_sheet = 1

    @staticmethod
    def _tick(tick: int) -> int:
        if isinstance(tick, bool) or not isinstance(tick, int):
            raise TypeError("tick must be an int")
        return tick

    @staticmethod
    def _words(words: tuple[str, ...]) -> tuple[str, ...]:
        if isinstance(words, (str, bytes)) or not isinstance(words, (tuple, list)):
            raise TypeError("words must be a tuple of non-empty strings")
        result = tuple(words)
        if not result:
            raise ValueError("words must be non-empty")
        for word in result:
            if not isinstance(word, str):
                raise TypeError("words must contain str values")
            if not word:
                raise ValueError("words must be non-empty strings")
        return result

    def print(
        self,
        tick: int,
        actor: str,
        words: tuple[str, ...],
        reserve_for: str | None = None,
    ) -> str | None:
        tick = self._tick(tick)
        if not isinstance(actor, str):
            raise TypeError("actor must be str")
        word_tuple = self._words(words)
        if reserve_for is not None and not isinstance(reserve_for, str):
            raise TypeError("reserve_for must be str or None")

        reason = None
        if actor not in self.admitted:
            reason = "actor_not_admitted"
        elif reserve_for is not None and reserve_for == actor:
            reason = "reserve_for_same_actor"
        elif reserve_for is not None and reserve_for not in self.admitted:
            reason = "reserve_for_not_admitted"
        elif self.stock < (2 if reserve_for is not None else 1):
            reason = "insufficient_stock"

        if reason is not None:
            self.events.append({
                "source": "print",
                "tick": tick,
                "actor": actor,
                "words": list(word_tuple),
                "reserve_for": reserve_for,
                "accepted": False,
                "reason": reason,
                "refusal": reason,
                "spent": 0,
                "spent_units": 0,
                "sheets": [],
                "sheet_ids": [],
                "id": None,
            })
            return None

        cost = 2 if reserve_for is not None else 1
        key = f"print-{self._next_print}"
        self._next_print += 1
        own_sheet = f"sheet-{self._next_sheet}"
        self._next_sheet += 1
        reserve_sheet = None
        if reserve_for is not None:
            reserve_sheet = f"sheet-{self._next_sheet}"
            self._next_sheet += 1
            sheet_ids = [own_sheet, reserve_sheet]
        else:
            sheet_ids = [own_sheet]
        self.stock -= cost
        self._prints[key] = {
            "id": key,
            "tick": tick,
            "actor": actor,
            "words": word_tuple,
            "reserve_for": reserve_for,
            "own_sheet": own_sheet,
            "reserve_sheet": reserve_sheet,
            "filled": False,
            "fill_words": None,
        }
        self.events.append({
            "source": "print",
            "tick": tick,
            "actor": actor,
            "words": list(word_tuple),
            "reserve_for": reserve_for,
            "accepted": True,
            "reason": None,
            "refusal": None,
            "spent": cost,
            "spent_units": cost,
            "sheets": sheet_ids,
            "sheet_ids": list(sheet_ids),
            "id": key,
            "own_sheet": own_sheet,
            "reserve_sheet": reserve_sheet,
            "status": "pending" if reserve_for is not None else "complete",
        })
        return key

    def fill(
        self,
        tick: int,
        actor: str,
        key: str,
        words: tuple[str, ...],
    ) -> bool:
        tick = self._tick(tick)
        if not isinstance(actor, str):
            raise TypeError("actor must be str")
        if not isinstance(key, str):
            raise TypeError("key must be str")
        word_tuple = self._words(words)

        record = self._prints.get(key)
        reason = None
        if record is None:
            reason = "unknown_key"
        elif record["reserve_for"] is None:
            reason = "no_designated_writer"
        elif actor not in self.admitted:
            reason = "actor_not_admitted"
        elif actor != record["reserve_for"]:
            reason = "not_designated_writer"
        elif record["filled"]:
            reason = "already_filled"
        elif tick <= record["tick"]:
            reason = "not_strictly_later"

        if reason is not None:
            self.events.append({
                "source": "fill",
                "tick": tick,
                "actor": actor,
                "key": key,
                "print_id": key,
                "words": list(word_tuple),
                "accepted": False,
                "reason": reason,
                "refusal": reason,
                "spent": 0,
                "spent_units": 0,
                "sheets": [],
                "sheet_ids": [],
                "opening_tick": record["tick"] if record is not None else None,
            })
            return False

        record["filled"] = True
        record["fill_words"] = word_tuple
        record["fill_actor"] = actor
        record["fill_tick"] = tick
        reserved = record["reserve_sheet"]
        self.events.append({
            "source": "fill",
            "tick": tick,
            "actor": actor,
            "key": key,
            "print_id": key,
            "words": list(word_tuple),
            "accepted": True,
            "reason": None,
            "refusal": None,
            "spent": 0,
            "spent_units": 0,
            "sheets": [reserved],
            "sheet_ids": [reserved],
            "opening_tick": record["tick"],
        })
        return True

    def read(self, actor: str, key: str) -> tuple[str, ...] | None:
        if not isinstance(actor, str):
            raise TypeError("actor must be str")
        if not isinstance(key, str):
            raise TypeError("key must be str")
        if actor not in self.admitted:
            return None
        record = self._prints.get(key)
        if record is None:
            return None
        if record["filled"]:
            return tuple(record["words"]) + tuple(record["fill_words"])
        return tuple(record["words"])
