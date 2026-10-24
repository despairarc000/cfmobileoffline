"""Read-only classification of executed original fdis.cha return sites.

An exit identifies the current completed scan, not a live-LOS guarantee.
Do not infer an acceptance from cached fdis.se/pl/sde on the no-acceptance exit.
This module never reads game memory, installs hooks or changes native bytes.
"""

SCAN_EXIT_KINDS = {
    0x9FDA34: "no_acceptance",
    0x9FDA70: "bot_accepted",
    0x9FDA84: "player_accepted",
}


class CompletedScanTrace:
    """One original fdis.cha return per invocation; caller resets before each run."""

    def __init__(self):
        self.reset()

    def reset(self):
        self._event = None

    @property
    def count(self):
        return int(self._event is not None)

    def observe(self, rva, flags, target_pointer):
        """Return True only for a recorded original return instruction."""
        kind = SCAN_EXIT_KINDS.get(rva)
        if kind is None:
            return False
        if self._event is not None:
            raise AssertionError("multiple fdis.cha exits in one invocation")
        if len(flags) != 2:
            raise ValueError("expected two cached fdis visibility flag bytes")
        self._event = {
            "exit_rva": f"0x{rva:08x}",
            "event": kind,
            "cached_flags": list(flags),
            "cached_target_pointer": target_pointer,
        }
        return True

    def finish(self):
        if self._event is None:
            raise AssertionError("fdis.cha returned without a recorded exit")
        return dict(self._event)
